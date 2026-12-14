package lessons

import (
	"bytes"
	"encoding/json"
	"fmt"
	"reflect"
	"strings"
	"testing"
)

func TestEdition(t *testing.T) {
	if err := validate(edition()); err != nil {
		t.Fatal(err)
	}
	c := Library()
	if len(c.Types) != 19 || len(c.Nodes) < 8 || c.Source != "synthetic" || c.Version == "" {
		t.Fatalf("unexpected edition %s %s: %d types, %d nodes", c.Version, c.Source, len(c.Types), len(c.Nodes))
	}
	covered, gap, levels := map[string]bool{}, map[string]bool{}, map[string]bool{}
	for _, n := range c.Nodes {
		if n.Title == "" || n.Claim == "" || n.Scope == "" || n.Signal == "" || n.Prerequisites == nil || n.Related == nil ||
			!strings.HasPrefix(n.Address, n.TypeID+".") || n.PracticeCount < 2 {
			t.Errorf("incomplete teaching card: %+v", n)
		}
		for _, ex := range []Example{n.Positive, n.Negative} {
			if ex.Observation == "" || ex.Explanation == "" {
				t.Errorf("incomplete example %s", ex.MatchID)
			}
		}
		covered[n.TypeID] = true
		levels[n.Level] = true
	}
	for i := range 8 {
		if !levels[fmt.Sprintf("knowledge.v1.K%d", i)] {
			t.Errorf("missing K%d", i)
		}
	}
	for _, g := range c.Gaps {
		if gap[g.TypeID] || g.Reason == "" {
			t.Errorf("invalid gap: %+v", g)
		}
		gap[g.TypeID] = true
	}
	for i, typ := range c.Types {
		if typ.ID != fmt.Sprintf("P%02d", i+1) || typ.Name == "" || covered[typ.ID] == gap[typ.ID] {
			t.Errorf("invalid type or coverage: %+v", typ)
		}
		delete(covered, typ.ID)
		delete(gap, typ.ID)
	}
	if len(covered)+len(gap) > 0 {
		t.Fatal("unknown type", covered, gap)
	}
}

func TestPublicationRejectsBrokenRelationsAndReusedMatches(t *testing.T) {
	for name, mutate := range map[string]func([]lesson){
		"duplicate node":       func(ls []lesson) { ls[1].node.ID = ls[0].node.ID },
		"missing prerequisite": func(ls []lesson) { ls[1].node.Prerequisites = []string{"missing"} },
		"missing related":      func(ls []lesson) { ls[0].node.Related = []string{"missing"} },
		"duplicate reference":  func(ls []lesson) { ls[0].node.Related = []string{"return-task", "return-task"} },
		"self reference":       func(ls []lesson) { ls[0].node.Related = []string{ls[0].node.ID} },
		"reused example":       func(ls []lesson) { ls[1].drills[0].view.match = ls[0].node.Positive.MatchID },
		"reused holdout":       func(ls []lesson) { ls[1].drills[0].view.match = ls[0].drills[1].view.match },
	} {
		t.Run(name, func(t *testing.T) {
			ls := edition()
			mutate(ls)
			if validate(ls) == nil {
				t.Fatal("invalid edition accepted")
			}
		})
	}
	ls := edition()
	ls[0].node.Prerequisites = []string{"alternate-route"}
	if err := validate(ls); err == nil || !strings.Contains(err.Error(), "order-state -> alternate-route -> return-task -> order-state") {
		t.Fatalf("expected cycle path, got %v", err)
	}
}

func TestPracticeAndFeedback(t *testing.T) {
	c := Library()
	catalogJSON, err := json.Marshal(c)
	if err != nil {
		t.Fatal(err)
	}
	questions := map[string]bool{}
	excluded := []string{"unknown", "unknown"}
	for _, n := range c.Nodes {
		excluded = append(excluded, n.Positive.MatchID, n.Negative.MatchID)
		for range n.PracticeCount {
			q, err := Ask(n.ID, excluded)
			if err != nil {
				t.Fatal(err)
			}
			if q.Source != c.Source || q.NodeID != n.ID || q.Revision != n.Revision || q.Perspective == "" || q.CutoffMS <= 0 ||
				q.Prompt == "" || len(q.Choices) != 3 || questions[q.ID] || !strings.HasPrefix(q.ID, c.Version+"/") {
				t.Fatalf("invalid blind question %+v", q)
			}
			questions[q.ID] = true
			excluded = append(excluded, q.MatchID, q.MatchID)
			blind, err := json.Marshal(q)
			if err != nil {
				t.Fatal(err)
			}
			if bytes.Contains(catalogJSON, []byte(q.MatchID)) || bytes.Contains(catalogJSON, []byte(q.Prompt)) {
				t.Fatalf("exercise %s leaked in catalog", q.MatchID)
			}
			seen := map[string]bool{}
			correct := 0
			for _, choice := range q.Choices {
				if choice.Text == "" || seen[choice.Text] {
					t.Fatalf("bad choice for %s", q.ID)
				}
				seen[choice.Text] = true
				f, err := Grade(q.ID, choice.ID)
				if err != nil || f.QuestionID != q.ID || f.MatchID != q.MatchID || f.NodeID != q.NodeID ||
					f.Explanation == "" || f.Afterward == "" || f.Correct != (f.AnswerID == choice.ID) {
					t.Fatalf("invalid feedback %+v %v", f, err)
				}
				if f.Correct {
					correct++
				}
				for _, private := range []string{"answer_id", "correct", "explanation", "afterward", f.Explanation, f.Afterward} {
					if bytes.Contains(blind, []byte(private)) {
						t.Errorf("%s exposed %q", q.ID, private)
					}
				}
				var mm, ss int64
				if _, err := fmt.Sscanf(f.Afterward, "%d:%d", &mm, &ss); err != nil || ss >= 60 || (mm*60+ss)*1000 <= q.CutoffMS {
					t.Errorf("invalid reveal time %s %s", q.ID, f.Afterward)
				}
			}
			if correct != 1 {
				t.Errorf("%s has %d correct options", q.ID, correct)
			}
		}
		if _, err := Ask(n.ID, excluded); err != ErrExhausted {
			t.Errorf("%s missed exhaustion: %v", n.ID, err)
		}
	}
}

func TestBlindProjectionAndIsolation(t *testing.T) {
	l := edition()[0]
	d := l.drills[0]
	q := d.view.question(l.node)
	d.answer, d.explanation, d.afterward = "C", "changed", "new outcome"
	if !reflect.DeepEqual(q, d.view.question(l.node)) {
		t.Fatal("outcome affected question")
	}
	c := Library()
	c.Types[0].Name = "changed"
	c.Nodes[0].Related[0] = "changed"
	c.Nodes[1].Prerequisites[0] = "changed"
	c.Gaps[0].Reason = "changed"
	next := Library()
	if data, _ := json.Marshal(next); bytes.Contains(data, []byte("changed")) {
		t.Fatal("shared catalog state")
	}
	q.Choices[0].Text = "changed"
	again, err := Ask(q.NodeID, nil)
	if err != nil || !reflect.DeepEqual(again, d.view.question(l.node)) {
		t.Fatal("shared question state")
	}
	if _, err := Ask("missing", nil); err != ErrNode {
		t.Fatal(err)
	}
	for _, id := range []string{"", q.ID + "x", strings.Replace(q.ID, "/r1/", "/r2/", 1)} {
		if f, err := Grade(id, "A"); err != ErrQuestion || f != (Feedback{}) {
			t.Fatalf("invalid question accepted %s", id)
		}
	}
	for _, choice := range []string{"", "a", "D", " A"} {
		if f, err := Grade(q.ID, choice); err != ErrChoice || f != (Feedback{}) {
			t.Fatalf("invalid choice accepted %s", choice)
		}
	}
}
