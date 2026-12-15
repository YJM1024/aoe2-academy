package architecture

import (
	"crypto/sha256"
	"fmt"
	"maps"
	"slices"
	"strings"
	"testing"
)

// Exercise the review rules using symbols. No real decisions are created.
func TestDES06Review(t *testing.T) {
	type binding struct {
		test, candidate, source, rules, view string
		grant                                int
	}
	type receipt struct {
		binding
		owner, reviewer, verdict           string
		executed, ended, expires, reviewed int
		revoked                            bool
	}
	// Use a small real input and its content hash; times and roles are illustrative.
	input := read(t, "../../internal/exchange/testdata/example.ndjson")
	expected := binding{"TestMetricVectors", "candidate-A", fmt.Sprintf("%x", sha256.Sum256([]byte(input))), "r1", "spectator", 2}
	good := receipt{expected, "author", "auditor", "pass", 1, 100, 120, 110, false}
	issue := func(r receipt) string {
		switch {
		case r.test != expected.test || r.executed != 1:
			return "test"
		case r.source != expected.source:
			return "source"
		case r.candidate != expected.candidate || r.rules != expected.rules:
			return "revision"
		case r.view != expected.view || r.revoked || r.grant != expected.grant:
			return "access"
		case r.ended > r.reviewed || r.reviewed >= r.expires:
			return "time"
		case r.owner == "" || r.reviewer == "" || r.reviewer == r.owner:
			return "independence"
		case r.verdict != "pass":
			return "decision"
		}
		return ""
	}
	if got := issue(good); got != "" {
		t.Fatal("control failed", got)
	}
	for _, fault := range []struct {
		name, want string
		mutate     func(*receipt)
	}{
		{"no hit", "test", func(r *receipt) { r.executed = 0 }},
		{"other test", "test", func(r *receipt) { r.test = "TestInventory" }},
		{"same name changed input", "source", func(r *receipt) { r.source = fmt.Sprintf("%x", sha256.Sum256([]byte(input+" "))) }},
		{"old candidate", "revision", func(r *receipt) { r.candidate = "candidate-B" }},
		{"rules conflict", "revision", func(r *receipt) { r.rules = "r2" }},
		{"player view", "access", func(r *receipt) { r.view = "player" }},
		{"revoked", "access", func(r *receipt) { r.revoked = true }},
		{"old grant after renewal", "access", func(r *receipt) { r.grant-- }},
		{"expired at review", "time", func(r *receipt) { r.reviewed = r.expires }},
		{"decision before evidence", "time", func(r *receipt) { r.reviewed = r.ended - 1 }},
		{"self review", "independence", func(r *receipt) { r.reviewer = r.owner }},
		{"unknown verdict", "decision", func(r *receipt) { r.verdict = "unknown" }},
	} {
		t.Run(fault.name, func(t *testing.T) {
			bad := good
			fault.mutate(&bad)
			if got := issue(bad); got != fault.want || issue(good) != "" {
				t.Fatalf("expected %s, got %s", fault.want, got)
			}
		})
	}
}

func TestDES06Impact(t *testing.T) {
	rows := readPlanCSV(t, "assignments.csv")
	if err := loadScope(t).check(rows); err != nil {
		t.Fatal(err)
	}
	consumers := map[string][]string{}
	for _, row := range rows[1:] {
		for _, dep := range strings.Fields(row[4]) {
			consumers[dep] = append(consumers[dep], row[0])
		}
	}
	// Recompute both closures from the assigned graph, including indirect users.
	for source, want := range map[string]string{
		"tech.E2":     "SUP-02 SUP-04 SUP-08 product.F07 product.F08 product.F73 release.R01 release.R02 release.R05 tech.E2 tech.E3 tech.E5",
		"product.F76": "SUP-07 product.F76 release.R04 release.R06",
	} {
		affected := map[string]bool{}
		var mark func(string)
		mark = func(id string) {
			if !affected[id] {
				affected[id] = true
				for _, next := range consumers[id] {
					mark(next)
				}
			}
		}
		mark(source)
		if got := slices.Sorted(maps.Keys(affected)); !slices.Equal(got, strings.Fields(want)) {
			t.Fatalf("review affected scope after %s changes: %v", source, got)
		}
	}
}

func TestDES06Stages(t *testing.T) {
	for _, doc := range []string{"delivery.md", "../imperial-code/ROADMAP.md"} {
		rows := tableRows(t, read(t, doc), "(V[0-9]+[.][0-9]+|正式发行) ", 3)
		var plan []string
		for _, row := range rows {
			plan = append(plan, strings.Fields(row[0])[0])
		}
		if !slices.Equal(plan, stages) {
			t.Fatal("out of order or missing version", doc, plan)
		}
	}
	// Check the front of a hypothetical history. These entries do not
	// authorize starting another version or releasing any of the work.
	type stage struct {
		name, candidate, decisionCandidate, outcome string
	}
	next := func(history []stage, requested string) bool {
		if len(history) >= len(stages) || requested != stages[len(history)] {
			return false
		}
		for i, s := range history {
			if s.name != stages[i] || s.outcome != "independent G5 pass" ||
				s.candidate == "" || s.candidate != s.decisionCandidate {
				return false
			}
		}
		return true
	}
	var previous []stage
	for _, version := range stages {
		if !next(previous, version) {
			t.Fatal("unexpected predecessor", version)
		}
		previous = append(previous, stage{version, "example-" + version, "example-" + version, "independent G5 pass"})
	}
	for name, alter := range map[string]func([]stage){
		"wrong order":  func(h []stage) { h[0], h[1] = h[1], h[0] },
		"old decision": func(h []stage) { h[0].candidate = "different" },
		"plan only":    func(h []stage) { h[0].outcome = "planned" },
		"unreviewed":   func(h []stage) { h[1].outcome = "" },
		"blocked":      func(h []stage) { h[1].outcome = "unknown" },
	} {
		t.Run(name, func(t *testing.T) {
			h := slices.Clone(previous[:2])
			alter(h)
			if next(h, "V0.3") {
				t.Fatal("accepted invalid predecessor")
			}
		})
	}
	if next(previous[:5], "V2.2") || next(nil, "V0.2") || next(previous, "正式发行") {
		t.Fatal("accepted a skipped or duplicate stage")
	}
}
