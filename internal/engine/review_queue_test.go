package engine

import (
	"math"
	"reflect"
	"slices"
	"strings"
	"testing"
)

func reviewOrders() *Facts {
	x := &Facts{ID: "orders", Source: "recording", CommandEnd: 20001}
	add := func(at int64, side int, kind string) {
		x.Events = append(x.Events, Event{At: at, Side: side, Kind: kind, Source: "commands", Row: len(x.Events) + 1})
	}
	add(0, -1, "unknown")
	add(9999, 1, "move")
	add(10000, 2, "build")
	add(10000, 1, "move")
	add(10000, 2, "build")
	add(15000, 1, "move")
	add(15000, 2, "build")
	add(20001, 1, "move")
	add(20001, 1, "game")
	add(20001, -1, "unknowncommand")
	return x
}

func reviewInput(t *testing.T, x *Facts) (*Report, BehaviorSet, Hierarchy) {
	t.Helper()
	r := analyze(t, x)
	b, _ := checkBehaviors(t, x)
	h, err := MockHierarchy(r, b)
	if err != nil {
		t.Fatal(err)
	}
	return r, b, h
}

func reviewQueue(t *testing.T, x *Facts) ReviewQueue {
	t.Helper()
	r, b, h := reviewInput(t, x)
	q, err := BuildReviewQueue(x, r, b, h)
	if err != nil {
		t.Fatal(err)
	}
	return q
}

func TestReviewQueueAccounting(t *testing.T) {
	x := reviewOrders()
	r, b, h := reviewInput(t, x)
	q, err := BuildReviewQueue(x, r, b, h)
	if err != nil {
		t.Fatal(err)
	}
	want := ReviewCounts{Commands: 10, Actions: 10, LinkedActions: 6, UnlinkedActions: 4, Patterns: 2,
		UnresolvedPatterns: 1, RawUnknownCommands: 1, UnmappedCommands: 2, UnknownCommands: 3, Items: 5}
	if q.Counts != want || len(q.Items) != want.Items || q.Counts.UnlinkedActions != h.UnlinkedActions ||
		q.Match != x.ID || !q.Mock || q.Provider != h.Provider || q.View != "spectator" || len(q.Limits) == 0 {
		t.Fatalf("bad queue %+v", q)
	}
	seen := map[string]bool{}
	for i, p := range q.Items {
		found, err := q.Find(p.ID)
		if err != nil || !reflect.DeepEqual(p, found) {
			t.Fatal(p.ID, err)
		}
		if i > 0 {
			prev := q.Items[i-1]
			if p.Start < prev.Start || p.Start == prev.Start && (p.Side < prev.Side || p.Side == prev.Side && p.ID <= prev.ID) {
				t.Fatalf("bad order %v %v", prev, p)
			}
		}
		for _, id := range p.ActionIDs {
			if seen[id] {
				t.Fatal("counted twice", id)
			}
			seen[id] = true
		}
		switch p.Reason {
		case "unresolved_pattern":
			if p.Kind != "repeat_move" || p.PatternID == "" || p.FindingID == "" || p.Start != 9999 || p.End != 15000 ||
				len(p.ActionIDs) != 3 || !slices.Equal(p.Evidence, []Ref{row(x.Events[1]), row(x.Events[3]), row(x.Events[5])}) {
				t.Fatal(p)
			}
		case "unknown_command":
			if p.Kind != "unclassified" || x.Events[p.Evidence[0].Row-1].Kind != p.CommandKind || len(p.ActionIDs) != 1 {
				t.Fatal(p)
			}
		case "unlinked_action":
			if p.Kind != "move_order" || p.Start != 20001 || p.Start != p.End {
				t.Fatal(p)
			}
		default:
			t.Fatal(p)
		}
	}
	if len(seen) != 7 {
		t.Fatal(seen)
	}
	// Membership order within each pattern matters, input list order does not.
	slices.Reverse(b.Actions)
	slices.Reverse(b.Patterns)
	x.Events[0], x.Events[5] = x.Events[5], x.Events[0]
	again, err := BuildReviewQueue(x, r, b, h)
	if err != nil || !reflect.DeepEqual(q, again) || x.Events[0].At != 15000 {
		t.Fatal("unstable projection or mutated caller", err)
	}
}

func TestReviewQueueNoLimit(t *testing.T) {
	x := &Facts{ID: "empty", Source: "recording"}
	if q := reviewQueue(t, x); q.Counts != (ReviewCounts{}) || len(q.Items) != 0 {
		t.Fatal(q)
	}
	for i := 1; i <= 4097; i++ {
		x.Events = append(x.Events, Event{Row: i, Source: "commands", At: 10000, Side: -1, Kind: "unknown"})
	}
	q := reviewQueue(t, x)
	if len(q.Items) != len(x.Events) || q.Counts.RawUnknownCommands != len(x.Events) || q.Counts.UnlinkedActions != q.Counts.Items {
		t.Fatal(q.Counts)
	}
	rows := map[int]bool{}
	for _, p := range q.Items {
		rows[p.Evidence[0].Row] = true
	}
	if len(rows) != len(x.Events) {
		t.Fatal("lost tied command rows")
	}
}

func TestReviewQueueRejectsDrift(t *testing.T) {
	for name, breakIt := range map[string]func(*Facts, *Report, *BehaviorSet, *Hierarchy){
		"other match":    func(x *Facts, _ *Report, _ *BehaviorSet, _ *Hierarchy) { x.ID = "other" },
		"report row":     func(_ *Facts, r *Report, _ *BehaviorSet, _ *Hierarchy) { r.Candidates[0].Evidence[0].Row++ },
		"wrong provider": func(_ *Facts, _ *Report, _ *BehaviorSet, h *Hierarchy) { h.Mock = false },
		"stale event count": func(_ *Facts, r *Report, _ *BehaviorSet, h *Hierarchy) {
			r.Summary.Audit.Events--
			h.Counts["L0"]--
		},
		"missing action":  func(_ *Facts, _ *Report, b *BehaviorSet, _ *Hierarchy) { b.Actions = b.Actions[1:] },
		"dangling member": func(_ *Facts, _ *Report, b *BehaviorSet, _ *Hierarchy) { b.Patterns[0].ActionIDs[0] = "bad" },
		"duplicate member": func(_ *Facts, _ *Report, b *BehaviorSet, _ *Hierarchy) {
			b.Patterns[0].ActionIDs = append(b.Patterns[0].ActionIDs, b.Patterns[0].ActionIDs[0])
		},
		"borrowed evidence": func(_ *Facts, _ *Report, b *BehaviorSet, _ *Hierarchy) {
			b.Patterns[0].Evidence[0] = b.Patterns[1].Evidence[0]
		},
		"changed action": func(_ *Facts, _ *Report, b *BehaviorSet, _ *Hierarchy) { b.Actions[0].Evidence[0].Row++ },
		"wrong side":     func(_ *Facts, _ *Report, b *BehaviorSet, _ *Hierarchy) { b.Actions[0].Side = 2 },
		"lost finding":   func(_ *Facts, _ *Report, _ *BehaviorSet, h *Hierarchy) { h.Findings = h.Findings[1:] },
		"false resolution": func(_ *Facts, _ *Report, _ *BehaviorSet, h *Hierarchy) {
			for i, f := range h.Findings {
				if f.Kind == "repeat_move" && f.Layer == "L3" {
					h.Findings[i].Status = "candidate"
				}
			}
		},
		"both omit": func(_ *Facts, r *Report, b *BehaviorSet, h *Hierarchy) {
			b.Actions = b.Actions[1:]
			*h, _ = MockHierarchy(r, *b)
		},
	} {
		t.Run(name, func(t *testing.T) {
			x := reviewOrders()
			r, b, h := reviewInput(t, x)
			breakIt(x, r, &b, &h)
			if q, err := BuildReviewQueue(x, r, b, h); err == nil || len(q.Items) != 0 {
				t.Fatal("accepted broken input")
			}
		})
	}
}

func TestReviewQueueSharedProgress(t *testing.T) {
	x := &Facts{ID: "production", Clock: []int64{9999, 10000, 10001}}
	for i, at := range x.Clock {
		f := Frame{Side: 1, Window: i, At: at}
		for _, id := range []int{1, 2} {
			f.Sites = append(f.Sites, Site{ID: id, Master: 87, Task: 4, Work: value(float32(i)), Row: 2*i + id})
		}
		x.Frames = append(x.Frames, f)
	}
	q := reviewQueue(t, x)
	if q.Counts.LinkedActions != 2 || q.Counts.Patterns != 4 || q.Counts.UnresolvedPatterns != 2 || q.Counts.Items != 2 {
		t.Fatal(q.Counts)
	}
	for _, p := range q.Items {
		c, err := q.Clip(x, p.ID, 0)
		if err != nil || c.From != 9999 || c.To != 10001 || len(c.Frames) != 3 || len(c.Evidence) != 2 ||
			c.Evidence[0].Site.ID != c.Evidence[1].Site.ID || c.Evidence[1].Site.Row != c.Evidence[0].Site.Row+4 {
			t.Fatal(c, err)
		}
	}
	first := q.Items[0]
	x.Frames[2].Sites[first.Evidence[0].Row-1].Row = first.Evidence[0].Row
	if _, err := q.Clip(x, q.Items[0].ID, 0); err == nil {
		t.Fatal("lost terminal site")
	}
	r, b, h := reviewInput(t, x)
	if _, err := BuildReviewQueue(x, r, b, h); err == nil {
		t.Fatal("ambiguous entity row")
	}
}

func TestReviewQueueClip(t *testing.T) {
	x := reviewOrders()
	q := reviewQueue(t, x)
	p := q.Items[0]
	c, err := q.Clip(x, p.ID, 120000)
	if err != nil || !c.Mock || !strings.HasPrefix(c.Item.ID, "action/") || c.From != 0 || c.To != 120000 ||
		len(c.Evidence) != 1 || c.Evidence[0].Event.Side != -1 || len(c.Events) != len(x.Events) || len(c.Frames) != 0 {
		t.Fatal(c, err)
	}
	c.Item.Evidence[0].Row++
	c.Item.ActionIDs[0] = "changed"
	if p.Evidence[0].Row != 1 || p.ActionIDs[0] == "changed" {
		t.Fatal("clip aliases queue")
	}
	for _, pad := range []int64{-1, 120001, math.MaxInt64} {
		if _, err := q.Clip(x, p.ID, pad); err == nil {
			t.Fatal("accepted padding", pad)
		}
	}
	if _, err := q.Clip(x, "unknown", 0); err == nil {
		t.Fatal("accepted unknown id")
	}
	dup := q
	dup.Items = append(slices.Clone(q.Items), p)
	if _, err := dup.Clip(x, p.ID, 0); err == nil {
		t.Fatal("accepted duplicate id")
	}
	x.ID = "other"
	if _, err := q.Clip(x, p.ID, 0); err == nil {
		t.Fatal("accepted another match")
	}
	x.ID = q.Match
	x.Events[0].Side = 2
	if _, err := q.Clip(x, p.ID, 0); err == nil {
		t.Fatal("accepted mismatched command side")
	}
	x.Events[0].Side = -1
	x.Events = append(x.Events, x.Events[0])
	if _, err := q.Clip(x, p.ID, 0); err == nil {
		t.Fatal("accepted ambiguous source")
	}
}

func TestReviewQueueClipOverflow(t *testing.T) {
	x := &Facts{ID: "last", Source: "recording", Events: []Event{{Source: "commands", Kind: "move", Row: 1, At: math.MaxInt64, Side: 1}}}
	q := reviewQueue(t, x)
	if _, err := q.Clip(x, q.Items[0].ID, 1); err == nil {
		t.Fatal("overflowing interval")
	}
}

func TestReviewQueueLifeBetweenFrames(t *testing.T) {
	x := &Facts{ID: "between", Clock: []int64{9000, 11000},
		Events:     []Event{{Source: "events", Row: 1, Kind: "lifeCycle", Tag: "underConstruction", Entity: 7, Side: 1, At: 9999}},
		Transients: []Life{{ID: 7, Side: 1, Row: 2, Created: 9999, Deleted: 10001}}}
	q := reviewQueue(t, x)
	c, err := q.Clip(x, q.Items[0].ID, 0)
	if err != nil || c.From != 9999 || c.To != 10001 || len(c.Evidence) != 2 || c.Evidence[1].Life.ID != 7 ||
		len(c.Transients) != 1 || len(c.Frames) != 0 {
		t.Fatal(c, err)
	}
}

func TestReviewQueueBindsPatternRows(t *testing.T) {
	x := reviewOrders()
	q := reviewQueue(t, x)
	for _, item := range q.Items {
		if item.Kind != "repeat_move" {
			continue
		}
		if _, err := q.Clip(x, item.ID, 0); err != nil {
			t.Fatal(err)
		}
		// Same match, track, row, actor and time, but a different action.
		x.Events[3].Kind = "build"
		if _, err := q.Clip(x, item.ID, 0); err == nil {
			t.Fatal("accepted altered command within pattern")
		}
		x.Events[3].Kind = "move"
		x.Events[3].Entity++
		if _, err := q.Clip(x, item.ID, 0); err == nil {
			t.Fatal("accepted substitute target")
		}
		x.Events[3].Entity--
		x.Events[0].Kind = "stop"
		if _, err := q.Clip(x, item.ID, 0); err != nil {
			t.Fatal("unrelated command invalidated this item", err)
		}
		return
	}
	t.Fatal("missing repeat_move")
}
