package prep

import (
	"encoding/json"
	"reflect"
	"slices"
	"strings"
	"testing"
)

func evaluate(t *testing.T, p Plan) Result {
	t.Helper()
	r, err := Evaluate(p)
	if err != nil {
		t.Fatal(err)
	}
	return r
}

func TestRulesRejectConflicts(t *testing.T) {
	for name, edit := range map[string]func(*Plan){
		"zero":          func(p *Plan) { *p = Default(0) },
		"five":          func(p *Plan) { *p = Default(5) },
		"bad BO":        func(p *Plan) { p.BestOf = 2 },
		"empty":         func(p *Plan) { p.Games = nil },
		"no map":        func(p *Plan) { p.Maps = nil },
		"repeat civ":    func(p *Plan) { p.Civs[7] = p.Civs[6] },
		"empty entry":   func(p *Plan) { p.Maps[1] = " " },
		"unknown ban":   func(p *Plan) { p.BannedMaps = []string{"unknown"} },
		"repeated ban":  func(p *Plan) { p.BannedCivs = []string{p.Civs[8], p.Civs[8]} },
		"banned map":    func(p *Plan) { p.BannedMaps = p.Maps[:1] },
		"banned our":    func(p *Plan) { p.BannedCivs = p.Civs[:1] },
		"banned their":  func(p *Plan) { p.BannedCivs = p.Civs[2:3] },
		"wrong roster":  func(p *Plan) { p.Games[0].Them = nil },
		"hidden name":   func(p *Plan) { p.Games[0].Us[0].Name = "\na" },
		"two seats":     func(p *Plan) { p.Games[0].Us[0].Name = p.Games[0].Them[1].Name },
		"no lead":       func(p *Plan) { p.Games[0].Us[0].Role = "scout" },
		"two leads":     func(p *Plan) { p.Games[0].Them[1].Role = "lead" },
		"no duty":       func(p *Plan) { p.Games[0].Them[0].Role = "" },
		"unknown civ":   func(p *Plan) { p.Games[0].Us[1].Civ = "unlisted" },
		"same civ":      func(p *Plan) { p.Games[0].Us[1].Civ = p.Games[0].Us[0].Civ },
		"mirror":        func(p *Plan) { p.AllowMirror = false; p.Games[0].Us[0].Civ = p.Games[0].Them[0].Civ },
		"zero spend":    func(p *Plan) { p.Games[0].Us[0].Spend = 0 },
		"negative":      func(p *Plan) { p.Games[0].Us[1].Spend = -1 },
		"negative cap":  func(p *Plan) { p.Games[0].Them[1].Budget = -1 },
		"overspend":     func(p *Plan) { p.Games[0].Us[0].Spend = 101 },
		"their deficit": func(p *Plan) { p.Games[0].Them[1].Spend = 101 },
		"bad strategy":  func(p *Plan) { p.Games[0].Strategy = "other" },
		"bad signal":    func(p *Plan) { p.Games[0].Observation = "" },
		"winner":        func(p *Plan) { p.Games[0].Winner = "draw" },
		"two drafts":    func(p *Plan) { p.Games = append(p.Games, p.Games[0]) },
	} {
		t.Run(name, func(t *testing.T) {
			p := Default(2)
			edit(&p)
			if _, err := Evaluate(p); err == nil {
				t.Fatal("accepted conflicting plan")
			}
		})
	}
}

func TestRehearsalSignalsAndBudget(t *testing.T) {
	for _, strategy := range []string{"control", "pressure", "economy"} {
		p := Default(4)
		g := &p.Games[0]
		g.Strategy = strategy
		g.Us[2].Spend = g.Us[2].Budget
		seen := map[string]bool{}
		for _, signal := range []string{"unknown", "pressure", "closed", "expansion"} {
			g.Observation = signal
			r := evaluate(t, p)
			if r.Goal == "" || r.Stop == "" || r.Branch == "" || len(r.Warnings) < 2 || seen[r.Branch] {
				t.Fatalf("missing or repeated branch for %s/%s: %+v", strategy, signal, r)
			}
			seen[r.Branch] = true
			if len(r.Cards) != 4 || !slices.Equal(r.AvailableUs, p.Civs) || !slices.Equal(r.AvailableMaps, p.Maps) {
				t.Fatal("draft consumed choices or omitted a card")
			}
			for i, card := range r.Cards {
				s := g.Us[i]
				if card.Name != s.Name || card.Role != s.Role || card.Remaining+s.Spend != s.Budget || seen[card.Role+card.Action] {
					t.Fatalf("incorrect role or budget %+v", card)
				}
				seen[card.Role+card.Action] = true
			}
		}
	}
}

func TestAssumedOpponentDoesNotRevealSignals(t *testing.T) {
	p := Default(2)
	first := evaluate(t, p)
	p.Games[0].Them[1] = Seat{"替补", p.Civs[8], "eco", 200, 50}
	second := evaluate(t, p)
	first.Next, second.Next = nil, nil // Input itself includes the editable opponent.
	if !reflect.DeepEqual(first, second) {
		t.Fatal("opponent assumptions leaked into an unknown-signal plan")
	}
}

func TestIsolationAndJSON(t *testing.T) {
	p := Default(2)
	p.BannedMaps = []string{p.Maps[7]}
	p.BannedCivs = []string{p.Civs[8]}
	p.Games[0].Winner = "us"
	before, _ := json.Marshal(p)
	r := evaluate(t, p)
	encoded, err := json.Marshal(r)
	if err != nil || strings.Contains(string(encoded), "null") || !strings.Contains(string(encoded), `"usWins":1`) {
		t.Fatalf("unexpected result %s, %v", encoded, err)
	}
	r.Next.Us[0].Name = "edited"
	r.Next.Them[0].Civ = "edited"
	r.AvailableMaps[0], r.AvailableUs[0], r.AvailableThem[0] = "edited", "edited", "edited"
	undo, err := Undo(p)
	if err != nil {
		t.Fatal(err)
	}
	undo.Maps[0], undo.Civs[0], undo.BannedMaps[0], undo.BannedCivs[0] = "", "", "", ""
	undo.Games[0].Us[0].Budget = 0
	after, _ := json.Marshal(p)
	if string(before) != string(after) {
		t.Fatal("evaluation or caller edits mutated input")
	}
}

func TestAllFormats(t *testing.T) {
	for size := 1; size <= 4; size++ {
		for _, bestOf := range []int{1, 3, 5, 7} {
			for _, mirror := range []bool{false, true} {
				p := Default(size)
				p.BestOf, p.AllowMirror = bestOf, mirror
				for i := range bestOf {
					r := evaluate(t, p)
					if r.Finished || r.Next == nil || r.UsWins != (i+1)/2 || r.ThemWins != i/2 || len(r.Cards) != size {
						t.Fatalf("bad state after %d games: %+v", i, r)
					}
					if len(r.AvailableUs) != len(p.Civs)-size*i || len(r.AvailableThem) != len(p.Civs)-size*i || len(r.AvailableMaps) != len(p.Maps)-i {
						t.Fatal("incorrect pool consumption")
					}
					r.Next.Winner = []string{"us", "them"}[i%2]
					q, err := Revise(p, *r.Next)
					if err != nil {
						t.Fatal(err)
					}
					p = q
				}
				r := evaluate(t, p)
				if !r.Finished || r.Next != nil || r.Winner != "us" || len(r.Cards) != 0 || r.UsWins != bestOf/2+1 {
					t.Fatalf("bad series end: %+v", r)
				}
			}
		}
	}
}

func TestRevisionAndRollback(t *testing.T) {
	p := Default(3)
	if _, err := Undo(p); err == nil {
		t.Fatal("cannot undo empty score")
	}
	p.Games[0].Winner, p.Games[0].Observation = "them", "pressure"
	first := evaluate(t, p)
	if first.Next.Observation != "unknown" || first.ThemWins != 1 || slices.Contains(first.AvailableUs, p.Civs[0]) || !slices.Contains(first.AvailableThem, p.Civs[0]) {
		t.Fatal("wrong pool scope or stale observation")
	}
	g := first.Next
	g.Us[1].Name, g.Us[1].Spend, g.Strategy = "替补", 55, "economy"
	q, err := Revise(p, *g)
	if err != nil || len(evaluate(t, q).Changes) < 4 {
		t.Fatalf("missing revision: %v", err)
	}
	g.Us[1].Name = "another"
	if q.Games[1].Us[1].Name != "替补" || !reflect.DeepEqual(p.Games[0], q.Games[0]) {
		t.Fatal("shared a revised roster or edited a settled game")
	}
	undo, err := Undo(q)
	if err != nil || len(undo.Games) != 1 || undo.Games[0].Winner != "" || len(evaluate(t, undo).AvailableMaps) != len(p.Maps) {
		t.Fatalf("rollback failed: %v", err)
	}
	q.Games[1].Winner = "them"
	end := evaluate(t, q)
	if !end.Finished || end.Next != nil || end.Winner != "them" || end.ThemWins != 2 || end.UsWins != 0 {
		t.Fatal("did not stop at 0–2")
	}
	if _, err := Revise(q, *g); err == nil {
		t.Fatal("revised a finished series")
	}
	reopened, err := Undo(q)
	if err != nil || !reflect.DeepEqual(evaluate(t, reopened).Next, &reopened.Games[1]) || evaluate(t, reopened).ThemWins != 1 {
		t.Fatal("failed to undo final result")
	}
	q.Games = append(q.Games, *g)
	if _, err := Evaluate(q); err == nil {
		t.Fatal("allowed a third game after a sweep")
	}
}

func TestBansAndReuse(t *testing.T) {
	p := Default(2)
	p.BannedCivs, p.BannedMaps = p.Civs[4:5], p.Maps[1:2]
	p.Games[0].Winner = "us"
	r := evaluate(t, p)
	if slices.Contains(r.AvailableMaps, p.Maps[1]) || slices.Contains(r.AvailableUs, p.Civs[4]) || slices.Contains(r.AvailableThem, p.Civs[4]) {
		t.Fatal("ban ignored")
	}
	g := *r.Next
	g.Map = p.Games[0].Map
	if _, err := Revise(p, g); err == nil {
		t.Fatal("reused map")
	}
	p.NoRepeatMaps = false
	g.Us[0].Civ = p.Civs[0]
	if _, err := Revise(p, g); err == nil {
		t.Fatal("reused civ")
	}
	p.NoRepeatCivs = false
	if _, err := Revise(p, g); err != nil {
		t.Fatal(err)
	}
}

func TestExhaustion(t *testing.T) {
	p := Default(2)
	p.Civs, p.Maps = p.Civs[:4], p.Maps[:1]
	if len(evaluate(t, p).Warnings) != 3 {
		t.Fatal("missing pool warnings")
	}
	p.Games[0].Winner = "them"
	if _, err := Evaluate(p); err == nil {
		t.Fatal("allocated nonexistent map")
	}
	p.NoRepeatMaps = false
	g := evaluate(t, p).Next
	g.Winner = "us"
	p.Games = append(p.Games, *g)
	if _, err := Evaluate(p); err == nil {
		t.Fatal("allocated nonexistent civilizations")
	}
	p.BestOf, p.Games = 1, p.Games[:1]
	if !evaluate(t, p).Finished {
		t.Fatal("required extra maps for finished series")
	}
}
