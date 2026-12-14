package engine

import (
	"bytes"
	"encoding/json"
	"math"
	"reflect"
	"slices"
	"testing"
)

func TestProfilesActualTimeAndOrder(t *testing.T) {
	x := &Facts{Clock: []int64{40, 140, 340, 490, 6490, 6590}, CommandEnd: 9000}
	for i, w := range []float32{10, 40, 0, 10, 40, 20} {
		x.Frames = append(x.Frames, Frame{Side: 2, Window: i, At: x.Clock[i], Age: value(2), Wood: value(w)})
		if i != 1 {
			x.Frames = append(x.Frames, Frame{Side: 1, Window: i, At: x.Clock[i], Wood: value(80)})
		}
	}
	slices.Reverse(x.Frames)
	before, _ := json.Marshal(x)
	got := Profiles(x)
	after, _ := json.Marshal(x)
	if !bytes.Equal(before, after) {
		t.Fatal("input mutated")
	}
	if len(got) != 2 || got[0].Side != 1 || got[1].Side != 2 {
		t.Fatal("side order")
	}
	a, b := got[0], got[1]
	if a.ObservedMS != 250 || a.Observations != 5 || len(a.Spans) != 3 || a.Resources.Wood.Missing != 1 || a.Resources.Wood.Gaps[0].FirstWindow != 1 {
		t.Fatalf("missing side frame bridged: %+v", a)
	}
	if b.ObservedMS != 550 || b.GapLimitMS != 225 || len(b.Ages) != 2 || b.Ages[1].FirstWindow != 4 {
		t.Fatalf("clock gap bridged: %+v", b)
	}
	w := b.Resources.Wood
	if w.ObservedMS != 550 || *w.SampleMean != 20 || *w.TimeMean != 13000.0/550 || len(w.Gaps) != 1 ||
		w.Gaps[0].Reason != "clock_gap" || w.Gaps[0].FirstWindow != 3 || w.Gaps[0].LastWindow != 4 {
		t.Fatalf("wrong weighting or gap: %+v", w)
	}
	if *w.Min != (ProfileValue{2, 340, 0}) || *w.Max != (ProfileValue{1, 140, 40}) ||
		w.First.Window != 0 || w.Last.Window != 5 || *a.Resources.Wood.TimeMean != 80 {
		t.Fatal("extrema or cross-side contamination")
	}
	slices.Reverse(x.Frames)
	if !reflect.DeepEqual(got, Profiles(x)) {
		t.Fatal("dependent on frame order")
	}
}

func TestProfilesMissingAndInvalid(t *testing.T) {
	x := &Facts{Clock: []int64{0, 100, 200, 300, 400, 500}}
	for i, n := range []*float32{value(0), nil, value(-1), value(float32(math.NaN())), value(float32(math.Inf(1))), value(45)} {
		x.Frames = append(x.Frames, Frame{Window: i, At: x.Clock[i], Side: 1, Food: n, Gold: value(0), Population: value(8), MaxPopRaw: value(0)})
	}
	p := Profiles(x)[0]
	f, g, s := p.Resources.Food, p.Resources.Gold, p.Resources.Stone
	if f.Observations != 2 || f.ObservedMS != 0 || f.TimeMean != nil || *f.SampleMean != 22.5 || f.Invalid != 3 || f.Missing != 1 ||
		len(f.Gaps) != 2 || f.Gaps[1].Reason != "invalid" || f.Gaps[1].FirstWindow != 2 || f.Gaps[1].LastWindow != 4 {
		t.Fatalf("food %+v", f)
	}
	if s.Min != nil || s.Max != nil || s.TimeMean != nil || s.SampleMean != nil || s.Missing != 6 || len(s.Gaps) != 1 ||
		g.ObservedMS != 500 || *g.TimeMean != 0 || g.Min.Window != 0 || g.Max.Window != 0 {
		t.Fatal("zero, absent, or isolated field confused")
	}
	if _, err := json.Marshal(p); err != nil {
		t.Fatal(err)
	}
	for i := range x.Frames {
		x.Frames[i].MaxPopRaw = value(999)
	}
	if !reflect.DeepEqual(p, Profiles(x)[0]) {
		t.Fatal("maxPop used in profile")
	}
}

func TestProfilesPopulationAndEvidence(t *testing.T) {
	x := &Facts{Clock: []int64{0, 100, 200, 300, 400, 500, 600, 3600}}
	for i, at := range x.Clock {
		f := Frame{Side: 1, At: at, Window: i, Age: value(1), Population: value(10), Civilian: value(7), Military: value(3)}
		switch i {
		case 1:
			f.Military = nil
			f.Civilian = value(8)
		case 2:
			f.Population = value(11)
			f.Civilian = value(8)
		case 3:
			f.Age = nil
		case 4:
			f.Age = value(2)
			f.Civilian = value(6)
			f.Military = value(4)
		case 5:
			continue
		case 6, 7:
			f.Age = value(2)
			f.Military = value(float32(i))
		}
		x.Frames = append(x.Frames, f)
	}
	p := Profiles(x)[0]
	if len(p.Ages) != 5 || p.Ages[1].Age != -1 || p.Ages[2].Age != 2 || p.Ages[3].FirstWindow != 6 || p.Ages[4].FirstWindow != 7 {
		t.Fatal(p.Ages)
	}
	a := p.Ages[0]
	if a.Population.First.Value != 10 || a.Population.Last.Value != 11 || a.Military.ObservedMS != 0 || a.Civilian.Max.Window != 1 {
		t.Fatal(a)
	}
	c := p.PopulationChanges
	if len(c) != 3 || *c[0].CivilianDelta != 1 || c[0].MilitaryDelta != nil ||
		c[1].FirstWindow != 2 || *c[1].MilitaryDelta != 0 || c[2].LastWindow != 4 || *c[2].CivilianDelta != -1 || *c[2].MilitaryDelta != 1 {
		t.Fatal(c)
	}
}

func TestProfilesRawRowsAndQueues(t *testing.T) {
	x := &Facts{Clock: []int64{0, 100, 200, 300, 400}}
	for i, at := range x.Clock {
		f := Frame{Side: 1, Window: i, At: at, CombatEntities: map[int]int{83: 30},
			Sites: []Site{{ID: 42, Master: 87, Task: 4, Work: value(float32(i % 2)), Row: i + 10}}}
		if i == 3 {
			f.Sites = nil
			f.CombatEntities = nil
		}
		if i == 4 {
			f.CombatEntities[4] = 2
		}
		x.Frames = append(x.Frames, f)
	}
	p := Profiles(x)[0]
	a := p.Ages[0]
	if p.ObservedMS != 0 || a.Military.Max != nil || len(p.PopulationChanges) != 0 {
		t.Fatal("entity observations treated as player population")
	}
	if len(a.EntityRows) != 2 || a.EntityRows[0].LastWindow != 2 || a.EntityRows[1].ByMaster[4] != 2 {
		t.Fatal(a.EntityRows)
	}
	r := a.Production
	if len(r) != 3 || r[0].FirstRow != 10 || r[0].LastRow != 11 || r[0].LastWork != 1 || r[1].FirstWindow != 2 || r[2].FirstWindow != 4 {
		t.Fatal(r)
	}
	a.EntityRows[0].ByMaster[83] = 0
	if x.Frames[0].CombatEntities[83] != 30 {
		t.Fatal("aliased input map")
	}
}

func TestProfilesNoStateAndAmbiguousWindows(t *testing.T) {
	if len(Profiles(nil)) != 0 || len(Profiles(&Facts{Source: "recording", CommandEnd: 990, Events: []Event{{Side: 1}}})) != 0 {
		t.Fatal("invented state")
	}
	x := &Facts{Clock: []int64{10, 110, 210}, Frames: []Frame{
		{Side: 1, Window: 0, At: 10, Stone: value(10)},
		{Side: 1, Window: 1, At: 110, Stone: value(20)},
		{Side: 1, Window: 1, At: 110, Stone: value(25)},
		{Side: 1, Window: 2, At: 211, Stone: value(30)},
		{Side: -1, Window: 0, At: 10, Stone: value(1)},
	}}
	p := Profiles(x)
	if len(p) != 1 || p[0].ObservedMS != 0 || p[0].Resources.Stone.Missing != 2 || p[0].Resources.Stone.Max.Value != 10 {
		t.Fatal(p)
	}
}
