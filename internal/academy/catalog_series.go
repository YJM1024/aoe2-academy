package academy

import (
	"cmp"
	"errors"
	"maps"
	"slices"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

// Kind includes its evidence layer. The first occurrence is an address for
// points/clip (candidate) or study -section behaviors (pattern).
type CatalogSignal struct {
	Kind, FirstID string
	Count         int
	FirstMS       int64
}

type CatalogChange struct {
	Kind          string
	Before, After int
	FirstShiftMS  *int64 `json:",omitempty"`
}

func catalogSignals(m *CatalogMatch, x *engine.Facts, r *engine.Report) error {
	b, err := engine.DeriveBehaviors(x)
	if err != nil {
		return errors.New("无法核对行为模式")
	}
	for i := range m.Seats {
		seat := &m.Seats[i]
		byKind := map[string]CatalogSignal{}
		add := func(kind, id string, at int64) {
			s := byKind[kind]
			if s.Count == 0 || at < s.FirstMS {
				s.Kind, s.FirstID, s.FirstMS = kind, id, at
			}
			s.Count++
			byKind[kind] = s
		}
		for _, p := range r.Candidates {
			if p.Side == seat.Side && p.Kind != "unclassified" {
				if !catalogToken.MatchString(p.Kind) || !catalogToken.MatchString(p.ID) {
					return errors.New("候选标识无效")
				}
				add("candidate/"+p.Kind, p.ID, p.Start)
			}
		}
		for _, p := range b.Patterns {
			if p.Side == seat.Side {
				add("pattern/"+p.Kind, p.ID, p.Start)
			}
		}
		for _, key := range slices.Sorted(maps.Keys(byKind)) {
			seat.Signals = append(seat.Signals, byKind[key])
		}
	}
	return nil
}

func catalogSeries(matches []CatalogMatch) {
	slices.SortFunc(matches, func(a, b CatalogMatch) int { return cmp.Compare(a.Round, b.Round) })
	for i := range matches {
		now := &matches[i]
		if i == 0 || matches[i-1].Round+1 != now.Round {
			now.Comparison = "no_previous_round"
			continue
		}
		prev := &matches[i-1]
		now.PreviousMap = prev.Map
		now.Comparison = catalogMismatch(*prev, *now)
		if now.Comparison == "" {
			now.Comparison = "adjacent"
		}
		for j := range now.Seats {
			next := &now.Seats[j]
			for _, last := range prev.Seats {
				if last.Player == "" || next.Player != last.Player {
					continue
				}
				next.PreviousSide, next.PreviousCiv = last.Side, last.Civ
				if now.Comparison == "adjacent" {
					next.Changes = catalogChanges(last.Signals, next.Signals)
				}
			}
		}
	}
}

func catalogChanges(before, after []CatalogSignal) []CatalogChange {
	pairs := map[string][2]CatalogSignal{}
	for _, s := range before {
		pairs[s.Kind] = [2]CatalogSignal{s}
	}
	for _, s := range after {
		pairs[s.Kind] = [2]CatalogSignal{pairs[s.Kind][0], s}
	}
	var changes []CatalogChange
	for _, kind := range slices.Sorted(maps.Keys(pairs)) {
		pair := pairs[kind]
		a, b := pair[0], pair[1]
		if a.Count == b.Count && a.FirstMS == b.FirstMS {
			continue
		}
		change := CatalogChange{Kind: kind, Before: a.Count, After: b.Count}
		if a.Count > 0 && b.Count > 0 {
			shift := b.FirstMS - a.FirstMS
			change.FirstShiftMS = &shift
		}
		changes = append(changes, change)
	}
	return changes
}
