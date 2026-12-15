package engine

import (
	"encoding/json"
	"math"
	"reflect"
	"strings"
	"testing"
)

func blindExample() (*Facts, BlindSpec) {
	return &Facts{ID: "private-match", Source: "recording", CommandEnd: 4000, Gaps: []string{"secret note"},
		Events: []Event{
			{At: 999, Side: 1, Row: 1, Source: "commands", Kind: "build"},
			{At: 1000, Side: 2, Row: 2, Source: "commands", Kind: "build"},
			{At: 1000, Side: 1, Row: 3, Source: "commands", Kind: "move"},
			{At: 4000, Side: 1, Row: 4, Source: "commands", Kind: "build"},
		}}, BlindSpec{Seed: "study-a", Count: 4, Width: 1000, Pad: 1, Kind: "build_order", Side: 1}
}
func TestBlindWindows(t *testing.T) {
	x, c := blindExample()
	p, err := BlindWindows(x, c)
	if err != nil {
		t.Fatal(err)
	}
	if p.Population != 4 || len(p.Windows) != 4 || p.Windows[3].End != 4000 || p.Windows[0].End != 999 || p.Windows[1].Start != 1000 {
		t.Fatal(p)
	}
	for i, n := range []int{3, 3, 0, 1} {
		if len(p.Windows[i].Events) != n {
			t.Errorf("window %d: %+v", i, p.Windows[i])
		}
	}
	raw, _ := json.Marshal(p)
	for _, s := range []string{"secret note", "private-match", "Candidate", "Priority", "Samples", "study-a"} {
		if strings.Contains(string(raw), s) {
			t.Fatal("leak", s)
		}
	}
	c.Count = 2
	a, err := BlindWindows(x, c)
	if err != nil {
		t.Fatal(err)
	}
	b, _ := BlindWindows(x, c)
	if !reflect.DeepEqual(a, b) || len(a.Windows) != 2 || a.Windows[0].Start >= a.Windows[1].Start {
		t.Fatal(a, b)
	}
	x.Events[0].Kind = "move"
	d, _ := BlindWindows(x, c)
	if d.Packet == a.Packet {
		t.Fatal("no content binding")
	}
	for i, w := range a.Windows {
		if d.Windows[i].Start != w.Start {
			t.Fatal("selection reacted to event kind")
		}
	}
}
func TestBlindComparison(t *testing.T) {
	x, c := blindExample()
	p, _ := BlindWindows(x, c)
	answers := []BlindAnswer{{p.Packet, 3000, "no", "review 4"}, {p.Packet, 0, "yes", "line 1"}, {p.Packet, 1000, "no", "line 2 belongs to 2"}, {p.Packet, 2000, "unknown", "gap"}}
	r, err := CompareBlind(x, c, answers)
	if err != nil || r.AgreedYes != 1 || r.AgreedNo != 1 || r.OnlyReviewer != 0 || r.OnlyProgram != 1 || r.Unknown != 1 || len(r.Rows) != 4 || len(r.Rows[3].Candidates) != 1 {
		t.Fatal(r, err)
	}
	answers[3].Verdict = "yes"
	r, err = CompareBlind(x, c, answers)
	if err != nil || r.OnlyReviewer != 1 || r.Unknown != 0 {
		t.Fatal(r, err)
	}
	for _, bad := range []BlindAnswer{{p.Packet, 1000, "yes", "dup"}, {p.Packet, 4000, "yes", "tail"}, {p.Packet, 2000, "", "bad"}, {p.Packet, 2000, "unknown", "  "}, {"other", 2000, "no", "wrong"}} {
		answers[3] = bad
		if _, err := CompareBlind(x, c, answers); err == nil {
			t.Fatal(bad)
		}
	}
	if _, err := CompareBlind(x, c, answers[:3]); err == nil {
		t.Fatal("missing label")
	}
	answers[3] = BlindAnswer{p.Packet, 2000, "yes", "new note"}
	x.Events[2].Entity++
	if _, err := CompareBlind(x, c, answers); err == nil {
		t.Fatal("changed content")
	}
}
func TestBlindTrackAndBounds(t *testing.T) {
	x, c := blindExample()
	for _, edit := range []func(*Facts, *BlindSpec){
		func(_ *Facts, c *BlindSpec) { c.Seed = "  " }, func(_ *Facts, c *BlindSpec) { c.Count = 0 },
		func(_ *Facts, c *BlindSpec) { c.Pad = 1001 }, func(_ *Facts, c *BlindSpec) { c.Width = math.MaxInt64 },
		func(_ *Facts, c *BlindSpec) { c.Kind = "dual_range" }, func(_ *Facts, c *BlindSpec) { c.Side = 3 },
		func(x *Facts, _ *BlindSpec) { x.Events[0].At = -1 }, func(x *Facts, _ *BlindSpec) { x.CommandEnd = math.MaxInt64 },
	} {
		x, c := blindExample()
		edit(x, &c)
		if _, e := BlindWindows(x, c); e == nil {
			t.Fatal("invalid plan accepted", c)
		}
	}
	c.Kind = "wood_low"
	x.Source = "sage"
	x.Clock = []int64{999, 1000, 3000}
	x.Frames = []Frame{{At: 1000, Window: 1, Side: 1}, {At: 3000, Window: 2, Side: 1}}
	x.Transients = []Life{{Created: 2, Deleted: 3000, Row: 1}}
	c.Pad = 0
	for _, kind := range []string{"wood_low", "military_drop", "dual_range", "tower_observed", "maxpop_zero"} {
		missing := c
		missing.Kind = kind
		if _, err := BlindWindows(x, missing); err == nil {
			t.Fatalf("empty frames offered as %s evidence", kind)
		}
	}
	wood := float32(35)
	x.Frames[0].Wood = &wood
	p, err := BlindWindows(x, c)
	if err != nil || len(p.Windows[1].Frames) != 1 || len(p.Windows[3].Transients) != 1 || len(p.Windows[0].Clock) != 1 {
		t.Fatal(err, p)
	}
}

func TestBlindPartition(t *testing.T) {
	// Exercise full and sparse draws, including sub-window games, a final
	// clock on an exact boundary, and the maximum context for each draw.
	for _, end := range []int64{1, 999, 1000, 1001, 2999, 3000, 3001, 98437} {
		for _, count := range []int{1, 7, 256} {
			x, c := blindExample()
			x.CommandEnd = end
			x.Events = nil
			for at := int64(0); at < end; at += 137 {
				x.Events = append(x.Events, Event{At: at, Source: "commands", Row: len(x.Events) + 1, Kind: "move", Side: 1})
			}
			x.Events = append(x.Events, Event{At: end, Source: "commands", Row: len(x.Events) + 1, Kind: "build", Side: 1})
			c.Count, c.Pad = count, c.Width
			p, err := BlindWindows(x, c)
			if err != nil {
				t.Fatal(err)
			}
			if len(p.Windows) != min(count, int(p.Population)) {
				t.Fatal("draw size")
			}
			total := 0
			for i, w := range p.Windows {
				if i > 0 && w.Start <= p.Windows[i-1].End {
					t.Fatal("overlap")
				}
				var expected []Event
				for _, ev := range x.Events {
					if w.From <= ev.At && ev.At <= w.To {
						expected = append(expected, ev)
					}
					if w.Start <= ev.At && ev.At <= w.End {
						total++
					}
				}
				if !reflect.DeepEqual(w.Events, expected) {
					t.Fatal("context mismatch", end, count, i)
				}
			}
			if int64(count) >= p.Population && total != len(x.Events) {
				t.Fatal("incomplete partition")
			}
		}
	}
}

func TestBlindOrdersBothPlayersWithoutMutatingFacts(t *testing.T) {
	wood := float32(35)
	x := &Facts{ID: "two-sides", Source: "sage", Clock: []int64{100, 200},
		Frames: []Frame{
			{Window: 0, At: 100, Side: 1, Wood: &wood},
			{Window: 1, At: 200, Side: 1, Wood: &wood},
			{Window: 0, At: 100, Side: 2, Wood: &wood},
		},
		Transients: []Life{{Deleted: 150}, {Deleted: 120}},
	}
	p, err := BlindWindows(x, BlindSpec{Seed: "order", Count: 1, Width: 1000, Kind: "wood_low", Side: 1})
	if err != nil {
		t.Fatal(err)
	}
	w := p.Windows[0]
	if w.Frames[1].Side != 2 || w.Frames[1].At != 100 || w.Transients[0].Deleted != 120 {
		t.Fatal("observations are not chronological across players")
	}
	if x.Frames[1].Side != 1 || x.Transients[0].Deleted != 150 {
		t.Fatal("source order changed")
	}
}
