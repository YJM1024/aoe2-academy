package viewer

import (
	"encoding/json"
	"math"
	"os"
	"path/filepath"
	"reflect"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/academy"
	"github.com/YJM1024/aoe2-academy/internal/engine"
)

func TestOrderCoordinates(t *testing.T) {
	zero, y := float32(0), float32(14.25)
	negative, nan, inf := float32(-1), float32(math.NaN()), float32(math.Inf(1))
	ref := engine.Ref{Source: "commands", Row: 2, At: 5100}
	order := engine.Event{Source: "commands", Row: 2, At: 5100, Kind: "build", Side: 1, X: &zero, Y: &y}
	project := func(grid *terrain, rows []engine.Event, refs ...engine.Ref) event {
		x := &engine.Facts{Events: rows}
		r := &engine.Report{Candidates: []engine.Candidate{{ID: "test", Evidence: refs}}}
		s := &academy.Study{Tactics: engine.Hierarchy{Findings: []engine.Finding{
			{ID: "point/test", Layer: "L3", Kind: "build_order", Status: "candidate", Start: 5100, End: 5100, Side: 1},
		}}}
		return collectEvents(x, r, s, grid)[0]
	}
	rows := []engine.Event{order}
	e := project(nil, rows, ref)
	b, err := json.Marshal(e)
	var payload map[string]any
	if err != nil || json.Unmarshal(b, &payload) != nil || payload["orderX"] != 0. || payload["orderY"] != 14.25 ||
		payload["x"] != nil || payload["y"] != nil || e.Side != 1 {
		t.Fatalf("bad order projection: %s", b)
	}
	unknown := order
	unknown.Side = -1
	if e := project(nil, []engine.Event{unknown}, ref); e.Side != -1 || e.OrderX == nil || e.OrderY == nil {
		t.Fatal("unknown issuer was assigned a player or lost a valid target")
	}
	for name, e := range map[string]event{
		"map available":  project(&terrain{Width: 80, Height: 80}, rows, ref),
		"multiple refs":  project(nil, rows, ref, ref),
		"duplicate rows": project(nil, []engine.Event{order, order}, ref),
		"wrong time":     project(nil, rows, engine.Ref{Source: "commands", Row: 2, At: 5200}),
		"wrong source":   project(nil, rows, engine.Ref{Source: "events", Row: 2, At: 5100}),
		"wrong row":      project(nil, rows, engine.Ref{Source: "commands", Row: 1, At: 5100}),
	} {
		if e.OrderX != nil || e.OrderY != nil {
			t.Fatal(name)
		}
	}
	for _, bad := range []*float32{nil, &negative, &nan, &inf} {
		for _, swap := range []bool{true, false} {
			o := order
			if swap {
				o.X = bad
			} else {
				o.Y = bad
			}
			if e := project(nil, []engine.Event{o}, ref); e.OrderX != nil || e.OrderY != nil || e.X != nil || e.Y != nil {
				t.Fatal("accepted an incomplete or invalid coordinate pair")
			}
		}
	}
}

func TestLocationRequiresCitedObservation(t *testing.T) {
	zero, y := float32(0), float32(5)
	site := engine.Site{Row: 12, X: &zero, Y: &y}
	x := &engine.Facts{Frames: []engine.Frame{{At: 5000, Sites: []engine.Site{site}}}}
	r := &engine.Report{Candidates: []engine.Candidate{{ID: "test", Evidence: []engine.Ref{{Source: "entities", Row: 12, At: 5000}}}}}
	s := &academy.Study{Tactics: engine.Hierarchy{Findings: []engine.Finding{
		{ID: "point/test", Layer: "L3", Status: "candidate", Kind: "tower_observed", Start: 5000, End: 5000},
	}}}
	g := &terrain{Width: 10, Height: 10}
	if e := collectEvents(x, r, s, g)[0]; e.X == nil || *e.X != 0 || e.Y == nil || *e.Y != 5 {
		t.Fatal("lost valid map edge")
	}
	s.Tactics.Findings[0].Start = 4999
	if e := collectEvents(x, r, s, g)[0]; e.X != nil || e.Y != nil {
		t.Fatal("used a future observation")
	}
	s.Tactics.Findings[0].Start = 5000
	r.Candidates[0].Evidence[0].Row = 13
	if e := collectEvents(x, r, s, g)[0]; e.X != nil || e.Y != nil {
		t.Fatal("used an uncited site")
	}
}

func TestSyntheticTimeline(t *testing.T) {
	v := demo()
	m := v.match
	if m.Source != "demo" || len(v.metrics) > 0 || len(m.Events) < 10 || len(m.Map.Terrain) != m.Map.Width*m.Map.Height ||
		len(m.Map.Elevation) != len(m.Map.Terrain) || !reflect.DeepEqual(mustFrame(t, v, 930000), mustFrame(t, demo(), 930000)) {
		t.Fatal("incomplete or non-reproducible demo")
	}
	last := int64(-1)
	for _, e := range m.Events {
		if e.AtMS <= last || e.EndMS < e.AtMS || e.EndMS > m.LastMS || e.X == nil || e.Y == nil || e.Note == "" {
			t.Fatal("invalid event", e)
		}
		last = e.AtMS
		f := mustFrame(t, v, e.AtMS)
		near := false
		ids := map[int]bool{}
		pop := map[int]int{}
		for _, u := range f.Entities {
			if ids[u.ID] || u.X < 0 || u.X >= size || u.Y < 0 || u.Y >= size {
				t.Fatalf("invalid entity %+v", u)
			}
			ids[u.ID] = true
			if u.Model == "CombatEntity" {
				pop[u.OwnerID]++
			}
			if u.OwnerID == e.Side && math.Hypot(float64(u.X-*e.X), float64(u.Y-*e.Y)) < 3 {
				near = true
			}
		}
		if !near {
			t.Errorf("no matching units at %s", e.Title)
		}
		for _, p := range f.Players {
			if int(*p.Pop) != pop[p.ID] || *p.Eco+*p.Army != *p.Pop {
				t.Fatalf("inconsistent population %+v", p)
			}
		}
	}
	if reflect.DeepEqual(mustFrame(t, v, 930000).Entities, mustFrame(t, v, 931000).Entities) {
		t.Fatal("static units")
	}
}

func TestKotD4(t *testing.T) {
	dir := os.Getenv("AOE_PLAYBACK_KOTD4")
	if dir == "" {
		t.Skip("set AOE_PLAYBACK_KOTD4 to SAGE export")
	}
	v, err := load(dir, t.TempDir())
	if err != nil {
		t.Fatal(err)
	}
	m := v.match
	f := mustFrame(t, v, 929999)
	if m.Source != "sage" || m.Map == nil || m.Map.Width != 120 || len(v.metrics) != 16 || f.AtMS != 929995 || len(f.Entities) < 1000 || len(f.Players) != 2 || f.Players[0].Age == nil || *f.Players[0].Age != 1 {
		t.Fatal("wrong snapshot")
	}
	for _, e := range m.Events {
		if e.Kind == "dual_range" && e.Side == 2 && e.AtMS == 929995 && e.X != nil && e.Y != nil {
			set := v.features[e.ID]
			if len(set.Definitions) != 14 || len(set.Points) != 1 || set.Points[0].Cutoff != e.EndMS || set.Points[0].PointID != e.ID {
				t.Fatal("wrong features")
			}
			verified := false
			for _, val := range set.Points[0].Values {
				if val.Key == "space.site_distance" {
					verified = val.Status == "observed" && len(val.Anchors) == 2 && val.Value != nil && *val.Value == math.Hypot(3, 5) &&
						val.Anchors[0].Ref.At == f.AtMS && val.Anchors[1].Ref.At == f.AtMS
				}
			}
			if !verified {
				t.Fatal("incorrect or missing ruler")
			}
			for _, u := range f.Entities {
				if u.MasterID == 87 && u.OwnerID == 2 && u.X == *e.X && u.Y == *e.Y {
					return
				}
			}
		}
	}
	t.Fatal("missing range anchor")
}

func TestDE(t *testing.T) {
	dir := os.Getenv("AOE2_RECORDINGS")
	if dir == "" {
		t.Skip("set AOE2_RECORDINGS to recording directory")
	}
	v, err := load(filepath.Join(dir, "de-61.5.aoe2record"), t.TempDir())
	if err != nil {
		t.Fatal(err)
	}
	m := v.match
	f := mustFrame(t, v, m.LastMS)
	points := 0
	for _, e := range m.Events {
		if e.X != nil || e.Y != nil || (e.OrderX == nil) != (e.OrderY == nil) {
			t.Fatal("unexpected command location")
		}
		if e.OrderX != nil {
			points++
		}
	}
	if points == 0 {
		t.Fatal("missing command targets")
	}
	t.Logf("%d events, %d command targets, players %d", len(m.Events), points, len(m.Players))
	if m.Source != "commands" || m.Map != nil || len(m.Events) < 136 || f.AtMS != m.LastMS || f.Players == nil || len(f.Players) != 0 || f.Entities == nil || len(f.Entities) != 0 || len(v.metrics) != 16 {
		t.Fatal("invalid command-only projection")
	}
}

func mustFrame(t *testing.T, v *review, ms int64) frame {
	t.Helper()
	f, err := v.at(ms)
	if err != nil {
		t.Fatal(err)
	}
	return f
}
