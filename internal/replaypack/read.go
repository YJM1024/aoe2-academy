package replaypack

import (
	"bytes"
	"compress/zlib"
	"context"
	"io"
	"math"
	"slices"
	"sort"

	"github.com/YJM1024/aoe2-academy/internal/observation"
	"github.com/YJM1024/aoe2-academy/internal/statefeed"
)

// Cached entity literals are immutable. A copied row points into the
// immediately preceding window. Decode its own pointer fields on delivery.
type stored struct {
	statefeed.Frame
	refs []reference
}
type chunk struct {
	id     int
	frames []stored
}

func eventBefore(a, b statefeed.Event) bool {
	if a.AtMS != b.AtMS {
		return a.AtMS < b.AtMS
	}
	if a.Source != b.Source {
		return a.Source < b.Source
	}
	if a.Row != b.Row {
		return a.Row < b.Row
	}
	return a.Kind < b.Kind
}
func (d *decoder) frame(prev []reference, after int64, win int, h statefeed.Header, legacy bool) stored {
	var out stored
	out.AtMS = d.l()
	out.Window = d.i()
	if out.AtMS <= after || out.Window != win {
		d.bad = true
		return out
	}
	if n := d.count(4096, 36); n >= 0 {
		out.Players = make([]observation.Record, n)
		for i := range n {
			p := d.record()
			if d.bad || p.Manifest != h.Digest || p.Source != "players" || p.AtMS != out.AtMS || p.Window != win || p.Row < 1 {
				d.bad = true
				return out
			}
			out.Players[i] = p
		}
	}
	if n := d.count(65536, 56); n >= 0 {
		out.Events = make([]statefeed.Event, n)
		for i := range n {
			v := statefeed.Event{AtMS: d.l(), Source: d.s(), Row: d.i(), Kind: d.s(), Record: d.record()}
			if d.bad || v.AtMS <= after || v.AtMS > out.AtMS || v.Record.Manifest != h.Digest || v.Record.AtMS != v.AtMS || v.Record.Source != v.Source ||
				v.Row <= 0 || v.Record.Row != v.Row || (v.Source != "commands" && v.Source != "entities" && v.Source != "events") ||
				i > 0 && !eventBefore(out.Events[i-1], v) {
				d.bad = true
				return out
			}
			out.Events[i] = v
		}
	}
	if n := d.count(1000000, 20); n >= 0 {
		out.Fog = make([]statefeed.Fog, n)
		for i := range n {
			out.Fog[i].AtMS = int64(d.u())
		}
		for i := range n {
			out.Fog[i].Row = d.i() + i
		}
		for i := range n {
			out.Fog[i].X = d.i()
		}
		for i := range n {
			out.Fog[i].Y = d.i()
		}
		for i := range n {
			f := &out.Fog[i]
			f.Mask = d.u()
			if f.AtMS <= after || f.AtMS > out.AtMS || f.Row < 1 || i > 0 && (f.AtMS < out.Fog[i-1].AtMS || f.Row <= out.Fog[i-1].Row) {
				d.bad = true
				return out
			}
		}
	}
	if n := d.count(131072, 8); n >= 0 {
		out.refs = make([]reference, n)
		for i := range n {
			row, tag := d.i()+i, d.i()
			if d.bad || (!legacy && (row < 1 || i > 0 && row <= out.refs[i-1].index)) {
				d.bad = true
				return out
			}
			var data []byte
			if tag >= 0 {
				if tag >= len(prev) {
					d.bad = true
					return out
				}
				data = prev[tag].data
			} else {
				data = d.take(-tag)
				sub := decoder{p: data}
				v := sub.entity()
				if sub.bad || len(sub.p) > 0 || v.Generation < 0 || v.Remembered || v.LastSeenMS != nil ||
					(legacy && (row != 0 || v.Generation != 0 || v.Action != nil || v.CreatedMS != nil || v.DeletedMS != nil || v.LastSeen != nil || v.Facing != nil || v.X == nil || v.Y == nil || v.State == nil)) {
					d.bad = true
					return out
				}
			}
			out.refs[i] = reference{row, data}
		}
	}
	if win < 0 && (len(out.refs) > 0 || len(out.Players) > 0) || legacy && (len(out.Players) > 0 || len(out.Events) > 0 || len(out.Fog) > 0) {
		d.bad = true
	}
	return out
}

func (r *Reader) load(ctx context.Context, id int) (*chunk, error) {
	b := r.m.Blocks[id]
	// The first world sample may be later than the first event or FOW row.
	// The damaged interval covers all possible records after the prior block.
	fail := func(reason string) error {
		interval := b
		interval.FirstMS = 0
		if id > 0 {
			interval.FirstMS = r.m.Blocks[id-1].LastMS + 1
		}
		return interval.failure(reason)
	}
	packed := make([]byte, b.PackedBytes)
	if _, e := r.r.ReadAt(packed, b.Offset); e != nil {
		return nil, fail("read failed")
	}
	if e := ctx.Err(); e != nil {
		return nil, e
	}
	if checksum(packed) != b.SHA256 {
		return nil, fail("checksum mismatch")
	}
	in := bytes.NewReader(packed)
	z, err := zlib.NewReader(in)
	if err != nil {
		return nil, fail("invalid compressed stream")
	}
	defer z.Close()
	raw := make([]byte, b.RawBytes)
	if _, err = io.ReadFull(z, raw); err != nil {
		return nil, fail("short block")
	}
	var extra [1]byte
	if n, err := z.Read(extra[:]); n != 0 || err != io.EOF || in.Len() != 0 {
		return nil, fail("stream length mismatch")
	}
	d := decoder{p: raw}
	c := &chunk{id: id, frames: make([]stored, b.Count)}
	var prev []reference
	after := int64(-1)
	if id > 0 {
		after = r.m.Blocks[id-1].LastMS
	}
	for i := range c.frames {
		if err := ctx.Err(); err != nil {
			return nil, err
		}
		frame := d.frame(prev, after, b.Window+i, r.header, r.m.Origin == originLegacy)
		if d.bad || i == 0 && frame.AtMS != b.FirstMS || frame.AtMS > b.LastMS {
			return nil, fail("invalid window, evidence or delta reference")
		}
		c.frames[i] = frame
		after = frame.AtMS
		prev = frame.refs
	}
	if after != b.LastMS || len(d.p) != 0 {
		return nil, fail("unexpected end time or trailing data")
	}
	return c, nil
}

// Verify always reads the underlying bytes, even on a warm reader.
func (r *Reader) Verify(ctx context.Context) error {
	counts := map[string]int64{}
	for i := range r.m.Blocks {
		c, err := r.load(ctx, i)
		if err != nil {
			return err
		}
		for _, frame := range c.frames {
			counts["fow_mask"] += int64(len(frame.Fog))
			counts["players"] += int64(len(frame.Players))
			counts["entities"] += int64(len(frame.refs))
			for _, event := range frame.Events {
				if event.Source != "entities" {
					counts[event.Source]++
				}
			}
		}
	}
	if r.m.Origin == originSage {
		for _, track := range []string{"players", "fow_mask", "entities", "commands", "events"} {
			if r.header.Report.Tracks[track].Samples != counts[track] {
				return ErrInvalid
			}
		}
	}
	return ctx.Err()
}

type request struct {
	epoch, generation uint64
	prefetch          bool
}

func (r *Reader) begin(ctx context.Context, seek, prefetch bool) request {
	r.mu.Lock()
	defer r.mu.Unlock()
	if seek && ctx.Err() == nil {
		r.generation++
	}
	if prefetch {
		r.stats.Prefetches++
	}
	return request{r.epoch, r.generation, prefetch}
}
func (r *Reader) stale(q request) bool { return r.epoch != q.epoch || q.generation != r.generation }
func (r *Reader) check(ctx context.Context, q request) error {
	if err := ctx.Err(); err != nil {
		return err
	}
	r.mu.Lock()
	defer r.mu.Unlock()
	if r.stale(q) {
		return ErrStale
	}
	return nil
}
func (r *Reader) block(ctx context.Context, id int, q request) (*chunk, error) {
	if err := ctx.Err(); err != nil {
		return nil, err
	}
	r.mu.Lock()
	if r.stale(q) {
		r.mu.Unlock()
		return nil, ErrStale
	}
	for i, c := range r.cache {
		if c != nil && c.id == id {
			r.stats.Hits++
			if !q.prefetch {
				r.cache[0], r.cache[i] = c, r.cache[0]
			}
			r.mu.Unlock()
			return c, nil
		}
	}
	r.stats.Misses++
	r.mu.Unlock()
	c, err := r.load(ctx, id)
	r.mu.Lock()
	defer r.mu.Unlock()
	if ctx.Err() != nil || r.stale(q) {
		r.stats.Discarded++
		if ctx.Err() != nil {
			return nil, ctx.Err()
		}
		return nil, ErrStale
	}
	if err != nil {
		return nil, err
	}
	if q.prefetch {
		r.cache[1] = c
	} else {
		r.cache[1] = r.cache[0]
		r.cache[0] = c
	}
	return c, nil
}
func (r *Reader) Invalidate() { r.mu.Lock(); defer r.mu.Unlock(); r.epoch++; r.cache = [2]*chunk{} }
func (r *Reader) locate(ms int64) int {
	return sort.Search(len(r.m.Blocks), func(i int) bool { return r.m.Blocks[i].LastMS >= ms })
}

// Prefetch can be run in a caller-owned goroutine. It can fill only the
// secondary slot and never advances a cursor or displaces the active block.
func (r *Reader) Prefetch(ctx context.Context, ms int64) error {
	if ms < 0 || ms > r.m.LastMS {
		return ErrRange
	}
	q := r.begin(ctx, false, true)
	_, err := r.block(ctx, r.locate(ms), q)
	return err
}
func copyEvent(e statefeed.Event) statefeed.Event { e.Record = copyRecord(e.Record); return e }
func copyEvents(es []statefeed.Event) []statefeed.Event {
	out := slices.Clone(es)
	for i, e := range out {
		out[i] = copyEvent(e)
	}
	return out
}
func (s stored) materialize() statefeed.Frame {
	f := s.Frame
	f.Players = slices.Clone(f.Players)
	for i, p := range f.Players {
		f.Players[i] = copyRecord(p)
	}
	if s.refs != nil {
		f.Entities = make([]statefeed.Entity, len(s.refs))
		for i, row := range s.refs {
			d := decoder{p: row.data}
			f.Entities[i] = d.entity()
			f.Entities[i].Row = row.index
		}
	}
	f.Fog = slices.Clone(f.Fog)
	f.Events = nil
	return f
}

// Seek returns the last physical world observation and only events exactly
// at ms. A point between snapshots never borrows the next world's state.
func (r *Reader) Seek(ctx context.Context, ms int64) (statefeed.Frame, error) {
	var empty statefeed.Frame
	if ms < 0 || ms > r.m.LastMS {
		return empty, ErrRange
	}
	q := r.begin(ctx, true, false)
	id := r.locate(ms)
	c, err := r.block(ctx, id, q)
	if err != nil {
		return empty, err
	}
	at := sort.Search(len(c.frames), func(i int) bool { return c.frames[i].AtMS >= ms })
	es := statefeed.Slice(c.frames[at].Events, ms, ms)
	if c.frames[at].AtMS > ms || c.frames[at].Window < 0 {
		at--
	}
	if at < 0 && id > 0 {
		c, err = r.block(ctx, id-1, q)
		if err != nil {
			return empty, err
		}
		at = len(c.frames) - 1
	}
	out := statefeed.Frame{AtMS: -1, Window: -1}
	if at >= 0 {
		out = c.frames[at].materialize()
	}
	out.Events = copyEvents(es)
	if err := r.check(ctx, q); err != nil {
		return empty, err
	}
	return out, nil
}

func (r *Reader) walk(ctx context.Context, from, to int64, cb func(stored) error) error {
	if from < 0 || to < from || to > math.MaxUint32 {
		return ErrRange
	}
	q := r.begin(ctx, false, false)
	for i := r.locate(from); i < len(r.m.Blocks); i++ {
		c, err := r.block(ctx, i, q)
		if err != nil {
			return err
		}
		for _, v := range c.frames {
			if v.AtMS < from {
				continue
			}
			if err := r.check(ctx, q); err != nil {
				return err
			}
			if err := cb(v); err != nil {
				return err
			}
			if v.AtMS >= to {
				return r.check(ctx, q)
			}
		}
	}
	return r.check(ctx, q)
}

// Read uses inclusive game milliseconds. Events and fog after the last
// selected world are returned as a non-world tail, even before window zero.
func (r *Reader) Read(ctx context.Context, from, to int64, cb func(statefeed.Frame) error) error {
	if cb == nil {
		return ErrRange
	}
	return r.walk(ctx, from, to, func(v stored) error {
		f := statefeed.Frame{Window: -1, AtMS: to}
		if v.AtMS <= to {
			f = v.materialize()
		}
		f.Events = copyEvents(statefeed.Slice(v.Events, from, to))
		left := sort.Search(len(v.Fog), func(i int) bool { return v.Fog[i].AtMS >= from })
		right := sort.Search(len(v.Fog), func(i int) bool { return v.Fog[i].AtMS > to })
		if left > 0 || right < len(v.Fog) || v.AtMS > to {
			f.Fog = slices.Clone(v.Fog[left:right])
		}
		if f.Window < 0 && len(f.Events) == 0 && len(f.Fog) == 0 {
			return nil
		}
		return cb(f)
	})
}
func (r *Reader) Events(ctx context.Context, from, to int64, cb func(statefeed.Event) error) error {
	if cb == nil {
		return ErrRange
	}
	return r.walk(ctx, from, to, func(v stored) error {
		for _, event := range statefeed.Slice(v.Events, from, to) {
			if err := ctx.Err(); err != nil {
				return err
			}
			if err := cb(copyEvent(event)); err != nil {
				return err
			}
		}
		return nil
	})
}
func (r *Reader) PrevEvent(ctx context.Context, beforeMS int64) (statefeed.Event, error) {
	var none statefeed.Event
	if beforeMS < 0 || beforeMS > math.MaxUint32+1 {
		return none, ErrRange
	}
	q := r.begin(ctx, false, false)
	for id := min(r.locate(beforeMS), len(r.m.Blocks)-1); id >= 0; id-- {
		c, err := r.block(ctx, id, q)
		if err != nil {
			return none, err
		}
		for i := len(c.frames) - 1; i >= 0; i-- {
			es := c.frames[i].Events
			j := sort.Search(len(es), func(j int) bool { return es[j].AtMS >= beforeMS })
			if j > 0 {
				return copyEvent(es[j-1]), r.check(ctx, q)
			}
		}
	}
	return none, io.EOF
}
