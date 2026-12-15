// Package synctime verifies discrete clock anchors between two SAGE tables.
// It never infers capture independence or order between simultaneous tracks.
package synctime

import (
	"context"
	"errors"
	"math"

	"github.com/YJM1024/aoe2-academy/internal/sage"
)

var (
	ErrIdentity     = errors.New("different or missing material identity")
	ErrSource       = errors.New("unverified clock source")
	ErrClock        = errors.New("incompatible clock evidence")
	ErrInsufficient = errors.New("insufficient distinct anchors")
)

type Report struct {
	Status             string   `json:"status"`
	Reason             string   `json:"reason"`
	Revision           string   `json:"revision"`
	Manifest           string   `json:"manifest,omitempty"`
	EventSHA256        string   `json:"event_sha256,omitempty"`
	BirthSHA256        string   `json:"birth_sha256,omitempty"`
	EventClock         string   `json:"event_clock"`
	BirthClock         string   `json:"birth_clock"`
	Unit               string   `json:"unit"`
	ZeroMS             int64    `json:"zero_ms"`
	ToleranceMS        int64    `json:"tolerance_ms"`
	IndependentCapture bool     `json:"independent_capture"`
	IndependentEngine  bool     `json:"independent_engine"`
	EventCount         int      `json:"event_count"`
	BirthCount         int      `json:"birth_count"`
	InitialCount       int      `json:"initial_count"`
	UnpairedBirthCount int      `json:"unpaired_birth_count"`
	Matched            int      `json:"matched"`
	DistinctMS         int      `json:"distinct_ms"`
	FirstMS            int64    `json:"first_ms"`
	LastMS             int64    `json:"last_ms"`
	MaxErrorMS         int64    `json:"max_error_ms"`
	FirstDifference    *Anchor  `json:"first_difference,omitempty"`
	Anchors            []Anchor `json:"anchors"`
	Initial            []point  `json:"initial,omitempty"`
	UnpairedBirths     []point  `json:"unpaired_births,omitempty"`
	InitialBirths      []point  `json:"initial_births,omitempty"`
	MissingEvents      []point  `json:"missing_events,omitempty"`
	Missing            []point  `json:"missing,omitempty"`
}

type Anchor struct {
	Entity     int   `json:"entity"`
	Owner      int   `json:"owner"`
	Generation int   `json:"generation"`
	EventRow   int   `json:"event_row"`
	BirthRow   int   `json:"birth_row"`
	EventMS    int64 `json:"event_ms"`
	BirthMS    int64 `json:"birth_ms"`
	ResidualMS int64 `json:"residual_ms"`
}

type point struct {
	Row    int   `json:"row"`
	Entity int   `json:"entity"`
	Owner  int   `json:"owner"`
	AtMS   int64 `json:"at_ms"`
}
type streams struct {
	unit           string
	events, births []point
	initial        map[int]point
	reused         map[int]bool
	built          map[int]bool
}

// Check requires the caller to authorize both snapshots. It rechecks the
// manifests and retains the exact hashed handles for both projections.
func Check(ctx context.Context, material, reference *sage.Source) (Report, error) {
	if err := ctx.Err(); err != nil {
		return Report{}, err
	}
	if material == nil || reference == nil || material.Digest == "" || material.Digest != reference.Digest {
		return Report{Status: "rejected", Reason: "identity"}, ErrIdentity
	}
	s, events, births, err := read(ctx, material, reference)
	if err != nil {
		return Report{Status: "rejected", Reason: "source"}, err
	}
	r, err := compare(s)
	if ctx.Err() != nil {
		return Report{}, ctx.Err()
	}
	r.Manifest, r.EventSHA256, r.BirthSHA256 = material.Digest, events, births
	return r, err
}

func compare(s streams) (Report, error) {
	r := Report{Revision: "sage-construction/1", Status: "rejected", EventClock: "events.worldTime", BirthClock: "entities.sage:creationTime", Unit: s.unit, EventCount: len(s.events), BirthCount: len(s.births), FirstMS: -1, LastMS: -1}
	reject := func(reason string, p point) (Report, error) {
		r.Reason = reason
		r.Missing = append(r.Missing, p)
		return r, ErrClock
	}
	if s.unit != "game_ms" {
		r.Reason = "unit"
		return r, ErrClock
	}
	// Physical entity rows follow snapshot windows, not creation time within a
	// window. Never sort by creationTime or select a generation by nearest time.
	byID := make(map[int]point, len(s.births))
	for i, p := range s.births {
		if p.Row <= 0 || i > 0 && s.births[i-1].Row >= p.Row || p.Entity <= 0 || p.AtMS < 0 || p.AtMS > math.MaxUint32 {
			return reject("birth_order_or_value", p)
		}
		if _, ok := byID[p.Entity]; ok || s.reused[p.Entity] || s.initial[p.Entity].Row != 0 {
			return reject("ambiguous_birth", p)
		}
		byID[p.Entity] = p
	}
	seen := make(map[int]bool, len(s.events))
	for i, p := range s.events {
		if p.Row <= 0 || p.AtMS < 0 || p.AtMS > math.MaxUint32 || i > 0 && (s.events[i-1].Row >= p.Row || s.events[i-1].AtMS > p.AtMS) {
			return reject("event_order_or_value", p)
		}
		if p.Entity <= 0 || p.Owner <= 0 || seen[p.Entity] || s.reused[p.Entity] {
			return reject("ambiguous_event", p)
		}
		seen[p.Entity] = true
		b, ok := byID[p.Entity]
		if !ok {
			if first, ok := s.initial[p.Entity]; ok && first.Owner == p.Owner && first.AtMS == 0 {
				r.Initial = append(r.Initial, p)
				r.InitialBirths = append(r.InitialBirths, first)
			} else {
				r.Missing = append(r.Missing, p)
			}
			continue
		}
		if b.Owner != p.Owner {
			return reject("ownership", p)
		}
		a := Anchor{Entity: p.Entity, Owner: p.Owner, Generation: 1, EventRow: p.Row, BirthRow: b.Row, EventMS: p.AtMS, BirthMS: b.AtMS, ResidualMS: b.AtMS - p.AtMS}
		if r.FirstMS < 0 {
			r.FirstMS = p.AtMS
		}
		if r.LastMS != p.AtMS {
			r.DistinctMS++
		}
		r.LastMS = p.AtMS
		if a.ResidualMS != 0 && r.FirstDifference == nil {
			r.FirstDifference = &a
		}
		r.MaxErrorMS = max(r.MaxErrorMS, a.ResidualMS, -a.ResidualMS)
		r.Anchors = append(r.Anchors, a)
	}
	for _, p := range s.births {
		if !seen[p.Entity] {
			r.UnpairedBirths = append(r.UnpairedBirths, p)
			// Already complete objects need not have a construction start. For
			// unfinished ones, a dropped event cannot count as a successful sync.
			if !s.built[p.Entity] {
				r.MissingEvents = append(r.MissingEvents, p)
			}
		}
	}
	r.Matched, r.InitialCount, r.UnpairedBirthCount = len(r.Anchors), len(r.Initial), len(r.UnpairedBirths)
	switch {
	case r.FirstDifference != nil:
		r.Reason = "clock_difference"
		return r, ErrClock
	case len(r.MissingEvents) > 0:
		r.Reason = "missing_event"
		return r, ErrClock
	case len(r.Missing) > 0:
		r.Reason = "missing_birth"
		return r, ErrClock
	case r.DistinctMS < 3:
		r.Status, r.Reason = "unverified", "insufficient_anchors"
		return r, ErrInsufficient
	}
	r.Status, r.Reason = "matched", "same_manifest_unique_building_owner_discrete_only"
	return r, nil
}
