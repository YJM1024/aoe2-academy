package engine

import "slices"

// Merge adjacent readings only with matching ownership, generation, task and
// nondecreasing work. Observation runs are not proof of uninterrupted work.
func (b *behaviorBuilder) production(x *Facts) {
	type reading struct {
		site  Site
		index int
	}
	limit := gapLimit(clockAudit(x.Clock))
	var prev Frame
	var before map[int]reading
	var last, lastRising []int
	parallel, progress := -1, -1
	for _, f := range x.Frames {
		if prev.Side != f.Side || gap(prev, f, limit) {
			before = nil
			last, lastRising = nil, nil
		}
		now := map[int]reading{}
		var ids []int
		for _, s := range f.Sites {
			if s.ID < 0 {
				continue
			}
			if _, dup := now[s.ID]; dup {
				now[s.ID] = reading{index: -1}
				continue
			}
			now[s.ID] = reading{site: s}
			ids = append(ids, s.ID)
		}
		slices.Sort(ids)
		var active, rising []int
		var refs, starts, ends []Ref
		for _, id := range ids {
			item := now[id]
			s := item.site
			if item.index < 0 || s.Task < 0 || s.Master < 0 || s.Work == nil || *s.Work < 0 {
				delete(now, id)
				continue
			}
			ref := Ref{"entities", s.Row, f.At}
			old, ok := before[id]
			same := ok && old.site.Master == s.Master && old.site.Task == s.Task && !b.boundary(id, prev.At, f.At)
			if same && *s.Work >= *old.site.Work {
				item.index = old.index
				a := &b.Actions[item.index]
				start := a.Evidence[len(a.Evidence)-1]
				a.End = f.At
				a.Evidence = append(a.Evidence, ref)
				if *s.Work > *old.site.Work {
					rising = append(rising, item.index)
					starts = append(starts, start)
					ends = append(ends, ref)
					a.Status = "progress_observed"
				}
			} else {
				task := s.Task
				item.index = b.action(Action{Kind: "production", Status: "observed", Side: f.Side, Entities: []int{id}, Task: &task, Evidence: []Ref{ref}})
				if same {
					a := b.Actions[old.index]
					b.pattern("task_reset", []int{old.index, item.index}, []Ref{a.Evidence[len(a.Evidence)-1], ref})
				}
			}
			now[id] = item
			active = append(active, item.index)
			refs = append(refs, ref)
		}
		if len(active) >= 2 {
			if slices.Equal(last, active) {
				p := &b.Patterns[parallel]
				p.End = f.At
				p.Evidence = append(p.Evidence, refs...)
			} else {
				parallel = b.pattern("parallel_production", active, refs)
			}
		}
		if len(rising) >= 2 {
			if slices.Equal(lastRising, rising) {
				p := &b.Patterns[progress]
				p.End = f.At
				p.Evidence = append(p.Evidence, ends...)
			} else {
				progress = b.pattern("parallel_progress", rising, append(starts, ends...))
			}
		}
		prev, before, last, lastRising = f, now, active, rising
	}
	for i, a := range b.Actions {
		if a.Kind == "production" && a.Status == "progress_observed" {
			b.pattern("task_progress", []int{i}, []Ref{a.Evidence[0], a.Evidence[len(a.Evidence)-1]})
		}
	}
}
