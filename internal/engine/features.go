package engine

import (
	"math"
	"slices"
	"sort"
)

// FeatureSet is a spectator projection. PointID resolves the subject through
// the report. Local side and entity numbers are never model inputs.
type FeatureSet struct {
	Version, Match, View string
	Definitions          []FeatureDefinition
	Points               []PointFeatures
}

type FeatureDefinition struct {
	Key, Revision, Label, Unit, Method string
	Layer, Priority                    string
	Precision                          int
	Dependencies, Tracks               []string
}

type PointFeatures struct {
	PointID string
	Cutoff  int64
	Values  []FeatureValue
}

// Refs use one-based source rows, except frame and clock_ms which use
// zero-based world windows. A nil Value is always accompanied by a reason.
type FeatureValue struct {
	Key, Status string
	Reason      string   `json:",omitempty"`
	Value       *float64 `json:",omitempty"`
	Refs        []Ref
	Anchors     []FeatureAnchor `json:",omitempty"`
}

type FeatureAnchor struct {
	X, Y float64
	Ref  Ref
}

// NormalizeRange maps an explicit reference interval onto [0,1]. Outliers
// retain their relative position. Bounds must not be fitted to future frames.
func NormalizeRange(value, lower, upper float64) (float64, bool) {
	width := upper - lower
	if width <= 0 || !finiteFeature(width) {
		return 0, false
	}
	v := (value - lower) / width
	if !finiteFeature(v) {
		return 0, false
	}
	return v, true
}

func finiteFeature(v float64) bool { return !math.IsNaN(v) && !math.IsInf(v, 0) }

// FeatureInterval returns the half-open index range in a sorted game clock.
// Empty intervals are valid. The caller must provide a validated clock.
func FeatureInterval(clock []int64, from, to int64) (int, int, bool) {
	if from < 0 || from > to {
		return 0, 0, false
	}
	first := func(t int64) int { return sort.Search(len(clock), func(i int) bool { return clock[i] >= t }) }
	return first(from), first(to), true
}

func featureDefinitions() []FeatureDefinition {
	var defs []FeatureDefinition
	add := func(key, label, unit, method, layer, priority string, precision int, tracks []string, deps ...string) {
		defs = append(defs, FeatureDefinition{Key: key, Revision: "1", Label: label, Unit: unit, Method: method, Layer: layer, Priority: priority, Precision: precision, Tracks: slices.Clone(tracks), Dependencies: slices.Clone(deps)})
	}
	points := []string{"candidate"}
	add("time.cutoff", "末次命中时刻", "ms", "last_hit", "timeline", "P0", 0, points)
	add("time.offset", "首末命中时差", "ms", "end_minus_start", "timeline", "P1", 0, points, "time.cutoff")
	add("time.minute", "游戏分钟桶（从 0 起）", "min", "floor_ms_60000", "details", "P3", 0, points, "time.cutoff")
	add("time.windows", "首末命中间世界窗口数（含首不含末）", "window", "count_half_open", "details", "P4", 0, []string{"clock_ms"}, "time.cutoff", "time.offset")
	players := []string{"players"}
	for i, key := range stockKeys {
		add(key, stockNames[i]+"库存", "resource", "exact_cutoff", "label", "P1", 1, players, "time.cutoff")
	}
	add("economy.total", "四项库存合计", "resource", "sum_complete", "details", "P3", 1, players, stockKeys[:]...)
	for i, key := range stockKeys {
		add(key+"_share", stockNames[i]+"占四项库存比例", "ratio", "minmax_zero_total", "details", "P3", 3, players, key, "economy.total")
	}
	add("space.site_distance", "首次命中时所选同方建筑间直线距离", "source_world_unit", "euclidean_source_xy", "ruler", "P2", 2, []string{"entities", "players"}, "time.cutoff", "time.offset")
	return defs
}

var stockKeys = [...]string{"economy.food", "economy.wood", "economy.gold", "economy.stone"}
var stockNames = [...]string{"食物", "木材", "黄金", "石料"}

func (p *PointFeatures) observed(key string, v float64, refs ...Ref) {
	p.Values = append(p.Values, FeatureValue{Key: key, Status: "observed", Value: &v, Refs: slices.Clone(refs)})
}

func (p *PointFeatures) missing(key, reason string, refs ...Ref) {
	p.Values = append(p.Values, FeatureValue{Key: key, Status: "unknown", Reason: reason, Refs: slices.Clone(refs)})
}

// ExtractFeatures validates provenance globally, then uses only the candidate
// evidence, clock before End and exact same-side observations at Start or End.
// It never carries a stock or a position forward across gaps.
func ExtractFeatures(x *Facts, r *Report) (FeatureSet, error) {
	x, err := x.Ordered()
	if err != nil {
		return FeatureSet{}, err
	}
	if _, err = Verify(x, r); err != nil {
		return FeatureSet{}, err
	}
	out := FeatureSet{Version: "features/1", Match: x.ID, View: r.Summary.View, Definitions: featureDefinitions()}
	lookup := func(side int, t int64) *Frame {
		i := sort.Search(len(x.Frames), func(i int) bool {
			f := &x.Frames[i]
			return f.Side > side || f.Side == side && f.At >= t
		})
		if i < len(x.Frames) && x.Frames[i].Side == side && x.Frames[i].At == t {
			return &x.Frames[i]
		}
		return nil
	}
	for _, c := range r.Candidates {
		p := PointFeatures{PointID: c.ID, Cutoff: c.End}
		// A residual command group can contain many rows. Cite its boundaries
		// here and leave the full list on the referenced candidate.
		bounds := c.Evidence[:1]
		for _, ref := range c.Evidence {
			if ref.At == c.End && ref != bounds[0] {
				bounds = []Ref{bounds[0], ref}
				break
			}
		}
		p.observed("time.cutoff", float64(c.End), bounds...)
		p.observed("time.offset", float64(c.End-c.Start), bounds...)
		p.observed("time.minute", float64(c.End/60000), bounds...)
		a, b, _ := FeatureInterval(x.Clock, c.Start, c.End)
		if c.Start == c.End && a < len(x.Clock) && x.Clock[a] == c.Start {
			p.observed("time.windows", 0, bounds...)
		} else if a == b {
			p.missing("time.windows", "no_clock_observation", bounds...)
		} else {
			p.observed("time.windows", float64(b-a), Ref{"clock_ms", a, x.Clock[a]}, Ref{"clock_ms", b - 1, x.Clock[b-1]})
		}
		if c.Side > 0 {
			p.stocks(lookup(c.Side, c.End), bounds)
			if c.Kind == "dual_range" {
				p.siteDistance(lookup(c.Side, c.Start), c)
			}
		}
		out.Points = append(out.Points, p)
	}
	return out, nil
}

func (p *PointFeatures) stocks(f *Frame, evidence []Ref) {
	if f == nil {
		for _, key := range stockKeys {
			p.missing(key, "no_exact_frame", evidence...)
		}
		return
	}
	ref := frame(*f)
	readings := [...]*float32{f.Food, f.Wood, f.Gold, f.Stone}
	total := 0.0
	complete := true
	for i, q := range readings {
		if q == nil || !finiteFeature(float64(*q)) || *q < 0 {
			p.missing(stockKeys[i], "missing_or_invalid_stock", ref)
			complete = false
			continue
		}
		total += float64(*q)
		p.observed(stockKeys[i], float64(*q), ref)
	}
	if complete {
		p.observed("economy.total", total, ref)
	} else {
		p.missing("economy.total", "incomplete_stock", ref)
	}
	for i, key := range stockKeys {
		key += "_share"
		if !complete {
			p.missing(key, "incomplete_stock", ref)
			continue
		}
		if v, ok := NormalizeRange(float64(*readings[i]), 0, total); ok {
			p.observed(key, v, ref)
		} else {
			p.missing(key, "zero_total", ref)
		}
	}
}

// A pair must be uniquely identified by two cited building rows at the
// same instant. A larger group has no canonical pair.
func (p *PointFeatures) siteDistance(f *Frame, c Candidate) {
	const key = "space.site_distance"
	if f == nil || len(c.Entities) != 2 || c.Entities[0] == c.Entities[1] {
		p.missing(key, "requires_two_selected_sites", c.Evidence...)
		return
	}
	var anchors []FeatureAnchor
	for _, id := range c.Entities {
		var selected *Site
		for i := range f.Sites {
			s := &f.Sites[i]
			if s.ID != id {
				continue
			}
			if selected != nil {
				p.Values = append(p.Values, FeatureValue{Key: key, Status: "conflict", Reason: "duplicate_site", Refs: slices.Clone(c.Evidence)})
				return
			}
			selected = s
		}
		if selected == nil || selected.Row <= 0 || selected.X == nil || selected.Y == nil || !finiteFeature(float64(*selected.X)) || !finiteFeature(float64(*selected.Y)) {
			p.missing(key, "missing_position", c.Evidence...)
			return
		}
		ref := Ref{"entities", selected.Row, f.At}
		if !slices.Contains(c.Evidence, ref) {
			p.missing(key, "uncited_site", c.Evidence...)
			return
		}
		anchors = append(anchors, FeatureAnchor{float64(*selected.X), float64(*selected.Y), ref})
	}
	a, b := anchors[0], anchors[1]
	p.observed(key, math.Hypot(a.X-b.X, a.Y-b.Y), a.Ref, b.Ref)
	p.Values[len(p.Values)-1].Anchors = anchors
}
