package engine

import (
	"errors"
	"fmt"
	"maps"
)

// Verification audits provenance and command accounting. Unreferenced world
// events remain facts, without implying an interpretation for each one.
type Verification struct {
	Match                                                                  string
	Candidates, References, Commands, ClassifiedCommands, ResidualCommands int
}

type locator struct {
	Ref
	side int
}

func Verify(x *Facts, r *Report) (Verification, error) {
	var v Verification
	if x == nil || r == nil || x.ID != r.Summary.Match || r.Summary.View != "spectator" || r.Summary.Rules != Rules {
		return v, errors.New("invalid report identity or perspective")
	}
	v.Match = x.ID
	// Build an index only for references the report actually uses.
	needed := map[locator]int{}
	commandRefs := map[Ref]bool{}
	counts := map[string]int{}
	ids := map[string]bool{}
	for _, p := range r.Candidates {
		if p.ID == "" || ids[p.ID] || len(p.Evidence) == 0 || p.Start < 0 || p.End < p.Start || p.End > r.Summary.End {
			return v, fmt.Errorf("invalid candidate %q", p.ID)
		}
		ids[p.ID] = true
		counts[p.Kind]++
		v.Candidates++
		for _, ref := range p.Evidence {
			if ref.At < 0 || ref.At > p.End {
				return v, fmt.Errorf("out-of-bounds reference %v", ref)
			}
			key := locator{Ref: ref}
			switch ref.Source {
			case "frame", "entities":
				key.side = p.Side
			case "commands":
				if commandRefs[ref] {
					return v, fmt.Errorf("command accounted twice %v", ref)
				}
				commandRefs[ref] = true
				if p.Kind == "unclassified" {
					v.ResidualCommands++
				} else {
					v.ClassifiedCommands++
				}
				key.side = p.Side
			case "events":
			default:
				return v, fmt.Errorf("unsupported evidence track %s", ref.Source)
			}
			needed[key] = 0
			v.References++
		}
	}
	if !maps.Equal(counts, r.Summary.CandidateCounts) {
		return v, errors.New("candidate totals mismatch")
	}
	visit := func(key locator) {
		if _, ok := needed[key]; ok {
			needed[key]++
		}
	}
	for _, e := range x.Events {
		k := locator{Ref: row(e)}
		if e.Source == "commands" {
			v.Commands++
			if !commandRefs[k.Ref] {
				return v, fmt.Errorf("unaccounted command %v", k.Ref)
			}
			k.side = e.Side
		}
		visit(k)
	}
	if n, ok := x.Tracks["commands"]; ok && int64(v.Commands) != n {
		return v, errors.New("command track length mismatch")
	}
	for _, f := range x.Frames {
		visit(locator{frame(f), f.Side})
		for _, b := range f.Sites {
			visit(locator{Ref{"entities", b.Row, f.At}, f.Side})
		}
	}
	for _, l := range x.Transients {
		visit(locator{Ref{"entities", l.Row, l.Deleted}, l.Side})
	}
	for k, n := range needed {
		if n != 1 {
			return v, fmt.Errorf("expected one source for %+v, found %d", k, n)
		}
	}
	return v, nil
}
