package engine

import (
	"cmp"
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"slices"
	"sort"
)

// BehaviorSet is derived from the full ordered tracks, before display sampling.
// Times bound observed evidence. They do not imply continuous execution.
type BehaviorSet struct {
	Actions  []Action
	Patterns []Pattern
	Limits   []string
}

type Action struct {
	ID, Kind, Status string
	Side             int
	Start, End       int64
	Entities         []int `json:",omitempty"`
	Evidence         []Ref
	Task             *int `json:",omitempty"` // production task or research technology
}

type Pattern struct {
	ID, Kind   string
	Side       int
	Start, End int64
	ActionIDs  []string
	Evidence   []Ref
}

type behaviorBuilder struct {
	BehaviorSet
	match string
	// All known generation boundaries, including ownership changes.
	bounds map[int][]int64
}

func behaviorID(match, layer string, v any) string {
	b, _ := json.Marshal([]any{match, layer, v})
	sum := sha256.Sum256(b)
	return fmt.Sprintf("%x", sum[:12])
}

func (b *behaviorBuilder) action(a Action) int {
	a.Start, a.End = a.Evidence[0].At, a.Evidence[len(a.Evidence)-1].At
	// Anchor an instance to its first observation even if later evidence arrives.
	a.ID = behaviorID(b.match, "M4", []any{a.Kind, a.Side, a.Entities, a.Task, a.Evidence[0]})
	b.Actions = append(b.Actions, a)
	return len(b.Actions) - 1
}

func (b *behaviorBuilder) pattern(kind string, indexes []int, refs []Ref) int {
	p := Pattern{Kind: kind, Side: b.Actions[indexes[0]].Side, Start: refs[0].At, End: refs[len(refs)-1].At, Evidence: refs}
	for _, i := range indexes {
		p.ActionIDs = append(p.ActionIDs, b.Actions[i].ID)
	}
	p.ID = behaviorID(b.match, "M5", []any{kind, p.ActionIDs, p.Start})
	b.Patterns = append(b.Patterns, p)
	return len(b.Patterns) - 1
}

func commandBehavior(kind string) string {
	switch kind {
	case "build", "buildwall", "cancelbuild", "research", "queue", "multiqueue", "move", "stop", "order",
		"unitorder", "follow", "attackmove", "attackground", "patrol", "interact", "unload", "repair",
		"resign", "delete", "gather_point", "setgatherpoint", "back_to_work", "gobacktowork",
		"stance", "formation", "formformation", "buy", "sell", "sellcommodity", "buycommodity",
		"autoscout", "townbell", "droprelic", "unitaistate", "transformobject":
		return kind + "_order"
	}
	return "unclassified"
}

// DeriveBehaviors expects the validated view returned by Facts.Ordered.
// World events are kept independent of command order, including tied clocks.
func DeriveBehaviors(x *Facts) (BehaviorSet, error) {
	if x == nil {
		return BehaviorSet{}, fmt.Errorf("missing facts")
	}
	b := behaviorBuilder{match: x.ID, bounds: map[int][]int64{}}
	b.Limits = append(slices.Clone(x.Gaps), "指令只证明下令。未闭合行为保留最后证据，任务读数不能确认产出、连续工时或意图。")
	if len(x.Frames) == 0 {
		b.Limits = append(b.Limits, "无状态观测，不能核对生产并行或进度。")
	}
	life := map[int][]*Event{}
	tech := map[[2]int][]*Event{}
	garrison := map[int][]*Event{}
	type birth struct {
		id int
		at int64
	}
	transients := map[birth][]Life{}
	cancels := map[int][]int{}
	for _, l := range x.Transients {
		k := birth{l.ID, l.Created}
		transients[k] = append(transients[k], l)
	}
	for i := range x.Events {
		e := &x.Events[i]
		if e.Source == "commands" {
			a := Action{Kind: commandBehavior(e.Kind), Side: e.Side, Status: "ordered", Entities: slices.Clone(e.Units), Evidence: []Ref{row(*e)}}
			n := b.action(a)
			if e.Kind == "cancelbuild" && e.Side > 0 {
				for _, id := range e.Units {
					cancels[id] = append(cancels[id], n)
				}
			}
			continue
		}
		if e.Source != "events" {
			continue
		}
		switch e.Kind {
		case "lifeCycle", "monkConversion", "ownerChanged":
			id := e.Entity
			if e.Kind == "monkConversion" {
				id = e.Object
			}
			if id < 0 {
				continue
			}
			b.bounds[id] = append(b.bounds[id], e.At)
			// Avoid keeping full event groups for entities without construction.
			if e.Tag == "underConstruction" || e.Tag == "constructed" || len(life[id]) > 0 {
				life[id] = append(life[id], e)
			}
		case "techStatus":
			if e.Entity >= 0 && e.Tech >= 0 {
				k := [2]int{e.Entity, e.Tech}
				tech[k] = append(tech[k], e)
			}
		case "garrison":
			if e.Entity >= 0 {
				garrison[e.Entity] = append(garrison[e.Entity], e)
			}
		}
	}
	for id, group := range life {
		for i, e := range group {
			if e.Tag == "constructed" {
				if i > 0 && canFinishConstruction(group, i-1) && len(transients[birth{id, group[i-1].At}]) == 0 {
					continue
				}
				b.action(Action{Kind: "construction", Side: e.Side, Status: "completion_observed", Entities: []int{id}, Evidence: []Ref{row(*e)}})
				continue
			}
			if e.Tag != "underConstruction" {
				continue
			}
			key := birth{id, e.At}
			b.construction(group, i, transients[key], cancels[id])
		}
	}
	for _, group := range tech {
		b.pair(group, false)
	}
	for _, group := range garrison {
		b.pair(group, true)
	}
	b.production(x)
	b.orderRuns()
	slices.SortFunc(b.Actions, func(a, c Action) int {
		return cmp.Or(cmp.Compare(a.Start, c.Start), cmp.Compare(a.Side, c.Side), cmp.Compare(a.ID, c.ID))
	})
	b.synchronizedEntries()
	slices.SortFunc(b.Patterns, func(a, c Pattern) int {
		return cmp.Or(cmp.Compare(a.Start, c.Start), cmp.Compare(a.Side, c.Side), cmp.Compare(a.ID, c.ID))
	})
	return b.BehaviorSet, nil
}

func isolatedEvent(group []*Event, i int) bool {
	return (i == 0 || group[i-1].At != group[i].At) && (i+1 == len(group) || group[i+1].At != group[i].At)
}

func canFinishConstruction(group []*Event, i int) bool {
	return i+1 < len(group) && group[i].Tag == "underConstruction" && group[i+1].Tag == "constructed" &&
		group[i].Side > 0 && group[i].Side == group[i+1].Side && isolatedEvent(group, i) && isolatedEvent(group, i+1)
}

func (b *behaviorBuilder) construction(group []*Event, i int, lives []Life, orders []int) {
	e := group[i]
	a := Action{Kind: "construction", Status: "unresolved", Side: e.Side, Entities: []int{e.Entity}, Evidence: []Ref{row(*e)}}
	if !isolatedEvent(group, i) || len(lives) > 1 || len(lives) == 1 && (e.Side <= 0 || e.Side != lives[0].Side) {
		a.Status = "ambiguous"
		b.action(a)
		return
	}
	var next *Event
	if i+1 < len(group) {
		next = group[i+1]
	}
	// A transient's deletion is an independent end observation. A death event
	// can precede it on the same object, even at the command timestamp.
	if len(lives) == 1 {
		l := lives[0]
		if next == nil || next.At > l.Deleted || (next.Tag == "died" && next.Side == e.Side && (i+2 == len(group) || group[i+2].At > l.Deleted)) {
			end := Ref{"entities", l.Row, l.Deleted}
			a.Status = "removed"
			a.Evidence = append(a.Evidence, end)
			n := b.action(a)
			first := sort.Search(len(orders), func(i int) bool { return b.Actions[orders[i]].Start > e.At })
			match := -1
			for _, idx := range orders[first:] {
				order := b.Actions[idx]
				if order.Start >= l.Deleted || next != nil && order.Start > next.At {
					break
				}
				if order.Side != e.Side {
					continue
				}
				if match >= 0 {
					return
				}
				match = idx
			}
			if match >= 0 {
				b.pattern("cancel_build", []int{n, match}, []Ref{row(*e), b.Actions[match].Evidence[0], end})
			}
			return
		}
		a.Status = "ambiguous"
	} else if next != nil {
		a.Evidence = append(a.Evidence, row(*next))
		switch {
		case !isolatedEvent(group, i+1):
			a.Status = "ambiguous"
		case next.Kind == "monkConversion" || next.Kind == "ownerChanged" || next.Tag == "ownerChanged" || e.Side > 0 && next.Side > 0 && next.Side != e.Side:
			a.Status = "ownership_boundary"
		case canFinishConstruction(group, i):
			a.Status = "completed"
		case next.Tag == "died" && next.Side == e.Side && e.Side > 0:
			a.Status = "interrupted"
		case next.Tag == "created" || next.Tag == "underConstruction":
			a.Status = "generation_boundary"
		}
	}
	b.action(a)
}

func (b *behaviorBuilder) boundary(id int, from, to int64) bool {
	times := b.bounds[id]
	j := sort.Search(len(times), func(i int) bool { return times[i] >= from })
	return j < len(times) && times[j] <= to
}

// Pair only neighboring, unambiguous events on the same subject and target.
// Keep unmatched starts and terminal observations individually addressable.
func (b *behaviorBuilder) pair(group []*Event, garrison bool) {
	for i := 0; i < len(group); i++ {
		e := group[i]
		a := Action{Side: e.Side, Entities: []int{e.Entity}, Evidence: []Ref{row(*e)}, Status: "unresolved"}
		start := e.Tag == "researching"
		a.Kind = "research"
		task := e.Tech
		a.Task = &task
		if garrison {
			a.Kind = "garrison"
			a.Task = nil
			start = e.Tag == "garrisoned"
			if e.Object >= 0 {
				a.Entities = append(a.Entities, e.Object)
			}
		}
		if !isolatedEvent(group, i) {
			a.Status = "ambiguous"
		} else if !start {
			switch e.Tag {
			case "completed":
				a.Status = "completion_observed"
			case "canceled", "cancelled":
				a.Status = "cancellation_observed"
			case "ungarrisoned":
				a.Status = "exit_observed"
			default:
				a.Status = "unknown"
			}
		} else if i+1 < len(group) {
			end := group[i+1]
			if e.Side > 0 && e.Side == end.Side && isolatedEvent(group, i+1) && !b.boundary(e.Entity, e.At, end.At) {
				switch {
				case garrison && e.Object >= 0 && e.Object == end.Object && end.Tag == "ungarrisoned" && !b.boundary(e.Object, e.At, end.At):
					a.Status = "exited"
				case !garrison && end.Tag == "completed":
					a.Status = "completed"
				case !garrison && (end.Tag == "canceled" || end.Tag == "cancelled"):
					a.Status = "canceled"
				}
				if a.Status != "unresolved" {
					a.Evidence = append(a.Evidence, row(*end))
					i++
				}
			}
		}
		b.action(a)
	}
}

func (b *behaviorBuilder) synchronizedEntries() {
	type key struct {
		side, target int
		at           int64
	}
	groups := map[key][]int{}
	for i, a := range b.Actions {
		if a.Kind == "garrison" && a.Side > 0 && a.Status == "exited" {
			k := key{a.Side, a.Entities[1], a.Start}
			groups[k] = append(groups[k], i)
		}
	}
	for _, indices := range groups {
		if len(indices) < 2 {
			continue
		}
		var refs []Ref
		for _, i := range indices {
			refs = append(refs, b.Actions[i].Evidence[0])
		}
		b.pattern("synchronized_garrison", indices, refs)
	}
}
