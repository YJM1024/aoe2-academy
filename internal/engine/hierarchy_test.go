package engine

import "testing"

func TestOrderRunsAndHierarchy(t *testing.T) {
	x := &Facts{ID: "commands"}
	add := func(side int, at int64, kind string) {
		x.Events = append(x.Events, Event{Source: "commands", Row: len(x.Events) + 1, At: at, Side: side, Kind: kind})
	}
	for _, at := range []int64{9500, 10100, 15100, 20101, 22000} {
		add(1, at, "build")
		add(2, at, "move")
		add(-1, at, "queue")
	}
	add(1, 23000, "unknown")
	add(1, 23100, "build")
	b, err := DeriveBehaviors(x)
	if err != nil || len(b.Actions) != len(x.Events) || len(b.Patterns) != 2 {
		t.Fatal(b, err)
	}
	for _, p := range b.Patterns {
		if len(p.ActionIDs) != 3 || p.Start != 9500 || p.End != 15100 {
			t.Fatal(p)
		}
	}
	r := &Report{Summary: Summary{View: "spectator", Match: x.ID, End: 24000}}
	h, err := MockHierarchy(r, b)
	if err != nil || h.Counts["L7"] != 2 || h.ReviewedPatterns != 2 || h.UnlinkedActions != 11 {
		t.Fatal(h, err)
	}
	h.Findings = h.Findings[:len(h.Findings)-1]
	h.Counts["L7"]--
	if VerifyHierarchy(r, b, h) == nil {
		t.Fatal("lost player summary")
	}
	h, _ = MockHierarchy(r, b)
	h.Findings[0].Inputs[0] = "dangling"
	if VerifyHierarchy(r, b, h) == nil {
		t.Fatal("accepted invalid evidence")
	}
	h, _ = MockHierarchy(r, b)
	b.Patterns[0].ActionIDs[0] = "bad"
	if VerifyHierarchy(r, b, h) == nil {
		t.Fatal("accepted invalid action")
	}
}

func TestEpisodesPreserveLongOverlap(t *testing.T) {
	a := []Finding{{Start: 0, End: 50000}, {Start: 50, End: 100}, {Start: 65000, End: 65500}, {Start: 80501, End: 81000}}
	g := episodes("match", a)
	if len(g) != 1 || len(g[0].Inputs) != 3 || g[0].End != 65500 {
		t.Fatal(g)
	}
}
