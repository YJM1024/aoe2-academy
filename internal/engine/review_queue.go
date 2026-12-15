package engine

import (
	"cmp"
	"errors"
	"fmt"
	"reflect"
	"slices"
)

const ReviewQueueVersion = "review-queue/1"

// ReviewCounts counts distinct actions and patterns, never their membership
// edges. UnknownCommands is a subset of UnlinkedActions under study/1.
type ReviewCounts struct {
	Actions, LinkedActions, UnlinkedActions     int
	Patterns, UnresolvedPatterns                int
	Commands, UnknownCommands                   int
	RawUnknownCommands, UnmappedCommands, Items int
}

type ReviewQueue struct {
	Match, Version, View, Provider string
	Mock                           bool
	Counts                         ReviewCounts
	Items                          []ReviewItem
	Limits                         []string
}

// Start and End are inclusive game milliseconds, even for a single row.
// ActionIDs retain all members of a pattern, including shared ones.
type ReviewItem struct {
	ID, Reason, Kind, Status string
	Side                     int
	Start, End               int64
	ActionIDs                []string
	PatternID                string `json:",omitempty"`
	FindingID                string `json:",omitempty"`
	CommandKind              string `json:",omitempty"`
	Evidence                 []Ref
	binding                  [32]byte // local integrity check, not part of the wire representation
}

func (q ReviewQueue) Find(id string) (ReviewItem, error) {
	var result ReviewItem
	for i := range q.Items {
		if q.Items[i].ID != id {
			continue
		}
		if result.ID != "" {
			return ReviewItem{}, fmt.Errorf("duplicate review item %q", id)
		}
		result = q.Items[i]
	}
	if result.ID == "" {
		return ReviewItem{}, fmt.Errorf("unknown review item %q", id)
	}
	result.ActionIDs = slices.Clone(result.ActionIDs)
	result.Evidence = slices.Clone(result.Evidence)
	return result, nil
}

// BuildReviewQueue accounts for gaps in this particular offline first pass.
// The report's residual command buckets serve retrieval only. Counting them
// as unresolved patterns would duplicate individual orders and named runs.
func BuildReviewQueue(x *Facts, r *Report, b BehaviorSet, h Hierarchy) (ReviewQueue, error) {
	x, err := x.Ordered()
	if err != nil {
		return ReviewQueue{}, err
	}
	if _, err := Verify(x, r); err != nil {
		return ReviewQueue{}, err
	}
	if err := VerifyHierarchy(r, b, h); err != nil {
		return ReviewQueue{}, err
	}
	if h.Counts["L0"] != len(x.Events) {
		return ReviewQueue{}, errors.New("event count disagrees with facts")
	}
	commands, err := reviewSources(x, b)
	if err != nil {
		return ReviewQueue{}, err
	}
	q := ReviewQueue{Match: x.ID, Version: ReviewQueueVersion, View: h.View, Provider: h.Provider, Mock: h.Mock,
		Counts: ReviewCounts{Commands: len(commands), Actions: len(b.Actions), Patterns: len(b.Patterns)},
		Items:  []ReviewItem{}, Limits: slices.Clone(h.Limits)}
	q.Limits = append(q.Limits, "只核对已提取的行为、模式和离线模拟初筛。缺口数量不能换算为战术召回率，指令不能证明执行或意图。")
	firstPass := make(map[string]Finding, len(b.Patterns))
	for _, n := range h.Findings {
		if n.Layer == "L3" {
			firstPass[n.Inputs[0]] = n
		}
	}
	linked := make(map[string]bool)
	for _, p := range b.Patterns {
		key := "pattern/" + p.ID
		n := firstPass[key]
		status, _, _ := reviewPattern(p)
		if n.Status != status || n.ID != findingID(x.ID, n) {
			return ReviewQueue{}, fmt.Errorf("inconsistent first pass for %s", key)
		}
		for _, id := range p.ActionIDs {
			linked[id] = true
		}
		if status == "unresolved" {
			q.Counts.UnresolvedPatterns++
			q.Items = append(q.Items, ReviewItem{ID: key, Reason: "unresolved_pattern", Kind: p.Kind, Status: status,
				Side: p.Side, Start: p.Start, End: p.End, PatternID: p.ID, FindingID: n.ID,
				ActionIDs: slices.Clone(p.ActionIDs), Evidence: slices.Clone(p.Evidence)})
		}
	}
	q.Counts.LinkedActions = len(linked)
	for _, a := range b.Actions {
		if linked[a.ID] {
			continue
		}
		q.Counts.UnlinkedActions++
		item := ReviewItem{ID: "action/" + a.ID, Reason: "unlinked_action", Kind: a.Kind, Status: a.Status,
			Side: a.Side, Start: a.Start, End: a.End, ActionIDs: []string{a.ID}, Evidence: slices.Clone(a.Evidence)}
		if a.Status == "ordered" {
			item.CommandKind = commands[a.Evidence[0].Row]
			if a.Kind == "unclassified" {
				item.Reason = "unknown_command"
				q.Counts.UnknownCommands++
				if item.CommandKind == "unknown" {
					q.Counts.RawUnknownCommands++
				} else {
					q.Counts.UnmappedCommands++
				}
			}
		}
		q.Items = append(q.Items, item)
	}
	q.Counts.Items = len(q.Items)
	if err := q.bindRows(x); err != nil {
		return ReviewQueue{}, err
	}
	slices.SortFunc(q.Items, func(a, b ReviewItem) int {
		return cmp.Or(cmp.Compare(a.Start, b.Start), cmp.Compare(a.Side, b.Side), cmp.Compare(a.ID, b.ID))
	})
	return q, nil
}

// Row numbers are one-based within a track. Sites and short-lived buildings
// share the entities track, even when they occur at different times.
func reviewSources(x *Facts, b BehaviorSet) (map[int]string, error) {
	if x.ID == "" {
		return nil, errors.New("missing review match")
	}
	commands := map[int]string{}
	rows := map[string]map[int]bool{"commands": {}, "events": {}, "entities": {}}
	check := func(r Ref) error {
		seen := rows[r.Source]
		n, declared := x.Tracks[r.Source]
		if seen == nil || r.At < 0 || r.Row <= 0 || seen[r.Row] || declared && int64(r.Row) > n {
			return fmt.Errorf("invalid or ambiguous review source %v", r)
		}
		seen[r.Row] = true
		return nil
	}
	for _, e := range x.Events {
		if e.Source != "events" && e.Source != "commands" {
			return nil, fmt.Errorf("invalid review event track %q", e.Source)
		}
		if err := check(row(e)); err != nil {
			return nil, err
		}
		if e.Source == "commands" {
			commands[e.Row] = e.Kind
		}
	}
	if n, ok := x.Tracks["events"]; ok && n != int64(len(rows["events"])) {
		return nil, errors.New("event track length mismatch")
	}
	for _, f := range x.Frames {
		for _, s := range f.Sites {
			if err := check(Ref{"entities", s.Row, f.At}); err != nil {
				return nil, err
			}
		}
	}
	for _, l := range x.Transients {
		if l.Created < 0 || l.Deleted < l.Created {
			return nil, fmt.Errorf("invalid lifetime at row %d", l.Row)
		}
		if err := check(Ref{"entities", l.Row, l.Deleted}); err != nil {
			return nil, err
		}
	}
	return commands, verifyReviewBehaviors(x, b)
}

// An ID alone cannot attest to every reference. For example, an action ID
// only commits to its first observation. Replay the projection to catch lost
// rows, valid rows borrowed from another action, and omissions in both b and h.
func verifyReviewBehaviors(x *Facts, b BehaviorSet) error {
	want, err := DeriveBehaviors(x)
	if err != nil {
		return err
	}
	if len(want.Actions) != len(b.Actions) || len(want.Patterns) != len(b.Patterns) {
		return errors.New("incomplete review inputs")
	}
	actions := make(map[string]*Action, len(want.Actions))
	for i := range want.Actions {
		actions[want.Actions[i].ID] = &want.Actions[i]
	}
	for _, a := range b.Actions {
		w := actions[a.ID]
		if w == nil || w.Kind != a.Kind || w.Status != a.Status || w.Side != a.Side || w.Start != a.Start || w.End != a.End ||
			!slices.Equal(w.Entities, a.Entities) || !slices.Equal(w.Evidence, a.Evidence) || !reflect.DeepEqual(w.Task, a.Task) {
			return fmt.Errorf("action %q disagrees with facts", a.ID)
		}
	}
	patterns := make(map[string]*Pattern, len(want.Patterns))
	for i := range want.Patterns {
		patterns[want.Patterns[i].ID] = &want.Patterns[i]
	}
	for _, p := range b.Patterns {
		if !reflect.DeepEqual(patterns[p.ID], &p) {
			return fmt.Errorf("pattern %q disagrees with facts", p.ID)
		}
	}
	return nil
}
