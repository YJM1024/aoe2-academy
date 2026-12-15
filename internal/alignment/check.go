// Package alignment checks a SAGE transcription against a second read of the
// same authorized export. There is no evidence connecting it to an original
// recording, no comparison across different manifests, and no interpolation.
package alignment

import (
	"cmp"
	"context"
	"errors"
	"fmt"
	"math"
	"slices"

	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/sage"
)

var (
	ErrIdentity  = errors.New("alignment requires the same verified export")
	ErrOrder     = errors.New("alignment records are not in source order")
	ErrReference = errors.New("invalid alignment reference")
)

const revision = "sage-direct/1"

type Report struct {
	Status             string      `json:"status"`
	Reason             string      `json:"reason"`
	ReferenceRevision  string      `json:"referenceRevision"`
	ReferenceManifest  string      `json:"referenceManifest"`
	IndependentCapture bool        `json:"independentCapture"`
	IndependentEngine  bool        `json:"independentEngine"`
	Clock              Clock       `json:"clock"`
	Tracks             []Track     `json:"tracks"`
	First              *Difference `json:"first,omitempty"`
}

type Clock struct {
	Revision    string `json:"revision"`
	Unit        string `json:"unit"`
	ZeroMS      int64  `json:"zeroMs"`
	ToleranceMS int64  `json:"toleranceMs"`
}

type Track struct {
	Name            string             `json:"name"`
	Selection       string             `json:"selection"`
	ReferenceIssue  string             `json:"referenceIssue,omitempty"`
	Fields          []string           `json:"fields"`
	RawRows         int                `json:"rawRows"`
	Expected        int                `json:"expected"`
	Matched         int                `json:"matched"`
	Wrong           int                `json:"wrong"`
	Missing         int                `json:"missing"`
	Extra           int                `json:"extra"`
	UnknownValues   int                `json:"unknownValues"`
	FirstMS         int64              `json:"firstMs"`
	LastMS          int64              `json:"lastMs"`
	MaxClockErrorMS int64              `json:"maxClockErrorMs"`
	MaxAbsError     map[string]float64 `json:"maxAbsError,omitempty"`
	LongestGapMS    int64              `json:"longestGapMs"`
	GapCount        int                `json:"gapCount"`
	First           *Difference        `json:"first,omitempty"`
}

type Difference struct {
	ReferenceRevision string  `json:"referenceRevision"`
	Track             string  `json:"track"`
	Row               int     `json:"row"`
	Window            int     `json:"window"`
	Side              int     `json:"side"`
	Entity            int     `json:"entity"`
	LastMatchMS       int64   `json:"lastMatchMs"`
	AtMS              int64   `json:"atMs"`
	Field             string  `json:"field"`
	Expected          string  `json:"expected"`
	Actual            string  `json:"actual"`
	Tolerance         float64 `json:"tolerance"`
}

type point struct {
	at                        int64
	row, window, side, entity int
	values                    []any
}

// The source row identifies discrete records. Player frames in facts/1 have
// no row number, so their key is (window,side) within this verified source.
type series struct {
	name    string
	fields  []string
	issue   string
	rawRows int
	points  []point
}

func Check(ctx context.Context, source *sage.Source, facts *engine.Facts) (Report, error) {
	return CheckObservation(ctx, source, facts, nil)
}

// CheckObservation uses the source row index to distinguish a player's sample
// from an entity-only frame at a window without a player row.
func CheckObservation(ctx context.Context, source *sage.Source, facts *engine.Facts, playerRows map[[2]int]int) (Report, error) {
	if err := ctx.Err(); err != nil {
		return Report{}, err
	}
	if source == nil || len(source.Files) == 0 {
		return Report{Status: "unverified", Reason: "missing_reference"}, nil
	}
	if facts == nil || facts.Source != "sage" || facts.ID == "" || source.Digest != facts.ID {
		return Report{}, ErrIdentity
	}
	ref, err := readReference(ctx, source)
	if err != nil {
		return Report{}, err
	}
	r, err := compareRows(ctx, ref, facts, playerRows)
	if err != nil {
		return Report{}, err
	}
	r.ReferenceManifest = source.Digest
	return r, nil
}

func compare(ctx context.Context, ref []series, f *engine.Facts) (Report, error) {
	return compareRows(ctx, ref, f, nil)
}

func compareRows(ctx context.Context, ref []series, f *engine.Facts, playerRows map[[2]int]int) (Report, error) {
	r := Report{Status: "matched", Reason: "same_export_observed_fields_only", ReferenceRevision: revision,
		Clock: Clock{Revision: "sage-identity/1", Unit: "game_ms"}}
	actual, err := projection(ctx, f, playerRows)
	if err != nil {
		return Report{}, err
	}
	for _, s := range ref {
		if err := ctx.Err(); err != nil {
			return Report{}, err
		}
		t, err := s.compare(ctx, actual[s.name])
		if err != nil {
			return Report{}, err
		}
		r.Tracks = append(r.Tracks, t)
		if t.First != nil && (r.First == nil || t.First.AtMS < r.First.AtMS) {
			r.First = t.First
		}
		if t.ReferenceIssue != "" {
			r.Status, r.Reason = "unverified", "missing_reference_track"
		}
	}
	if r.First != nil {
		r.Status, r.Reason = "different", "transcription_difference"
	}
	return r, nil
}

func projection(ctx context.Context, f *engine.Facts, playerRows map[[2]int]int) (map[string][]point, error) {
	a := make(map[string][]point)
	for i, at := range f.Clock {
		if at < 0 || i > 0 && at <= f.Clock[i-1] {
			return nil, fmt.Errorf("%w: world row %d", ErrOrder, i+1)
		}
		a["world"] = append(a["world"], point{at: at, row: i + 1, window: i})
	}
	for i, e := range f.Events {
		track := a[e.Source]
		if e.Source != "commands" && e.Source != "events" {
			return nil, ErrIdentity
		}
		if e.At < 0 || e.Row <= 0 || i > 0 && e.At < f.Events[i-1].At || len(track) > 0 && e.Row <= track[len(track)-1].row {
			return nil, fmt.Errorf("%w: %s row %d", ErrOrder, e.Source, e.Row)
		}
		p := point{at: e.At, row: e.Row, window: -1, side: e.Side, entity: e.Entity}
		if e.Source == "commands" {
			p.values = []any{e.Kind, e.Side, value(e.X), value(e.Y), unitIDs(e.Units)}
		} else {
			p.values = []any{e.Kind, e.Tag, e.Side, e.Entity, e.Object, e.Tech, value(e.X), value(e.Y)}
		}
		a[e.Source] = append(track, p)
	}
	for i, v := range f.Frames {
		if err := ctx.Err(); err != nil {
			return nil, err
		}
		if v.Side <= 0 || v.Window < 0 || v.At < 0 {
			return nil, ErrIdentity
		}
		if i > 0 {
			prev := f.Frames[i-1]
			if prev.Side > v.Side || prev.Side == v.Side && (prev.Window >= v.Window || prev.At >= v.At) {
				return nil, fmt.Errorf("%w: players window %d", ErrOrder, v.Window)
			}
		}
		if row := playerRows[[2]int{v.Window, v.Side}]; playerRows == nil || row > 0 {
			a["players"] = append(a["players"], point{row: row, at: v.At, window: v.Window, side: v.Side, values: []any{
				value(v.Age), value(v.Population), value(v.MaxPopRaw), value(v.Civilian), value(v.Military),
				value(v.Food), value(v.Wood), value(v.Gold), value(v.Stone)}})
		}
		for j, b := range v.Sites {
			if b.Row <= 0 || j > 0 && b.Row <= v.Sites[j-1].Row {
				return nil, fmt.Errorf("%w: entities row %d", ErrOrder, b.Row)
			}
			a["entities"] = append(a["entities"], point{at: v.At, row: b.Row, window: v.Window, side: v.Side, entity: b.ID,
				values: []any{v.Side, b.ID, b.Master, value(b.X), value(b.Y), b.Task, value(b.Work)}})
		}
	}
	// Frames are grouped by side in facts/1. Reconstruct source-local order
	// only after checking the original ordering above.
	slices.SortFunc(a["players"], playerOrder)
	slices.SortFunc(a["entities"], func(a, b point) int { return cmp.Compare(a.row, b.row) })
	return a, nil
}

func playerOrder(a, b point) int {
	return cmp.Or(cmp.Compare(a.window, b.window), cmp.Compare(a.side, b.side))
}

func unitIDs(ids []int) any {
	if ids == nil {
		return nil
	}
	return fmt.Sprint(ids)
}

func value(p *float32) any {
	if p == nil {
		return nil
	}
	if math.IsNaN(float64(*p)) || math.IsInf(float64(*p), 0) {
		return "invalid"
	}
	return *p
}

func (s series) compare(ctx context.Context, actual []point) (Track, error) {
	t := Track{Name: s.name, Selection: "all_rows", Fields: s.fields, RawRows: s.rawRows, Expected: len(s.points), FirstMS: -1, LastMS: -1, MaxAbsError: map[string]float64{}}
	switch s.name {
	case "players":
		t.Selection = "positive_player_ids"
	case "entities":
		t.Selection = "owned_built_nonmirror_building_created_or_updated"
	}
	if s.issue != "" || len(s.points) == 0 {
		t.ReferenceIssue = cmp.Or(s.issue, "no_reference_points")
		return t, nil
	}
	// A different player's sample at the same instant can neither close this
	// player's gap nor establish their last matching observation.
	lastMatch, gaps := map[int]int64{}, map[int]int64{}
	key := func(p point) int {
		if s.name == "players" {
			return p.side
		}
		return 0
	}
	diff := func(p point, field string, want, got any) {
		if t.First != nil && t.First.AtMS <= p.at {
			return
		}
		last, ok := lastMatch[key(p)]
		if !ok {
			last = -1
		}
		t.First = &Difference{ReferenceRevision: revision, Track: s.name, Row: p.row, Window: p.window, Side: p.side, Entity: p.entity,
			AtMS: p.at, LastMatchMS: last, Field: field, Expected: fmt.Sprint(want), Actual: fmt.Sprint(got)}
	}
	t.FirstMS = s.points[0].at
	t.LastMS = s.points[len(s.points)-1].at
	for i, j := 0, 0; i < len(s.points) || j < len(actual); {
		if (i+j)%1024 == 0 && ctx.Err() != nil {
			return Track{}, ctx.Err()
		}
		var w, g point
		if i < len(s.points) {
			w = s.points[i]
		}
		if j < len(actual) {
			g = actual[j]
		}
		var order int
		switch {
		case i == len(s.points):
			order = 1
		case j == len(actual):
			order = -1
		case s.name == "players":
			order = playerOrder(w, g)
		case s.name == "world" && len(s.points) != len(actual):
			order = cmp.Compare(w.at, g.at)
		default:
			order = cmp.Compare(w.row, g.row)
		}
		if order < 0 {
			t.Missing++
			gap, open := gaps[key(w)]
			if !open {
				t.GapCount++
				gap = w.at
				gaps[key(w)] = gap
			}
			t.LongestGapMS = max(t.LongestGapMS, w.at-gap)
			diff(w, "row", "present", "missing")
			i++
			continue
		}
		if order > 0 {
			t.Extra++
			diff(g, "row", "absent", "extra")
			j++
			continue
		}
		if gap, open := gaps[key(w)]; open {
			t.LongestGapMS = max(t.LongestGapMS, w.at-gap)
			delete(gaps, key(w))
		}
		wrong := w.at != g.at
		if wrong {
			t.MaxClockErrorMS = max(t.MaxClockErrorMS, max(w.at, g.at)-min(w.at, g.at))
			diff(w, "time_ms", w.at, g.at)
		}
		if s.name == "players" && g.row > 0 && g.row != w.row {
			wrong = true
			diff(w, "source_row", w.row, g.row)
		}
		for k, v := range w.values {
			got := g.values[k]
			if v == nil || v == -1 {
				t.UnknownValues++
			}
			if v == got {
				continue
			}
			wrong = true
			field := s.fields[k]
			diff(w, field, v, got)
			x, xok := v.(float32)
			y, yok := got.(float32)
			if xok && yok {
				t.MaxAbsError[field] = max(t.MaxAbsError[field], math.Abs(float64(x)-float64(y)))
			}
		}
		if wrong {
			t.Wrong++
		} else {
			t.Matched++
			lastMatch[key(w)] = w.at
		}
		i++
		j++
	}
	return t, nil
}
