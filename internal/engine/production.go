package engine

import (
	"cmp"
	"slices"
)

// ProductionRecord is anchored to one source row. Prior contains only evidence
// already available at that row's timestamp, never a later outcome.
type ProductionRecord struct {
	Ref
	Side     int
	Kind     string
	Entity   *int     `json:",omitempty"`
	Building *int     `json:",omitempty"`
	Task     *int     `json:",omitempty"` // task ID for a site, tech ID for research
	Work     *float32 `json:",omitempty"`
	Prior    []Ref    `json:",omitempty"`
}

// ProductionRecords consumes the same verified facts and behaviors as the
// review queue. Display newest instants first, preserving row order on ties.
// The ordering of different tracks at a tie has no causal meaning.
func ProductionRecords(x *Facts, b BehaviorSet) []ProductionRecord {
	if x == nil || (x.Source != "sage" && x.Source != "recording") {
		return nil
	}
	var out []ProductionRecord
	add := func(r ProductionRecord) {
		if r.Kind == "" || r.Row <= 0 || r.At < 0 {
			return
		}
		if r.Side < 1 || r.Side > 8 {
			r.Side = -1
		}
		out = append(out, r)
	}
	for _, e := range x.Events {
		r := ProductionRecord{Ref: row(e), Side: e.Side}
		if e.Source == "commands" {
			switch e.Kind {
			case "build", "buildwall", "cancelbuild", "queue", "multiqueue", "research":
				r.Kind = commandBehavior(e.Kind)
			default:
				continue
			}
			if e.Kind == "build" && e.BuildingID != nil {
				r.Building = new(int(*e.BuildingID))
			}
			// SAGE's command projection does not carry a technology ID.
			if e.Kind == "research" && x.Source == "recording" && e.Tech >= 0 {
				r.Task = new(e.Tech)
			}
			if e.Kind == "cancelbuild" && len(e.Units) == 1 && e.Units[0] >= 0 {
				r.Entity = new(e.Units[0])
			}
			add(r)
			continue
		}
		if x.Source != "sage" || e.Source != "events" {
			continue
		}
		switch e.Kind {
		case "lifeCycle":
			switch e.Tag {
			case "underConstruction":
				r.Kind = "construction_started"
			case "constructed":
				r.Kind = "construction_completed"
			default:
				continue
			}
		case "techStatus":
			switch e.Tag {
			case "researching":
				r.Kind = "research_started"
			case "completed":
				r.Kind = "research_completed"
			case "canceled", "cancelled":
				r.Kind = "research_canceled"
			default:
				continue
			}
			if e.Tech >= 0 {
				r.Task = new(e.Tech)
			}
		default:
			continue
		}
		if e.Entity >= 0 {
			r.Entity = new(e.Entity)
		}
		add(r)
	}
	if x.Source == "sage" {
		productionObservations(x, b, add)
	}
	slices.SortFunc(out, func(a, b ProductionRecord) int {
		return cmp.Or(cmp.Compare(b.At, a.At), cmp.Compare(a.Source, b.Source), cmp.Compare(a.Row, b.Row))
	})
	return out
}

func productionObservations(x *Facts, b BehaviorSet, add func(ProductionRecord)) {
	// Reuse the construction rules for ownership, generation and cancellation.
	// Do not attach any result to the original start or order.
	for _, a := range b.Actions {
		if a.Kind == "construction" && a.Status == "interrupted" && len(a.Entities) == 1 &&
			len(a.Evidence) == 2 && a.Evidence[0].At < a.Evidence[1].At {
			add(ProductionRecord{Ref: a.Evidence[1], Side: a.Side, Kind: "construction_interrupted",
				Entity: new(a.Entities[0]), Prior: []Ref{a.Evidence[0]}})
		}
	}
	canceled := map[Ref]Pattern{}
	for _, p := range b.Patterns {
		if p.Kind != "cancel_build" || len(p.Evidence) != 3 {
			continue
		}
		start, order, end := p.Evidence[0], p.Evidence[1], p.Evidence[2]
		if start.At < order.At && order.At < end.At {
			canceled[end] = p
		}
	}
	for _, l := range x.Transients {
		r := ProductionRecord{Ref: Ref{"entities", l.Row, l.Deleted}, Side: l.Side, Kind: "building_removed"}
		if l.ID >= 0 {
			r.Entity = new(l.ID)
		}
		if p, ok := canceled[r.Ref]; ok && p.Side == l.Side && p.Evidence[0].At == l.Created {
			r.Kind = "cancel_build"
			r.Prior = slices.Clone(p.Evidence[:2])
		}
		add(r)
	}
	for _, f := range x.Frames {
		for _, s := range f.Sites {
			if s.ID < 0 || s.Task < 0 {
				continue
			}
			r := ProductionRecord{Ref: Ref{"entities", s.Row, f.At}, Side: f.Side,
				Kind: "progress", Entity: new(s.ID), Task: new(s.Task)}
			if s.Master >= 0 {
				r.Building = new(s.Master)
			}
			if profileValid(s.Work) {
				r.Work = new(*s.Work)
			}
			add(r)
		}
	}
}
