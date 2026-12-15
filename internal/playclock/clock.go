// Package playclock traverses an already authorized, discrete observation
// stream. A clock belongs to one material revision, grant and perspective.
package playclock

import (
	"context"
	"errors"
	"io"
	"math"
	"sync"

	"github.com/YJM1024/aoe2-academy/internal/statefeed"
)

const MaxEvents = 65536

// Source exposes only visible events, in stable (time, source, row, kind)
// display order. Events includes both endpoints and propagates callback errors.
// Seek returns the last actual world observation, or window -1 before it.
type Source interface {
	Seek(context.Context, int64) (statefeed.Frame, error)
	Events(context.Context, int64, int64, func(statefeed.Event) error) error
}

type Result struct {
	MS      int64             `json:"ms"`
	Ordinal int               `json:"ordinal"`
	Playing bool              `json:"playing"`
	Rate    string            `json:"rate"`
	Frame   statefeed.Frame   `json:"frame"`
	Events  []statefeed.Event `json:"events"`
}

// ordinal counts consumed events at ms. Before the first command the
// position precedes even the first event at firstMS.
type cursor struct {
	ms        int64
	ordinal   int
	remainder int64
	complete  bool
	playing   bool
	rate      string
}

type Clock struct {
	source      Source
	first, last int64
	mu          sync.Mutex
	current     cursor
	pending     *request
}

type request struct{ cancel context.CancelFunc }

func New(source Source, firstMS, lastMS int64) (*Clock, error) {
	if source == nil {
		return nil, ErrSource
	}
	if firstMS < 0 || lastMS < firstMS {
		return nil, ErrRange
	}
	return &Clock{source: source, first: firstMS, last: lastMS, current: cursor{ms: firstMS, rate: "1"}}, nil
}

// Apply never commits a partially read result. A newer operation cancels an
// outstanding read and starts from the last committed cursor. In particular,
// a late error or success cannot restore an earlier position.
func (c *Clock) Apply(ctx context.Context, cmd Command) (Result, error) {
	if err := cmd.validate(); err != nil {
		return Result{}, err
	}
	if err := ctx.Err(); err != nil {
		return Result{}, err
	}
	c.mu.Lock()
	if c.pending != nil {
		c.pending.cancel()
	}
	read, cancel := context.WithCancel(ctx)
	defer cancel()
	req := &request{cancel}
	c.pending = req
	pos := c.current
	c.mu.Unlock()

	r, err := c.run(read, &pos, cmd)
	c.mu.Lock()
	defer c.mu.Unlock()
	if c.pending != req {
		return Result{}, ErrSuperseded
	}
	c.pending = nil
	if ctx.Err() != nil {
		return Result{}, ctx.Err()
	}
	if err != nil {
		return Result{}, err
	}
	c.current = pos
	return r, nil
}

// advance computes whole game milliseconds and retains the fractional part.
// Divide first, so even a valid very large tick at 1x does not overflow.
func (p *cursor) advance(ms, last int64) (int64, error) {
	q := quarters(p.rate)
	whole, part := ms/4, ms%4*q+p.remainder
	if ms < 0 || q == 0 || whole > (last-p.ms)/q {
		return 0, ErrRange
	}
	next := p.ms + whole*q
	if part/4 > last-next || (part/4 == last-next && part%4 != 0) {
		return 0, ErrRange
	}
	p.remainder = part % 4
	return next + part/4, nil
}

func (c *Clock) run(ctx context.Context, p *cursor, cmd Command) (Result, error) {
	events := []statefeed.Event{}
	var err error
	switch cmd.Op {
	case "speed":
		p.rate = cmd.Rate
	case "play":
		p.playing = true
	case "pause":
		p.playing = false
	case "seek":
		if cmd.MS < c.first || cmd.MS > c.last {
			return Result{}, ErrRange
		}
		p.ms, p.ordinal, p.remainder = cmd.MS, 0, 0
		events, err = c.through(ctx, p, cmd.MS)
	case "tick":
		if p.playing && cmd.MS > 0 {
			var end int64
			end, err = p.advance(cmd.MS, c.last)
			if err == nil && end > p.ms {
				events, err = c.through(ctx, p, end)
			}
		}
	case "next", "prev":
		events, err = c.step(ctx, p, cmd.Op == "prev")
	}
	if err != nil {
		return Result{}, err
	}
	// A partial prefix must not reveal a world snapshot that could already
	// reflect later actions at this same millisecond. Never interpolate.
	frame := statefeed.Frame{AtMS: -1, Window: -1}
	if p.complete || p.ms > c.first {
		at := p.ms
		if !p.complete {
			at--
		}
		frame, err = c.source.Seek(ctx, at)
		if err != nil {
			return Result{}, err
		}
		if frame.Window < 0 {
			frame = statefeed.Frame{AtMS: -1, Window: -1}
		} else if frame.AtMS > at || frame.AtMS < 0 {
			return Result{}, ErrSource
		}
		// Events are delivered once, exclusively through the cursor.
		frame.Events = nil
	}
	return Result{MS: p.ms, Ordinal: p.ordinal, Playing: p.playing, Rate: p.rate, Frame: frame, Events: events}, nil
}

func after(a, b statefeed.Event) bool {
	if a.AtMS != b.AtMS {
		return a.AtMS > b.AtMS
	}
	if a.Source != b.Source {
		return a.Source > b.Source
	}
	if a.Row != b.Row {
		return a.Row > b.Row
	}
	return a.Kind > b.Kind
}

func (c *Clock) scan(ctx context.Context, from, to int64, visit func(statefeed.Event) error) error {
	var last statefeed.Event
	seen := false
	return c.source.Events(ctx, from, to, func(e statefeed.Event) error {
		if err := ctx.Err(); err != nil {
			return err
		}
		if e.AtMS < from || e.AtMS > to || seen && !after(e, last) {
			return ErrSource
		}
		last, seen = e, true
		return visit(e)
	})
}

// through emits every newly crossed event, including the unconsumed suffix
// at the starting time, and lands after all events at end.
func (c *Clock) through(ctx context.Context, p *cursor, end int64) ([]statefeed.Event, error) {
	events := []statefeed.Event{}
	skip := p.ordinal
	count := 0
	err := c.scan(ctx, p.ms, end, func(e statefeed.Event) error {
		if skip > 0 {
			if e.AtMS != p.ms {
				return ErrSource
			}
			skip--
			return nil
		}
		if len(events) >= MaxEvents {
			return ErrLimit
		}
		events = append(events, e)
		if e.AtMS == end {
			count++
		}
		return nil
	})
	if err != nil {
		return nil, err
	}
	if skip != 0 {
		return nil, ErrSource
	}
	p.ms, p.ordinal, p.complete = end, count, true
	return events, nil
}

var stop = errors.New("end of playback step")

func (c *Clock) step(ctx context.Context, p *cursor, back bool) ([]statefeed.Event, error) {
	at, ordinal := p.ms, p.ordinal
	if back {
		if ordinal < 2 {
			return c.previousTime(ctx, p)
		}
		ordinal--
	} else if p.complete {
		if at == c.last {
			return nil, io.EOF
		}
		at++
		ordinal = 0
	} else if ordinal == math.MaxInt {
		return nil, ErrLimit
	}

	// Find the destination time first. Probe for siblings only at that
	// millisecond, so an unrelated later corrupt block cannot mask this step.
	if !back {
		err := c.scan(ctx, at, c.last, func(e statefeed.Event) error {
			if e.AtMS == at && ordinal > 0 {
				ordinal--
				return nil
			}
			at = e.AtMS
			return stop
		})
		if err == nil {
			return nil, io.EOF
		}
		if !errors.Is(err, stop) {
			return nil, err
		}
		ordinal = 1
		if at == p.ms {
			ordinal += p.ordinal
		}
	}
	var event statefeed.Event
	seen := 0
	err := c.scan(ctx, at, at, func(e statefeed.Event) error {
		if seen == ordinal {
			return stop
		}
		event = e
		seen++
		return nil
	})
	if err != nil && !errors.Is(err, stop) {
		return nil, err
	}
	if seen != ordinal {
		return nil, ErrSource
	}
	p.ms, p.ordinal, p.complete, p.remainder = at, ordinal, err == nil, 0
	return []statefeed.Event{event}, nil
}

func (c *Clock) previousTime(ctx context.Context, p *cursor) ([]statefeed.Event, error) {
	if p.ms == c.first {
		return nil, io.EOF
	}
	from := c.first
	// Full packs can find the prior group by index. Restricted sources need
	// only the public, already projected range iterator.
	if index, ok := c.source.(interface {
		PrevEvent(context.Context, int64) (statefeed.Event, error)
	}); ok {
		prev, err := index.PrevEvent(ctx, p.ms)
		if err != nil {
			return nil, err
		}
		if prev.AtMS < c.first {
			return nil, io.EOF
		}
		if prev.AtMS >= p.ms {
			return nil, ErrSource
		}
		from = prev.AtMS
	}
	var event statefeed.Event
	count := 0
	err := c.scan(ctx, from, p.ms-1, func(e statefeed.Event) error {
		if e.AtMS != event.AtMS {
			count = 0
		}
		if count == math.MaxInt {
			return ErrLimit
		}
		event = e
		count++
		return nil
	})
	if err != nil {
		return nil, err
	}
	if count == 0 {
		return nil, io.EOF
	}
	p.ms, p.ordinal, p.complete, p.remainder = event.AtMS, count, true, 0
	return []statefeed.Event{event}, nil
}
