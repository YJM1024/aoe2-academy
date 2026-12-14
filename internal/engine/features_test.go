package engine

import (
	"math"
	"reflect"
	"testing"
)

func TestFeatureOperators(t *testing.T) {
	clock := []int64{0, 10, 20, 30}
	for _, tc := range []struct {
		lo, hi int64
		a, b   int
		ok     bool
	}{
		{10, 30, 1, 3, true}, {11, 20, 2, 2, true}, {0, 0, 0, 0, true}, {0, 31, 0, 4, true}, {2, 1, 0, 0, false}, {-1, 2, 0, 0, false},
	} {
		a, b, ok := FeatureInterval(clock, tc.lo, tc.hi)
		if a != tc.a || b != tc.b || ok != tc.ok {
			t.Fatal(tc, a, b, ok)
		}
	}
	for _, tc := range []struct {
		v, lo, hi, want float64
		ok              bool
	}{
		{5, 3, 7, .5, true}, {0, 0, 1, 0, true}, {9, 3, 7, 1.5, true}, {1, 1, 1, 0, false}, {1, 2, 1, 0, false}, {math.NaN(), 1, 2, 0, false}, {1, 0, math.Inf(1), 0, false},
	} {
		got, ok := NormalizeRange(tc.v, tc.lo, tc.hi)
		if got != tc.want || ok != tc.ok {
			t.Fatal(tc, got, ok)
		}
	}
}

func featureFor(t *testing.T, p PointFeatures, key string) FeatureValue {
	t.Helper()
	for _, v := range p.Values {
		if v.Key == key {
			return v
		}
	}
	t.Fatalf("missing %s", key)
	return FeatureValue{}
}

func TestFeaturesFrozenAndCited(t *testing.T) {
	x := data(1000, 4)
	for _, i := range []int{0, 2} {
		a, b := rangeSite(10), rangeSite(20)
		a.X, a.Y, b.X, b.Y = value(3), value(4), value(6), value(8)
		x.Frames[i].Sites = []Site{a, b}
	}
	f := &x.Frames[2]
	f.Food, f.Wood, f.Gold, f.Stone = value(50), value(100), value(50), value(0)
	r := analyze(t, x)
	read := func() FeatureSet {
		s, err := ExtractFeatures(x, r)
		if err != nil {
			t.Fatal(err)
		}
		return s
	}
	s := read()
	keys := map[string]bool{}
	priorities := map[string]bool{}
	for _, d := range s.Definitions {
		if keys[d.Key] || d.Unit == "" || d.Method == "" || d.Revision == "" || len(d.Tracks) == 0 || d.Layer == "" {
			t.Fatal(d)
		}
		for _, dep := range d.Dependencies {
			if !keys[dep] {
				t.Fatalf("unresolved dependency %s", dep)
			}
		}
		keys[d.Key] = true
		priorities[d.Priority] = true
	}
	if len(priorities) != 5 || len(s.Points) != 1 {
		t.Fatal(priorities, len(s.Points))
	}
	p := s.Points[0]
	for _, v := range p.Values {
		if !keys[v.Key] || len(v.Refs) == 0 {
			t.Fatal(v)
		}
		for _, ref := range v.Refs {
			if ref.At > p.Cutoff {
				t.Fatal(ref)
			}
		}
	}
	for k, want := range map[string]float64{"time.cutoff": 1000, "time.windows": 1, "time.offset": 1000, "economy.stone": 0, "economy.total": 200, "economy.wood_share": .5, "space.site_distance": 5} {
		v := featureFor(t, p, k)
		if v.Status != "observed" || v.Value == nil || *v.Value != want {
			t.Fatal(v, want)
		}
	}
	if v := featureFor(t, p, "space.site_distance"); len(v.Anchors) != 2 || v.Refs[0].At != 0 || v.Refs[1].Row != 20 {
		t.Fatal(v)
	}
	for i := range x.Frames {
		f := &x.Frames[i]
		if f.Side != 1 || f.At > 1000 {
			f.Wood = value(999)
		}
	}
	if !reflect.DeepEqual(s, read()) {
		t.Fatal("unrelated stock leaked")
	}
	for i := range x.Frames {
		f := &x.Frames[i]
		if f.Side == 1 && f.At == 0 {
			f.Sites[0].Y = nil
			if v := featureFor(t, read().Points[0], "space.site_distance"); v.Status != "unknown" || v.Value != nil {
				t.Fatal(v)
			}
			duplicate := f.Sites[0]
			duplicate.Row = 100
			f.Sites = append(f.Sites, duplicate)
			if v := featureFor(t, read().Points[0], "space.site_distance"); v.Status != "conflict" || v.Value != nil {
				t.Fatal(v)
			}
			break
		}
	}
	r.Candidates[0].Evidence = append(r.Candidates[0].Evidence, Ref{"frame", 2, 2000})
	if _, err := ExtractFeatures(x, r); err == nil {
		t.Fatal("accepted future citation")
	}
}

func TestFeaturesMissingAndZero(t *testing.T) {
	x := data(1000, 2)
	x.Events = []Event{{At: 500, Side: 1, Source: "commands", Row: 1, Kind: "unknown"}}
	f := &x.Frames[0]
	f.Food, f.Wood, f.Gold, f.Stone = value(0), value(0), value(0), value(0)
	r := analyze(t, x)
	s, err := ExtractFeatures(x, r)
	if err != nil || len(s.Points) != 2 {
		t.Fatal(err, len(s.Points))
	}
	for _, tc := range []struct {
		i           int
		key, reason string
	}{{0, "economy.wood_share", "zero_total"}, {1, "economy.wood", "no_exact_frame"}} {
		v := featureFor(t, s.Points[tc.i], tc.key)
		if v.Status != "unknown" || v.Reason != tc.reason || v.Value != nil {
			t.Fatal(v)
		}
	}
	x.Frames[0].Food = nil
	s, err = ExtractFeatures(x, r)
	if err != nil {
		t.Fatal(err)
	}
	if v := featureFor(t, s.Points[0], "economy.total"); v.Reason != "incomplete_stock" || v.Value != nil {
		t.Fatal(v)
	}
	r.Summary.View = "player"
	if _, err := ExtractFeatures(x, r); err == nil {
		t.Fatal("accepted player view")
	}
}
