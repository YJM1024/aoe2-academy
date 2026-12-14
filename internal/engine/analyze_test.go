package engine

import (
	"encoding/json"
	"slices"
	"testing"
)

func value(n float32) *float32 { return &n }
func data(step int64, n int) *Facts {
	x := &Facts{ID: "fixture", Tracks: map[string]int64{"entities": 1, "players": int64(n * 2)}}
	for i := 0; i < n; i++ {
		t := int64(i) * step
		x.Clock = append(x.Clock, t)
		for _, side := range []int{1, 2} {
			x.Frames = append(x.Frames, Frame{At: t, Window: i, Side: side, Wood: value(100), Age: value(1), Population: value(4), MaxPopRaw: value(1)})
		}
	}
	return x
}
func rangeSite(id int) Site { return Site{ID: id, Row: id, Master: 87, Task: 4, Work: value(0)} }
func analyze(t *testing.T, x *Facts) *Report {
	t.Helper()
	r, e := Analyze(x)
	if e != nil {
		t.Fatal(e)
	}
	return r
}
func TestPerPlayerSampling(t *testing.T) {
	x := data(100, 601)
	for i := 301; i < 304; i++ {
		x.Frames[i*2].Sites = []Site{rangeSite(10), rangeSite(20)}
	}
	x.Frames[100].Wood = value(0)
	x.Frames[102].Wood = nil
	x.Frames[104].Wood = value(24)
	r := analyze(t, x)
	a := r.Summary.Audit
	if r.Summary.CandidateCounts["dual_range"] != 1 || r.Summary.CandidateCounts["wood_low"] != 2 || a.Fixed10Missed["dual_range"] != 1 || len(a.AdaptiveMissed) != 0 {
		t.Fatalf("%+v", r.Summary)
	}
	if a.Retained >= a.Observations/2 {
		t.Fatalf("quiet samples not reduced: %+v", a)
	}
	marks := map[[2]int]bool{}
	steps := map[int64]bool{}
	for _, s := range r.Samples {
		marks[[2]int{s.Side, s.Window}] = true
		steps[s.TargetMS] = true
	}
	for _, i := range []int{0, 49, 50, 51, 52, 53, 300, 301, 303, 304, 600} {
		if !marks[[2]int{1, i}] {
			t.Errorf("dropped boundary %d", i)
		}
	}
	if marks[[2]int{2, 301}] {
		t.Error("unrelated player was densified")
	}
	for _, step := range []int64{100, 500, 1000, 2000, 5000, 10000} {
		if !steps[step] {
			t.Errorf("missing %d", step)
		}
	}
	if len(x.Frames) != 1202 {
		t.Fatal("lost original facts")
	}
}
func TestRangeValidity(t *testing.T) {
	for _, other := range []Site{rangeSite(10), {ID: 2, Master: 87, Task: 4}, {ID: 3, Master: 87, Task: 22, Work: value(1)}, {ID: 4, Master: 11, Task: 4, Work: value(1)}} {
		x := data(1000, 3)
		x.Frames[2].Sites = []Site{rangeSite(10), other}
		if len(analyze(t, x).Candidates) > 0 {
			t.Errorf("false range: %+v", other)
		}
	}
	x := data(1000, 5)
	for i := range x.Frames {
		if x.Frames[i].Side == 1 {
			x.Frames[i].Sites = []Site{rangeSite(10), rangeSite(20)}
		}
	}
	x.Frames = slices.Delete(x.Frames, 4, 5)
	r := analyze(t, x)
	if r.Summary.Audit.Gaps != 1 || len(r.Candidates) != 2 {
		t.Fatal("missing observation bridged")
	}
}
func TestClockAndGeneration(t *testing.T) {
	x := data(1000, 2)
	x.Clock[1] = 0
	if _, e := Analyze(x); e == nil {
		t.Error("bad clock accepted")
	}
	x = data(1000, 2)
	x.Frames = append(x.Frames, x.Frames[0])
	if _, e := Analyze(x); e == nil {
		t.Error("duplicate accepted")
	}
	old := Event{At: 1, Source: "events", Row: 1, Kind: "lifeCycle", Tag: "constructed", Entity: 5, Side: 1}
	death := old
	death.Tag = "died"
	death.At = 2
	if len(construction([]Event{old, death}, 5, 1, 3)) != 0 {
		t.Error("recycled entity")
	}
}
func TestTransientAndNegativeCases(t *testing.T) {
	for _, tc := range []struct {
		side  int
		at    int64
		count int
	}{{1, 908, 1}, {2, 908, 0}, {-1, 908, 0}, {1, 95, 0}, {1, 930, 0}} {
		x := data(1000, 2)
		x.Transients = []Life{{5, 1, 7, 102, 921}}
		x.Events = []Event{{Source: "commands", Kind: "cancelbuild", At: tc.at, Side: tc.side, Row: 1, Units: []int{5}}, {Source: "events", Kind: "lifeCycle", Tag: "underConstruction", Entity: 5, At: 102, Side: 1, Row: 1}}
		r := analyze(t, x)
		if r.Summary.CandidateCounts["cancel_build"] != tc.count {
			t.Fatal(tc)
		}
		if tc.count > 0 {
			clip, e := x.Clip(r.Candidates[0], 0)
			if e != nil || len(clip.Evidence) != 3 || len(clip.Events) != 2 || len(clip.Frames) != 0 {
				t.Fatal("transient evidence", clip, e)
			}
		} else if r.Summary.CandidateCounts["unclassified"] != 1 {
			t.Fatal("unmatched command lost")
		}
	}
}
func TestGarrisonAmbiguity(t *testing.T) {
	x := data(1000, 2)
	a := Event{Source: "events", Kind: "garrison", Tag: "garrisoned", Entity: 4, Object: 7, At: 100, Side: 1, Row: 1}
	b := a
	b.Tag = "ungarrisoned"
	b.At = 200
	b.Row = 2
	x.Events = []Event{a, b}
	if analyze(t, x).Summary.Audit.BetweenFrames != 1 {
		t.Fatal("missed interval")
	}
	x.Events = append(x.Events, b)
	if analyze(t, x).Summary.Audit.GarrisonPairs != 0 {
		t.Fatal("accepted ambiguous exit")
	}
}
func TestCommandsOnly(t *testing.T) {
	x := &Facts{Source: "recording", CommandEnd: 5000, Events: []Event{{Source: "commands", Row: 1, At: 123, Side: 2, Kind: "build"}, {Source: "commands", Row: 2, At: 124, Side: -1, Kind: "unknown"}}}
	r := analyze(t, x)
	for _, check := range r.Summary.Coverage {
		if check.Topic == "dual_range" && check.Status != "unknown" {
			t.Fatal("reported missing state as negative")
		}
		if check.Topic == "player_decision" && check.Status != "unknown" {
			t.Fatal("false visibility")
		}
	}
	if len(r.Samples) != 0 || r.Summary.CandidateCounts["build_order"] != 1 || r.Summary.End != 5000 || len(r.Candidates) != 2 {
		t.Fatal(r)
	}
}
func TestMockGuard(t *testing.T) {
	x := data(1000, 4)
	x.Frames[4].Wood = value(10)
	r := analyze(t, x)
	p := r.Candidates[0]
	for _, mode := range []string{"overview", "preview", "point"} {
		id := ""
		if mode == "point" {
			id = p.ID
		}
		c, e := r.Card(mode, id, "")
		if e != nil || Check(c, Mock(c)) != nil {
			t.Fatal(mode, e)
		}
		a := Mock(c)
		a.Claims[0].Refs[0].Row++
		if Check(c, a) == nil {
			t.Error("accepted fabricated citation")
		}
		a = Mock(c)
		a.Claims[0].Text += "必然获胜"
		if Check(c, a) == nil {
			t.Error("accepted unsupported text")
		}
		a = Mock(c)
		a.Mock = false
		if Check(c, a) == nil {
			t.Error("unlabelled mock")
		}
		c.Cutoff = 0
		if Check(c, Mock(c)) == nil {
			t.Error("future evidence")
		}
	}
	r.Summary.View = "player"
	if _, e := r.Card("point", p.ID, ""); e == nil {
		t.Fatal("player view opened")
	}
}
func TestDeterminism(t *testing.T) {
	x := data(100, 130)
	for i := 0; i < 100; i++ {
		x.Frames[i].Wood = value(float32((i / 2) % 2 * 50))
	}
	a, _ := json.Marshal(analyze(t, x))
	b, _ := json.Marshal(analyze(t, x))
	if !slices.Equal(a, b) {
		t.Fatal("unstable order or ID")
	}
}

func TestSitesAdaptIndependently(t *testing.T) {
	x := data(100, 401)
	for i := range x.Frames {
		f := &x.Frames[i]
		if f.Side != 1 {
			continue
		}
		active := Site{ID: 10, Master: 87, Task: -1}
		if f.Window >= 151 && f.Window < 154 {
			active.Task = 4
			active.Work = value(1)
		}
		f.Sites = []Site{active, {ID: 20, Master: 87, Task: -1}}
	}
	active, quiet := x.SiteTrack(1, 10), x.SiteTrack(1, 20)
	if len(active) <= len(quiet) || len(quiet) != 5 || len(x.SiteTrack(2, 10)) != 0 {
		t.Fatal("site isolation", len(active), len(quiet))
	}
	for _, window := range []int{150, 151, 153, 154} {
		if !slices.ContainsFunc(active, func(s SiteSample) bool { return s.Window == window }) {
			t.Errorf("missing queue boundary %d", window)
		}
	}
}
