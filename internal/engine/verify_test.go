package engine

import "testing"

func TestVerifyRejectsEvidenceDrift(t *testing.T) {
	x := &Facts{Source: "recording", ID: "example", CommandEnd: 100, Tracks: map[string]int64{"commands": 2}, Events: []Event{
		{At: 20, Source: "commands", Kind: "build", Row: 1, Side: 1},
		{At: 40, Source: "commands", Kind: "unknown", Row: 2, Side: -1},
	}}
	r := analyze(t, x)
	v, err := Verify(x, r)
	if err != nil || v.Commands != 2 || v.ResidualCommands != 1 || v.ClassifiedCommands != 1 {
		t.Fatal(v, err)
	}
	for _, breakIt := range []func(*Report){
		func(r *Report) { r.Candidates = r.Candidates[1:]; delete(r.Summary.CandidateCounts, "build_order") },
		func(r *Report) { r.Candidates[0].Side = 2 },
		func(r *Report) { r.Candidates[0].Evidence[0].At++ },
		func(r *Report) {
			r.Candidates[1].Evidence = append(r.Candidates[1].Evidence, r.Candidates[0].Evidence[0])
		},
		func(r *Report) { r.Candidates[1].Evidence[0].Row = 9 },
	} {
		r = analyze(t, x)
		breakIt(r)
		if _, err := Verify(x, r); err == nil {
			t.Fatal("accepted corrupt report")
		}
	}
}

func TestConcurrentUnorderedFacts(t *testing.T) {
	x := data(100, 90)
	x.Events = []Event{{At: 100, Kind: "move", Side: 1, Source: "commands", Row: 1}, {At: 5, Kind: "unknown", Side: -1, Source: "commands", Row: 2}}
	for range 4 {
		t.Run("read", func(t *testing.T) {
			t.Parallel()
			r := analyze(t, x)
			if x.Frames[1].Side != 2 || x.Events[0].Row != 1 || r.Candidates[0].Start != 5 {
				t.Fatal("input reordered or analysis unsorted")
			}
		})
	}
}
