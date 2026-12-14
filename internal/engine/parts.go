package engine

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
)

// Bump only the part whose semantics changed, and bump Rules for the final report.
const (
	eventVersion  = "event-pairs/1"
	playerVersion = "observation-runs/1"
)

type Part struct {
	Output Report
	Focus  map[int][]int64
}
type Dependency struct {
	Match, Scope, Version, Digest string
}
type PartCache interface {
	Lookup(Dependency) (*Part, error)
	Save(Dependency, *Part) error
}

func resolve(cache PartCache, match, scope, version string, inputs []any, compute func(*Part)) (*Part, error) {
	dep := Dependency{Match: match, Scope: scope, Version: version}
	if cache != nil {
		h := sha256.New()
		enc := json.NewEncoder(h)
		for _, input := range inputs {
			if err := enc.Encode(input); err != nil {
				return nil, err
			}
		}
		dep.Digest = hex.EncodeToString(h.Sum(nil))
		prior, err := cache.Lookup(dep)
		if err != nil {
			return nil, err
		}
		if prior != nil {
			if prior.Output.Summary.Match != match {
				return nil, errors.New("part identity mismatch")
			}
			return prior, nil
		}
	}
	p := &Part{Output: Report{Summary: Summary{Match: match, CandidateCounts: map[string]int{}, Audit: clockAudit(nil)}}}
	compute(p)
	if cache != nil {
		if err := cache.Save(dep, p); err != nil {
			return nil, err
		}
	}
	return p, nil
}

func (r *Report) merge(p *Part) {
	a, b := &r.Summary.Audit, p.Output.Summary.Audit
	a.BetweenFrames += b.BetweenFrames
	a.GarrisonPairs += b.GarrisonPairs
	a.Gaps += b.Gaps
	for k, n := range b.Fixed10Missed {
		a.Fixed10Missed[k] += n
	}
	for k, n := range b.AdaptiveMissed {
		a.AdaptiveMissed[k] += n
	}
	r.Summary.Players = append(r.Summary.Players, p.Output.Summary.Players...)
	r.Candidates = append(r.Candidates, p.Output.Candidates...)
	r.Samples = append(r.Samples, p.Output.Samples...)
	for k, n := range p.Output.Summary.CandidateCounts {
		r.Summary.CandidateCounts[k] += n
	}
}

// construction looks across ownership changes, including for sites that have
// never matched an event. A newly inserted lifecycle row must invalidate the
// reader, but unrelated players' lifecycle rows should not.
func playerDependencies(frames []Frame, events []Event) []Event {
	side := frames[0].Side
	sites := make(map[int]bool)
	for _, f := range frames {
		for _, s := range f.Sites {
			sites[s.ID] = true
		}
	}
	var deps []Event
	for _, e := range events {
		if e.Side == side || (e.Kind == "lifeCycle" && sites[e.Entity]) {
			deps = append(deps, e)
		}
	}
	return deps
}
