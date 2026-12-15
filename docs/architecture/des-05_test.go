package architecture

import (
	"fmt"
	"os"
	"slices"
	"strings"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/ingest"
)

// Read both authorized exports afresh. Never log paths, identifiers or raw errors.
func TestDES05Sources(t *testing.T) {
	paths := []string{os.Getenv("AOE_PLAYBACK_KOTD4"), os.Getenv("ACADEMY_DES05_CANCEL")}
	if paths[0] == "" || paths[1] == "" {
		t.Skip("both AOE_PLAYBACK_KOTD4 and ACADEMY_DES05_CANCEL are required for the two-export check")
	}
	rows := tableRows(t, read(t, "des-05.md"), "[甲乙] [|]", 8)
	if len(rows) != 2 {
		t.Fatal("expected both documented observation sequences")
	}
	var first *engine.Report
	for i, path := range paths {
		source, err := ingest.Open(path)
		if err != nil {
			t.Fatal("cannot open observation snapshot", i)
		}
		facts, err := source.Load()
		source.Close()
		if err != nil || facts.Source != "sage" || facts.ID == "" || facts.ID != source.Digest {
			t.Fatal("cannot verify observation snapshot", i)
		}
		report, err := engine.Analyze(facts)
		if err != nil || report.Summary.Rules != "de-observations-v4" || report.Summary.View != "spectator" {
			t.Fatal("unexpected analysis scope", i)
		}
		behaviors, err := engine.DeriveBehaviors(facts)
		if err != nil {
			t.Fatal("cannot derive observed behaviors", i)
		}
		// Both tests use one-based positions independently checked in the source tables.
		if i == 0 {
			first = report
			checkDES05Pair(t, rows[i], facts, report, behaviors, 1251, 1468, [4]int{1623267, 1623311, 1625105, 1625149})
			continue
		}
		if facts.ID == first.Summary.Match {
			t.Fatal("duplicate observation source")
		}
		if _, err := engine.Verify(facts, first); err == nil {
			t.Fatal("accepted report from another source")
		}
		checkDES05Pair(t, rows[i], facts, report, behaviors, 3041, 3268, [4]int{3625660, 3625684, 3628836, 3628860})
		checkDES05Cancel(t, facts, report, behaviors)
	}
}

func checkDES05Pair(t *testing.T, row []string, x *engine.Facts, r *engine.Report, b engine.BehaviorSet, startRow, endRow int, sites [4]int) {
	t.Helper()
	var start, end engine.Event
	for _, e := range x.Events {
		if e.Source != "events" {
			continue
		}
		switch e.Row {
		case startRow:
			start = e
		case endRow:
			end = e
		}
	}
	if start.Tag != "underConstruction" || end.Tag != "constructed" || start.Entity != end.Entity ||
		start.Side != end.Side || start.Side <= 0 || start.At >= end.At {
		t.Fatal("inconsistent construction evidence")
	}
	build := []engine.Ref{{Source: "events", Row: startRow, At: start.At}, {Source: "events", Row: endRow, At: end.At}}
	if !slices.ContainsFunc(b.Actions, func(a engine.Action) bool {
		return a.Kind == "construction" && a.Status == "completed" && a.Side == end.Side && slices.Equal(a.Evidence, build)
	}) {
		t.Fatal("missing construction action")
	}

	index := slices.IndexFunc(r.Candidates, func(c engine.Candidate) bool {
		return c.Kind == "dual_range" && c.Side == end.Side
	})
	if index < 0 {
		t.Fatal("missing dual_range candidate")
	}
	c := r.Candidates[index]
	clip, err := x.Clip(c, 0)
	if err != nil || clip.Match != x.ID || !slices.Contains(c.Entities, end.Entity) || !slices.Contains(c.Evidence, build[1]) {
		t.Fatal("candidate lost its completion evidence")
	}
	n := slices.IndexFunc(x.Frames, func(f engine.Frame) bool { return f.Side == end.Side && f.At == c.Start })
	if n < 1 || n+1 >= len(x.Frames) {
		t.Fatal("missing adjacent observation")
	}
	prev, now, next := x.Frames[n-1], x.Frames[n], x.Frames[n+1]
	left, right := now.Ranges(), next.Ranges()
	if prev.Side != end.Side || next.Side != end.Side || len(prev.Ranges()) != 1 || len(left) != 2 || len(right) != 2 ||
		prev.Window+1 != now.Window || next.Window != now.Window+1 || next.At > c.End {
		t.Fatal("unexpected dual-range observation boundaries")
	}
	var members []string
	for j, site := range left {
		after := right[j]
		if site.Row != sites[j] || after.Row != sites[j+2] || site.ID != after.ID || site.Task != after.Task || *site.Work >= *after.Work {
			t.Fatal("task identity or observed increase changed")
		}
		begin := engine.Ref{Source: "entities", Row: site.Row, At: now.At}
		finish := engine.Ref{Source: "entities", Row: after.Row, At: next.At}
		action := slices.IndexFunc(b.Actions, func(a engine.Action) bool {
			return a.Kind == "production" && a.Side == end.Side && a.Status == "progress_observed" &&
				slices.Contains(a.Evidence, begin) && slices.Contains(a.Evidence, finish)
		})
		if action < 0 || !slices.Contains(c.Evidence, begin) {
			t.Fatal("task reading missing from action or report")
		}
		members = append(members, b.Actions[action].ID)
	}
	if !slices.ContainsFunc(b.Patterns, func(p engine.Pattern) bool {
		return p.Kind == "parallel_progress" && p.Side == end.Side && p.Start <= now.At && p.End >= next.At &&
			slices.Contains(p.ActionIDs, members[0]) && slices.Contains(p.ActionIDs, members[1])
	}) {
		t.Fatal("no common progress pattern for the two production actions")
	}
	got := fmt.Sprint([]int64{int64(len(x.Clock)), start.At, end.At, prev.At, now.At, next.At, now.At - end.At})
	if got != "["+strings.Join(row[1:], " ")+"]" {
		t.Fatal("documented observations differ from the source", got)
	}
}

func checkDES05Cancel(t *testing.T, x *engine.Facts, r *engine.Report, b engine.BehaviorSet) {
	t.Helper()
	i, found := slices.BinarySearch(x.Clock, 1008085)
	if !found || i+1 >= len(x.Clock) || x.Clock[i+1] != 1009086 {
		t.Fatal("expected two adjacent windows around the cancellation")
	}
	want := []engine.Ref{
		{Source: "events", Row: 2604, At: 1008202},
		{Source: "commands", Row: 4198, At: 1009008},
		{Source: "entities", Row: 3187281, At: 1009021},
	}
	blocks, err := engine.BuildBlocks(x, 1000)
	if err != nil || len(blocks) <= 1009 || !slices.Contains(blocks[1008].Events, want[0]) ||
		!slices.Contains(blocks[1009].Events, want[1]) || !slices.Contains(blocks[1009].Transients, want[2]) {
		t.Fatal("lost evidence across the block boundary")
	}
	n := slices.IndexFunc(r.Candidates, func(c engine.Candidate) bool {
		return c.Kind == "cancel_build" && slices.Equal(c.Evidence, want)
	})
	if n < 0 {
		t.Fatal("missing cancellation in the report")
	}
	clip, err := x.Clip(r.Candidates[n], 0)
	if err != nil || len(clip.Frames) != 0 || len(clip.Evidence) != 3 {
		t.Fatal("expected a cancellation strictly between frames")
	}
	start, order, life := clip.Evidence[0].Event, clip.Evidence[1].Event, clip.Evidence[2].Life
	if start == nil || order == nil || life == nil || order.Kind != "cancelbuild" || start.Tag != "underConstruction" ||
		start.Side <= 0 || start.Side != order.Side || order.Side != life.Side || start.Entity != life.ID ||
		!slices.Contains(order.Units, life.ID) || start.At != life.Created || life.Deleted-life.Created != 819 {
		t.Fatal("invalid construction, order or removal binding")
	}
	if !slices.ContainsFunc(b.Patterns, func(p engine.Pattern) bool {
		return p.Kind == "cancel_build" && p.Side == start.Side && len(p.ActionIDs) == 2 && slices.Equal(p.Evidence, want)
	}) {
		t.Fatal("missing cancellation pattern")
	}
}

// A design decision table, never a provider or an R01 result.
func TestDES05ReplayPort(t *testing.T) {
	rows := tableRows(t, read(t, "des-05.md"), "[a-z]+ [|]", 4)
	// A response cannot select its registration or promote its own output.
	allowed := func(registered, claimed, mode string) string {
		if registered != claimed {
			return "拒绝"
		}
		if mode == "production" && registered == "engine" {
			return "送独立复核"
		}
		if mode == "test" && slices.Contains([]string{"fake", "stub", "mock"}, registered) {
			return "仅接口演练"
		}
		return "拒绝"
	}
	expected := map[string]string{"engine": "production", "observation": "production", "commands": "production",
		"fake": "test", "stub": "test", "mock": "test"}
	for _, row := range rows {
		origin, mode, decision := row[0], row[1], row[2]
		if expected[origin] != mode || allowed(origin, origin, mode) != decision {
			t.Fatal("unexpected origin or registration", origin)
		}
		delete(expected, origin)
		if origin != "engine" && (allowed(origin, origin, "production") != "拒绝" ||
			allowed(origin, "engine", "production") != "拒绝" || allowed("engine", origin, "production") != "拒绝") {
			t.Fatal("production accepted another origin as an engine", origin)
		}
	}
	if len(expected) != 0 {
		t.Fatal("missing replay source class")
	}
}

// These are equality and time constraints for the design example. No network,
// cache or permissions service participates in this check.
func TestDES05Return(t *testing.T) {
	type binding struct {
		tenant, principal, object                        string
		match, source, kind, build, rules, view, purpose string
		cutoff, revision, generation, grant, navigation  int
	}
	type response struct {
		binding
		at, known int
	}
	bookmark := binding{
		tenant: "example", principal: "reviewer", object: "site", match: "A", source: "export-A",
		kind: "observation", build: "example", rules: "r1", view: "spectator", purpose: "review",
		cutoff: 920995, revision: 3, generation: 1, grant: 4, navigation: 5,
	}
	original := response{bookmark, 920995, 920995}
	accept := func(current binding, allowed, deleted bool, result response) bool {
		return allowed && !deleted && current == bookmark && result.binding == current &&
			result.at >= 0 && result.at <= result.known && result.known <= current.cutoff
	}
	if !accept(bookmark, true, false, original) || accept(bookmark, false, false, original) || accept(bookmark, true, true, original) {
		t.Fatal("return requires a current grant and a live source")
	}
	for name, mutate := range map[string]func(*response){
		"other tenant":                 func(r *response) { r.tenant = "elsewhere" },
		"other principal":              func(r *response) { r.principal = "other" },
		"same object in another match": func(r *response) { r.match = "B" },
		"other input":                  func(r *response) { r.source = "export-B" },
		"other origin":                 func(r *response) { r.kind = "fake" },
		"unknown build":                func(r *response) { r.build = "" },
		"other rules":                  func(r *response) { r.rules = "r2" },
		"other view":                   func(r *response) { r.view = "player" },
		"new purpose":                  func(r *response) { r.purpose = "practice" },
		"later cutoff":                 func(r *response) { r.cutoff = 930997 },
		"revised input":                func(r *response) { r.revision++ },
		"reused object":                func(r *response) { r.generation++ },
		"grant changed":                func(r *response) { r.grant++ },
		"late response":                func(r *response) { r.navigation-- },
		"not yet delivered":            func(r *response) { r.known++ },
		"unknown delivery":             func(r *response) { r.known = -1 },
	} {
		t.Run(name, func(t *testing.T) {
			changed := original
			mutate(&changed)
			if accept(bookmark, true, false, changed) {
				t.Fatal("accepted mismatched navigation binding")
			}
			if changed.binding != bookmark && accept(changed.binding, true, false, original) {
				t.Fatal("restored a stale response after scope changed")
			}
		})
	}
}
