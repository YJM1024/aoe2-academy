package engine

import (
	"math"
	"reflect"
	"slices"
	"testing"
)

func TestProductionOnlyOrdersForRecordings(t *testing.T) {
	x := &Facts{Source: "recording", Events: []Event{
		{Source: "commands", Kind: "build", At: 10, Row: 1, Side: 2, BuildingID: new(uint32(70))},
		{Source: "commands", Kind: "queue", At: 11, Row: 2, Side: 2},
		{Source: "commands", Kind: "research", At: 12, Row: 3, Side: 2, Tech: 0},
		{Source: "commands", Kind: "unknown", At: 13, Row: 4},
		{Source: "commands", Kind: "delete", At: 14, Row: 5},
		// Wrongly attached observations must not upgrade a command-only source.
		{Source: "events", Kind: "lifeCycle", Tag: "constructed", At: 15, Row: 1, Side: 2},
	}, Transients: []Life{{ID: 5, Row: 2, Deleted: 16}}, Frames: []Frame{
		{At: 17, Side: 2, Sites: []Site{{ID: 6, Row: 3, Task: 4, Work: new(float32(2))}}},
	}}
	got := ProductionRecords(x, BehaviorSet{})
	if len(got) != 3 || got[0].Kind != "research_order" || *got[0].Task != 0 ||
		got[1].Kind != "queue_order" || got[1].Task != nil || got[2].Kind != "build_order" || *got[2].Building != 70 {
		t.Fatal(got)
	}
	for _, r := range got {
		if r.Source != "commands" || len(r.Prior) > 0 || r.Work != nil {
			t.Fatal("unexpected execution evidence", r)
		}
	}
}

func TestProductionCancellationNeedsAllEvidence(t *testing.T) {
	x := &Facts{Source: "sage", Clock: []int64{9000, 11000},
		Transients: []Life{{ID: 5, Side: 1, Row: 1, Created: 9900, Deleted: 10030}},
		Events: []Event{
			{Source: "events", Row: 1, Kind: "lifeCycle", Tag: "underConstruction", Entity: 5, Side: 1, At: 9900},
			{Source: "commands", Row: 1, Kind: "cancelbuild", Side: 1, Units: []int{5}, At: 10000},
		}}
	records := func() []ProductionRecord {
		b, _ := checkBehaviors(t, x)
		return ProductionRecords(x, b)
	}
	got := records()
	if len(got) != 3 || got[0].Kind != "cancel_build" || got[0].At != 10030 ||
		got[1].Kind != "cancelbuild_order" || got[2].Kind != "construction_started" ||
		len(got[1].Prior)+len(got[2].Prior) != 0 || !slices.Equal(got[0].Prior, []Ref{got[2].Ref, got[1].Ref}) {
		t.Fatal(got)
	}
	for _, side := range []int{-1, 2} {
		x.Events[1].Side = side
		got = records()
		if got[0].Kind != "building_removed" || len(got[0].Prior) != 0 || got[1].Side != side {
			t.Fatal("attributed an ambiguous cancellation", got)
		}
	}
	x.Events = x.Events[:1]
	if got = records(); len(got) != 2 || got[0].Kind != "building_removed" {
		t.Fatal(got)
	}
	x.Transients = nil
	x.Events = append(x.Events, Event{Source: "events", Row: 2, At: 10030, Side: 1, Entity: 5, Kind: "lifeCycle", Tag: "died"})
	if got = records(); len(got) != 2 || got[0].Kind != "construction_interrupted" || !slices.Equal(got[0].Prior, []Ref{got[1].Ref}) {
		t.Fatal(got)
	}
	x.Events[1].Tag = "constructed"
	if got = records(); got[0].Kind != "construction_completed" {
		t.Fatal(got)
	}
}

func TestProductionReadingsAndTies(t *testing.T) {
	x := &Facts{Source: "sage", Clock: []int64{100}, Frames: []Frame{{At: 100, Side: 1}},
		Events: []Event{
			{At: 100, Source: "events", Kind: "techStatus", Tag: "canceled", Row: 2, Side: 2, Tech: 4},
			{At: 100, Source: "commands", Kind: "research", Row: 1, Side: 0},
			{At: 100, Source: "events", Kind: "techStatus", Tag: "researching", Row: 1, Side: 2, Tech: 4},
		}}
	for i, value := range []*float32{new(float32(0)), new(float32(-1)), new(float32(math.NaN())), new(float32(math.Inf(1))), nil} {
		x.Frames[0].Sites = append(x.Frames[0].Sites, Site{ID: i + 1, Task: 7, Row: i + 1, Master: 87, Work: value})
	}
	x.Frames[0].Sites = append(x.Frames[0].Sites, Site{ID: 99, Task: -1, Row: 6})
	got := ProductionRecords(x, BehaviorSet{})
	slices.Reverse(x.Events)
	if !reflect.DeepEqual(got, ProductionRecords(x, BehaviorSet{})) || len(got) != 8 ||
		got[0].Side != -1 || got[0].Task != nil || got[6].Kind != "research_started" ||
		got[7].Kind != "research_canceled" || *got[7].Task != 4 {
		t.Fatal(got)
	}
	for i, r := range got[1:6] {
		if r.Kind != "progress" || *r.Task != 7 || *r.Entity != i+1 || *r.Building != 87 ||
			(i == 0 && (r.Work == nil || *r.Work != 0)) || (i > 0 && r.Work != nil) {
			t.Fatal(r)
		}
	}
}
