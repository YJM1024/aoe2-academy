// Package lessons serves a versioned set of synthetic, local teaching cases.
// No learner, replay, session or answer history is stored here.
package lessons

import (
	"errors"
	"fmt"
	"slices"
	"strings"
)

var (
	ErrNode      = errors.New("未找到知识条目")
	ErrExhausted = errors.New("该条目已无其他对局可练习")
	ErrQuestion  = errors.New("题目不存在或版本已变更")
	ErrChoice    = errors.New("选项不属于该题")
)

const version = "lessons/1"
const source = "synthetic"

type Catalog struct {
	Version string `json:"version"`
	Source  string `json:"source"`
	Types   []Type `json:"types"`
	Nodes   []Node `json:"nodes"`
	Gaps    []Gap  `json:"gaps"`
}

type Type struct {
	ID   string `json:"id"`
	Name string `json:"name"`
}

type Gap struct {
	TypeID string `json:"type_id"`
	Reason string `json:"reason"`
}

type Node struct {
	ID            string   `json:"id"`
	Revision      int      `json:"revision"`
	Title         string   `json:"title"`
	Level         string   `json:"level"`
	TypeID        string   `json:"type_id"`
	Address       string   `json:"address"`
	Claim         string   `json:"claim"`
	Scope         string   `json:"scope"`
	Signal        string   `json:"signal"`
	Prerequisites []string `json:"prerequisites"`
	Related       []string `json:"related"`
	Positive      Example  `json:"positive"`
	Negative      Example  `json:"negative"`
	PracticeCount int      `json:"practice_count"`
}

type Example struct {
	MatchID     string `json:"match_id"`
	Observation string `json:"observation"`
	Explanation string `json:"explanation"`
}

type Question struct {
	ID          string   `json:"id"`
	NodeID      string   `json:"node_id"`
	Revision    int      `json:"revision"`
	MatchID     string   `json:"match_id"`
	Source      string   `json:"source"`
	Perspective string   `json:"perspective"`
	CutoffMS    int64    `json:"cutoff_ms"`
	Prompt      string   `json:"prompt"`
	Choices     []Choice `json:"choices"`
}

type Choice struct {
	ID   string `json:"id"`
	Text string `json:"text"`
}

type Feedback struct {
	QuestionID  string `json:"question_id"`
	NodeID      string `json:"node_id"`
	MatchID     string `json:"match_id"`
	Correct     bool   `json:"correct"`
	AnswerID    string `json:"answer_id"`
	Explanation string `json:"explanation"`
	Afterward   string `json:"afterward"`
}

type lesson struct {
	node   Node
	drills []drill
}

// The author freezes a single perspective at the cutoff. No later observation
// or solution participates in building the question, its ID or choice order.
type snapshot struct {
	match, perspective string
	cutoffMS           int64
	prompt             string
	options            [3]string
}

type drill struct {
	view                           snapshot
	answer, explanation, afterward string
}

func (v snapshot) question(n Node) Question {
	q := Question{
		ID:     fmt.Sprintf("%s/%s/r%d/%s", version, n.ID, n.Revision, v.match),
		NodeID: n.ID, Revision: n.Revision, MatchID: v.match, Source: source,
		Perspective: v.perspective, CutoffMS: v.cutoffMS, Prompt: v.prompt,
	}
	for i, text := range v.options {
		q.Choices = append(q.Choices, Choice{string("ABC"[i]), text})
	}
	return q
}

// Library returns an independent copy. All relations target this edition.
func Library() Catalog {
	c := Catalog{Version: version, Source: source, Types: dictionary(), Gaps: []Gap{}}
	covered := map[string]bool{}
	for _, l := range edition() {
		n := l.node
		n.PracticeCount = len(l.drills)
		covered[n.TypeID] = true
		c.Nodes = append(c.Nodes, n)
	}
	for _, typ := range c.Types {
		if !covered[typ.ID] {
			c.Gaps = append(c.Gaps, Gap{typ.ID, "尚无“" + typ.Name + "”的独立词条、正反例与异局练习。"})
		}
	}
	return c
}

// Ask selects the first unseen match. An empty history always restarts the
// same edition. The caller owns any exclusions and can discard them at will.
func Ask(nodeID string, excludedMatches []string) (Question, error) {
	for _, l := range edition() {
		if l.node.ID != nodeID {
			continue
		}
		for _, d := range l.drills {
			if !slices.Contains(excludedMatches, d.view.match) {
				return d.view.question(l.node), nil
			}
		}
		return Question{}, ErrExhausted
	}
	return Question{}, ErrNode
}

// Grade accepts only an exact question revision and one of its options.
func Grade(questionID, choiceID string) (Feedback, error) {
	for _, l := range edition() {
		for _, d := range l.drills {
			q := d.view.question(l.node)
			if q.ID != questionID {
				continue
			}
			if !slices.ContainsFunc(q.Choices, func(c Choice) bool { return c.ID == choiceID }) {
				return Feedback{}, ErrChoice
			}
			return Feedback{QuestionID: q.ID, NodeID: q.NodeID, MatchID: q.MatchID,
				Correct: choiceID == d.answer, AnswerID: d.answer,
				Explanation: d.explanation, Afterward: d.afterward}, nil
		}
	}
	return Feedback{}, ErrQuestion
}

// validate is the publication check for the static edition. A match is a
// source group, so even two different prompts cannot reuse it as a holdout.
func validate(ls []lesson) error {
	byID := map[string]Node{}
	seenMatches := map[string]bool{}
	for _, l := range ls {
		n := l.node
		if _, exists := byID[n.ID]; n.ID == "" || exists || n.Revision < 1 {
			return fmt.Errorf("invalid or duplicate node %q", n.ID)
		}
		byID[n.ID] = n
		matches := []string{n.Positive.MatchID, n.Negative.MatchID}
		for _, d := range l.drills {
			matches = append(matches, d.view.match)
		}
		for _, match := range matches {
			if match == "" || seenMatches[match] {
				return fmt.Errorf("%s: invalid or reused match %q", n.ID, match)
			}
			seenMatches[match] = true
		}
	}
	for _, l := range ls {
		n := l.node
		seen := map[string]bool{n.ID: true}
		for _, refs := range [][]string{n.Prerequisites, n.Related} {
			for _, ref := range refs {
				if _, ok := byID[ref]; !ok || seen[ref] {
					return fmt.Errorf("%s: invalid reference %q", n.ID, ref)
				}
				seen[ref] = true
			}
		}
	}
	// Related reading may point back. Only prerequisites impose an order.
	done := map[string]bool{}
	var visit func(string, []string) error
	visit = func(id string, path []string) error {
		if done[id] {
			return nil
		}
		if i := slices.Index(path, id); i >= 0 {
			return fmt.Errorf("prerequisite cycle: %s", strings.Join(append(path[i:], id), " -> "))
		}
		for _, id2 := range byID[id].Prerequisites {
			if err := visit(id2, append(path, id)); err != nil {
				return err
			}
		}
		done[id] = true
		return nil
	}
	for _, l := range ls {
		if err := visit(l.node.ID, nil); err != nil {
			return err
		}
	}
	return nil
}
