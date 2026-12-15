// Package projection limits an authorized reader to discrete SAGE observations.
// The caller resolves the material, seat and cutoff from a live grant and must
// revalidate it before every operation and delivery. A Source is request-local.
package projection

import (
	"context"
	"errors"
	"maps"
	"slices"

	"github.com/YJM1024/aoe2-academy/internal/statefeed"
)

// ErrUnavailable deliberately hides reader diagnostics and underlying offsets.
var ErrUnavailable = errors.New("此视角或时刻不可用")

type Reader interface {
	Header() statefeed.Header
	Read(context.Context, int64, int64, func(statefeed.Frame) error) error
}

// Source does not embed Reader. Neither raw events nor the original header
// and index are part of the restricted clock's interface.
type Source struct {
	reader              Reader
	seat, width, height int
	cutoff              int64
}

func Restrict(r Reader, seat int, cutoffMS int64) (*Source, error) {
	if r == nil || seat != 1 && seat != 2 || cutoffMS < 0 {
		return nil, ErrUnavailable
	}
	h := r.Header()
	m := h.Map
	for _, key := range []string{"world", "players", "entities", "fow_mask"} {
		if h.Report.Tracks[key].Samples <= 0 {
			return nil, ErrUnavailable
		}
	}
	if m.Width <= 0 || m.Height <= 0 || m.Width > 4096 || m.Height > 4096 || cutoffMS < m.FirstMS || cutoffMS > m.LastMS {
		return nil, ErrUnavailable
	}
	return &Source{r, seat, m.Width, m.Height, cutoffMS}, nil
}

// Seek rebuilds memory from the first window, including on reverse seeks.
// No state is retained by the reader wrapper after cancellation or failure.
func (s *Source) Seek(ctx context.Context, ms int64) (statefeed.Frame, error) {
	if s == nil || s.reader == nil || ms < 0 || ms > s.cutoff || ctx.Err() != nil {
		return statefeed.Frame{}, ErrUnavailable
	}
	p := newProjector(s.seat, s.width, s.height, ms)
	err := s.reader.Read(ctx, 0, ms, func(f statefeed.Frame) error {
		if f.Window == -1 {
			return nil
		}
		return p.observe(ctx, f)
	})
	if err != nil || ctx.Err() != nil || !p.ready() {
		return statefeed.Frame{}, ErrUnavailable
	}
	result := p.snapshot()
	if ctx.Err() != nil {
		return statefeed.Frame{}, ErrUnavailable
	}
	return result, nil
}

// Events intentionally has no raw event cursor. Neither issuer nor ownership
// proves observation or message delivery. Never consult hidden event counts.
func (s *Source) Events(ctx context.Context, from, to int64, cb func(statefeed.Event) error) error {
	if s == nil || s.reader == nil || ctx.Err() != nil || from < 0 || to < from || to > s.cutoff || cb == nil {
		return ErrUnavailable
	}
	return nil
}

type projector struct {
	seat, width, height, next int
	cutoff, at                int64
	hasSlots, hasFog          bool
	memory                    map[int]statefeed.Entity
	cells                     map[int]cell
	counts                    map[int]int
}

type cell struct {
	mask     uint32
	conflict bool
}

func newProjector(seat, width, height int, cutoff int64) *projector {
	return &projector{
		seat: seat, width: width, height: height, cutoff: cutoff, at: -1,
		memory: make(map[int]statefeed.Entity), cells: make(map[int]cell), counts: make(map[int]int),
	}
}

func (p *projector) ready() bool {
	return p.next > 0 && p.hasSlots && p.hasFog
}

func (p *projector) observe(ctx context.Context, f statefeed.Frame) error {
	if ctx.Err() != nil || f.AtMS <= p.at || f.AtMS > p.cutoff || f.Window != p.next || len(f.Players) != 3 {
		return ErrUnavailable
	}
	var seats [3]bool
	for _, r := range f.Players {
		id, ok := r.Values["id"].(int)
		if !ok || id < 0 || id >= len(seats) || seats[id] || r.Window != f.Window || r.AtMS != f.AtMS {
			return ErrUnavailable
		}
		seats[id] = true
	}
	clear(p.cells)
	for _, g := range f.Fog {
		if g.AtMS != f.AtMS || g.X < 0 || g.X >= p.width || g.Y < 0 || g.Y >= p.height {
			continue
		}
		k := g.Y*p.width + g.X
		prev, ok := p.cells[k]
		p.cells[k] = cell{g.Mask, ok && (prev.conflict || prev.mask != g.Mask)}
		p.hasFog = true
	}
	clear(p.counts)
	for i := range f.Entities {
		e := &f.Entities[i]
		if !e.DoppleFlag {
			p.counts[e.ID]++
			if len(e.LastSeen) == 3 && e.LastSeen[p.seat] != nil {
				p.hasSlots = true
			}
		}
	}
	for i := range f.Entities {
		e := &f.Entities[i]
		if p.counts[e.ID] != 1 || !p.visible(e, f.AtMS) {
			continue
		}
		// Store only the fields that were known at this instant. Unobserved rows,
		// including deletion and ID reuse, cannot invalidate a prior observation.
		x, y, at := *e.X, *e.Y, f.AtMS
		p.memory[e.ID] = statefeed.Entity{
			ID: e.ID, Generation: e.Generation, OwnerID: e.OwnerID, MasterID: e.MasterID,
			Model: e.Model, X: &x, Y: &y, LastSeenMS: &at, SeenWindow: f.Window,
		}
	}
	p.at = f.AtMS
	p.next++
	return nil
}

func (p *projector) visible(e *statefeed.Entity, at int64) bool {
	if e.Generation <= 0 || e.DoppleFlag || e.Model != "CombatEntity" || e.OwnerID != 1 && e.OwnerID != 2 ||
		e.InsideObjID == nil || *e.InsideObjID != 0 || e.DuctType != "Created" && e.DuctType != "Updated" ||
		e.DeletedMS != nil || e.CreatedMS != nil && *e.CreatedMS > at || len(e.LastSeen) != 3 ||
		e.LastSeen[p.seat] == nil || int64(*e.LastSeen[p.seat]) != at || e.X == nil || e.Y == nil {
		return false
	}
	x, y := *e.X, *e.Y
	// The positive bounds also reject NaN. For nonnegative finite coordinates
	// integer conversion is floor, as required by the original FoW grid.
	if !(x >= 0 && x < float32(p.width) && y >= 0 && y < float32(p.height)) {
		return false
	}
	c, ok := p.cells[int(y)*p.width+int(x)]
	return ok && !c.conflict && c.mask&(1<<p.seat) != 0
}

func (p *projector) snapshot() statefeed.Frame {
	f := statefeed.Frame{AtMS: p.at, Window: p.next - 1}
	for _, id := range slices.Sorted(maps.Keys(p.memory)) {
		e := p.memory[id]
		x, y, at := *e.X, *e.Y, *e.LastSeenMS
		e.X, e.Y, e.LastSeenMS = &x, &y, &at
		e.Remembered = e.SeenWindow != f.Window
		f.Entities = append(f.Entities, e)
	}
	return f
}
