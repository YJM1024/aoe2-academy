package academy

import (
	"cmp"
	"encoding/json"
	"errors"
	"fmt"
	"slices"

	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/store"
)

type PlanItem struct {
	ID, Kind, Status           string
	Side, Priority, InputBytes int
	At                         int64
}
type Plan struct {
	Match                                            string
	Budget, PlannedBytes, Selected, Deferred, Cached int
	Items                                            []PlanItem
}

// Plan is a dry run. Never discard a candidate when the budget runs out.
// Greedy priority order is stable. Within a tie, prefer the earlier point.
func (s *Service) Plan(id, question string, minPriority, budget int) (Plan, error) {
	if budget < 0 || minPriority < 0 || minPriority > 100 {
		return Plan{}, errors.New("invalid byte budget or priority")
	}
	k, err := s.resolve(id)
	if err != nil {
		return Plan{}, err
	}
	r, err := s.report(k)
	if err != nil {
		return Plan{}, err
	}
	p := Plan{Match: id, Budget: budget}
	points := slices.Clone(r.Candidates)
	slices.SortStableFunc(points, func(a, b engine.Candidate) int { return cmp.Compare(b.Priority, a.Priority) })
	for i, c := range points {
		// Restrict lookup to one item so planning stays linear after sorting.
		one := engine.Report{Summary: r.Summary, Candidates: points[i : i+1]}
		card, err := one.Card("point", c.ID, question)
		if err != nil {
			return Plan{}, err
		}
		data, digest, err := encodeCard(k.Parser, card)
		if err != nil {
			return Plan{}, err
		}
		item := PlanItem{ID: c.ID, Kind: c.Kind, Side: c.Side, Priority: c.Priority, InputBytes: len(data), At: c.Start}
		prior, err := s.repo.Cached(fmt.Sprintf("%x", digest))
		switch {
		case err == nil:
			var a engine.Explanation
			if err := json.Unmarshal(prior, &a); err != nil {
				return Plan{}, err
			}
			if err := engine.Check(card, a); err != nil {
				return Plan{}, err
			}
			item.Status = "cached"
			p.Cached++
		case !errors.Is(err, store.ErrMissing):
			return Plan{}, err
		case c.Priority < minPriority:
			item.Status = "below_priority"
			p.Deferred++
		case len(data) > budget-p.PlannedBytes:
			item.Status = "over_budget"
			p.Deferred++
		default:
			item.Status = "selected"
			p.Selected++
			p.PlannedBytes += len(data)
		}
		p.Items = append(p.Items, item)
	}
	return p, nil
}
