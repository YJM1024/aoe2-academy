package academy

import (
	"bytes"
	"encoding/json"
	"strings"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

func exampleFacts() *engine.Facts {
	x := &engine.Facts{ID: strings.Repeat("1", 64), Source: "sage", Tracks: map[string]int64{"world": 3, "players": 6, "entities": 2}, Clock: []int64{0, 1000, 2000}}
	for side := 1; side <= 2; side++ {
		for window, at := range x.Clock {
			wood := float32(50)
			f := engine.Frame{Window: window, At: at, Side: side, Wood: &wood}
			if side == 1 && window == 1 {
				work := float32(0.3)
				for id := 1; id <= 2; id++ {
					f.Sites = append(f.Sites, engine.Site{ID: id, Master: 87, Row: id, Task: 4, Work: &work})
				}
			}
			x.Frames = append(x.Frames, f)
		}
	}
	return x
}

func TestIncrementalEquivalence(t *testing.T) {
	svc, err := Open(t.TempDir())
	if err != nil {
		t.Fatal(err)
	}
	defer svc.Close()
	x := exampleFacts()
	check := func(events, first, second bool) *engine.Report {
		t.Helper()
		got, err := svc.Evaluate(x)
		if err != nil {
			t.Fatal(err)
		}
		want, err := engine.Analyze(x)
		if err != nil {
			t.Fatal(err)
		}
		a, ea := json.Marshal(got.Report)
		b, eb := json.Marshal(want)
		if ea != nil || eb != nil || !bytes.Equal(a, b) {
			t.Fatal("partial computation diverged from full evaluation")
		}
		expected := map[string]bool{"events": events, "player/1": first, "player/2": second}
		for _, d := range got.Dependencies {
			if want, ok := expected[d.Scope]; !ok || want != d.Reused || len(d.Digest) != 64 {
				t.Fatalf("unexpected reuse %+v", d)
			}
			delete(expected, d.Scope)
		}
		if len(expected) > 0 {
			t.Fatal("missing scopes", expected)
		}
		return got.Report
	}
	check(false, false, false)
	check(true, true, true)
	*x.Frames[1].Wood = 5
	if check(true, false, true).Summary.CandidateCounts["wood_low"] != 1 {
		t.Fatal("missing new interval")
	}
	x.Tracks["events"] = 1
	x.Events = []engine.Event{{At: 100, Kind: "lifeCycle", Tag: "constructed", Side: 1, Source: "events", Entity: 1, Row: 1}}
	r := check(false, false, true)
	if len(r.Candidates) == 0 || !strings.Contains(r.Candidates[0].Note+r.Candidates[len(r.Candidates)-1].Note, "100 ms") {
		t.Fatal("new construction evidence missing")
	}
	x.Events[0].Side = 2 // changed ownership affects both sides
	check(false, false, false)
	x.Events[0].Side = 1
	check(true, true, true)
	x.ID = strings.Repeat("2", 64)
	check(false, false, false)
	matches, err := svc.List()
	if err != nil || len(matches) != 0 {
		t.Fatal("alternate projections must stay private", err)
	}
}
