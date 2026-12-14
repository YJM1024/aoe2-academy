package engine

import (
	"reflect"
	"testing"
)

func checkBehaviors(t *testing.T, x *Facts) (BehaviorSet, map[string]int) {
	t.Helper()
	ordered, err := x.Ordered()
	if err != nil {
		t.Fatal(err)
	}
	got, err := DeriveBehaviors(ordered)
	if err != nil {
		t.Fatal(err)
	}
	again, err := DeriveBehaviors(ordered)
	if err != nil || !reflect.DeepEqual(got, again) {
		t.Fatal("unstable derivation", err)
	}
	ids := map[string]bool{}
	counts := map[string]int{}
	for _, a := range got.Actions {
		if ids[a.ID] || len(a.Evidence) == 0 {
			t.Fatal(a)
		}
		ids[a.ID] = true
		counts[a.Kind+"/"+a.Status]++
	}
	for _, p := range got.Patterns {
		for _, id := range p.ActionIDs {
			if !ids[id] {
				t.Fatal(p)
			}
		}
		if len(p.Evidence) == 0 || ids[p.ID] {
			t.Fatal(p)
		}
		ids[p.ID] = true
		counts[p.Kind]++
	}
	return got, counts
}

func TestBehaviorProductionBoundaries(t *testing.T) {
	x := &Facts{Clock: []int64{9900, 10000, 10100, 10200, 10300, 10400}}
	for i, at := range x.Clock {
		if i == 3 {
			continue
		}
		f := Frame{Side: 1, At: at, Window: i}
		for _, id := range []int{11, 12} {
			f.Sites = append(f.Sites, Site{ID: id, Row: 2*i + id, Task: 4, Master: 87, Work: value(float32(i % 2))})
		}
		x.Frames = append(x.Frames, f)
	}
	x.Frames[4].Sites = append(x.Frames[4].Sites, x.Frames[4].Sites[1])
	b, c := checkBehaviors(t, x)
	if c["parallel_production"] != 3 || c["parallel_progress"] != 1 || c["task_reset"] != 2 || c["task_progress"] != 3 {
		t.Fatal(c, b.Patterns)
	}
	x.Events = []Event{{Source: "events", Row: 1, Kind: "lifeCycle", Tag: "died", Entity: 11, Side: 1, At: 9950}}
	_, c = checkBehaviors(t, x)
	if c["parallel_progress"] != 0 || c["parallel_production"] != 4 {
		t.Fatal(c)
	}
	x.Frames[0].Sites[1].Work = nil
	_, c = checkBehaviors(t, x)
	if c["parallel_production"] != 3 {
		t.Fatal(c)
	}
}

func TestBehaviorTransient(t *testing.T) {
	x := &Facts{Clock: []int64{9000, 11000}, Transients: []Life{{ID: 5, Side: 1, Row: 1, Created: 9900, Deleted: 10030}}, Events: []Event{
		{Source: "events", Row: 1, Kind: "lifeCycle", Tag: "underConstruction", Entity: 5, Side: 1, At: 9900},
		{Source: "events", Row: 2, Kind: "lifeCycle", Tag: "died", Entity: 5, Side: 1, At: 10000},
		{Source: "commands", Row: 1, Kind: "cancelbuild", Units: []int{5}, Side: 1, At: 10000},
		{Source: "commands", Row: 2, Kind: "unknown", Side: -1, At: 10000},
	}}
	a, c := checkBehaviors(t, x)
	if c["cancel_build"] != 1 || c["unclassified/ordered"] != 1 || len(a.Patterns[0].Evidence) != 3 {
		t.Fatal(c)
	}
	x.Events[1], x.Events[2] = x.Events[2], x.Events[1]
	b, _ := checkBehaviors(t, x)
	if !reflect.DeepEqual(a, b) {
		t.Fatal("cross-track tie")
	}
	x.Events[1].Side = 2
	_, c = checkBehaviors(t, x)
	if c["cancel_build"] != 0 || c["construction/removed"] != 1 {
		t.Fatal(c)
	}
	x.Transients = nil
	_, c = checkBehaviors(t, x)
	if c["construction/interrupted"] != 1 {
		t.Fatal(c)
	}
	x.Events[2].Tag = "constructed"
	_, c = checkBehaviors(t, x)
	if c["construction/completed"] != 1 {
		t.Fatal(c)
	}
	x.Events[2].Side = 2
	_, c = checkBehaviors(t, x)
	if c["construction/completed"] != 0 || c["construction/ownership_boundary"] != 1 {
		t.Fatal(c)
	}
}

func TestBehaviorPairing(t *testing.T) {
	x := &Facts{Clock: []int64{0}, Events: []Event{
		{Source: "events", Kind: "techStatus", Tag: "researching", At: 10, Entity: 3, Tech: 5, Side: 1, Row: 1},
		{Source: "events", Kind: "techStatus", Tag: "canceled", At: 12, Entity: 3, Tech: 5, Side: 1, Row: 2},
	}}
	for _, i := range []int{4, 5} {
		x.Events = append(x.Events, Event{Source: "events", Kind: "garrison", Tag: "garrisoned", At: 10, Entity: i, Object: 8, Side: 1, Row: i}, Event{Source: "events", Kind: "garrison", Tag: "ungarrisoned", At: 20, Entity: i, Object: 8, Side: 1, Row: i + 2})
	}
	_, c := checkBehaviors(t, x)
	if c["synchronized_garrison"] != 1 || c["research/canceled"] != 1 {
		t.Fatal(c)
	}
	x.Events = append(x.Events, Event{Source: "events", Kind: "lifeCycle", Tag: "created", Entity: 8, At: 15, Row: 9})
	_, c = checkBehaviors(t, x)
	if c["garrison/exited"] != 0 {
		t.Fatal(c)
	}
}

func TestBehaviorParallelProgress(t *testing.T) {
	x := &Facts{Clock: []int64{9900, 10000, 10100}}
	for i, at := range x.Clock {
		f := Frame{At: at, Window: i, Side: 1}
		for _, id := range []int{1, 2} {
			f.Sites = append(f.Sites, Site{ID: id, Row: 2*i + id, Master: 87, Task: 4, Work: value(float32(i))})
		}
		x.Frames = append(x.Frames, f)
	}
	b, c := checkBehaviors(t, x)
	if c["parallel_progress"] != 1 || c["parallel_production"] != 1 || len(b.Actions) != 2 {
		t.Fatal(c)
	}
	for _, p := range b.Patterns {
		if p.Start != 9900 || p.End != 10100 || len(p.ActionIDs) == 2 && len(p.Evidence) != 6 {
			t.Fatal(p)
		}
	}
}

func TestBehaviorOnlyOrders(t *testing.T) {
	x := &Facts{Source: "recording", Events: []Event{
		{Source: "commands", Kind: "build", Side: 1, Row: 1, At: 9900},
		{Source: "commands", Kind: "build", Side: 1, Row: 2, At: 10000},
		{Source: "commands", Kind: "research", Side: 1, Row: 3, At: 10100},
	}}
	b, c := checkBehaviors(t, x)
	if len(b.Patterns) != 0 || len(b.Actions) != 3 || c["build_order/ordered"] != 2 || c["research_order/ordered"] != 1 {
		t.Fatal(b)
	}
}
