package statefeed

import (
	"cmp"
	"context"
	"math"
	"slices"
	"sort"

	"github.com/YJM1024/aoe2-academy/internal/observation"
	"github.com/YJM1024/aoe2-academy/internal/sage"
	"github.com/parquet-go/parquet-go"
)

type span struct {
	first, last, birth int64
	window, row        int
	closed             bool
}
type history map[int][]span

func timestamp(v parquet.Value) int64 {
	if v.IsNull() {
		return -1
	}
	return int64(v.Uint32())
}

// Mirror D1's material-local generation rule. Keep only lifetime boundaries
// before the streaming pass, so even an order before the first snapshot can
// be resolved against all candidate incarnations.
func (h history) add(id int, b parquet.Row, row int, at int64) int {
	if b[5].Boolean() {
		return 0
	}
	win := int(b[0].Int32())
	birth, death := timestamp(b[3]), timestamp(b[4])
	duct := b[2].String()
	a := h[id]
	fresh := len(a) == 0 || duct == "Created" || duct == "Transient"
	if !fresh {
		p := a[len(a)-1]
		fresh = p.closed || birth >= 0 && p.birth >= 0 && birth != p.birth || (birth < 0 || p.birth < 0) && win > p.window+1
	}
	if fresh {
		start := birth
		if start < 0 {
			start = at
		}
		a = append(a, span{first: start, birth: birth, row: row})
		h[id] = a
	}
	p := &a[len(a)-1]
	p.window, p.last = win, at
	p.closed = death >= 0 || duct == "Deleted" || duct == "Transient"
	if death >= 0 {
		p.last = death
	}
	return len(a)
}
func (h history) resolve(id int, at int64) int {
	if id == -1 {
		return 0
	}
	gen := 0
	for i, p := range h[id] {
		if p.first <= at && at <= p.last {
			if gen != 0 {
				return 0
			}
			gen = i + 1
		}
	}
	return gen
}
func (h history) generation(id, row int) int {
	spans := h[id]
	return sort.Search(len(spans), func(i int) bool { return spans[i].row > row })
}

func raw(key string, v parquet.Value) any {
	if v.IsNull() {
		return nil
	}
	switch v.Kind() {
	case parquet.Int32:
		if key == "issuer" || key == "worldTime" {
			return v.Uint32()
		}
		return int(v.Int32())
	case parquet.Float:
		if f := v.Float(); f >= -math.MaxFloat32 && f <= math.MaxFloat32 {
			return f
		}
	case parquet.Boolean:
		return v.Boolean()
	case parquet.ByteArray:
		return v.String()
	}
	return nil
}
func record(src *sage.Source, h history, r *rows, b parquet.Row, at int64, win, order int) observation.Record {
	out := observation.Record{Manifest: src.Digest, Source: r.table, AtMS: at, Window: win, Order: order, Row: r.row, Values: make(map[string]any, len(r.names))}
	ref := func(key string, v parquet.Value) {
		if !v.IsNull() {
			id := int(v.Int32())
			out.Objects = append(out.Objects, observation.Reference{ID: id, Field: key, Generation: h.resolve(id, at)})
		}
	}
	for i, key := range r.names {
		if i >= r.scalar {
			out.Values[key] = nil
			continue
		}
		out.Values[key] = raw(key, b[i])
		if key == "subjectEntity" || key == "objectEntity" {
			ref(key, b[i])
		}
	}
	for _, v := range b[r.scalar:] {
		l := r.lists[v.Column()]
		switch {
		case v.DefinitionLevel() < l.empty:
			continue
		case v.DefinitionLevel() == l.empty:
			out.Values[l.name] = []any{}
		default:
			a, _ := out.Values[l.name].([]any)
			out.Values[l.name] = append(a, raw(l.name, v))
			if l.name == "unitIds.list.element" || l.name == "targetIds.list.element" {
				ref(l.name, v)
			}
		}
	}
	return out
}

func compareEvent(a, b Event) int {
	return cmp.Or(cmp.Compare(a.AtMS, b.AtMS), cmp.Compare(a.Source, b.Source), cmp.Compare(a.Row, b.Row), cmp.Compare(a.Kind, b.Kind))
}

func index(ctx context.Context, src *sage.Source, clock []int64) (history, []Event, error) {
	h := history{}
	var all []Event
	err := scan(ctx, src, "entities", entityKey, func(r *rows, b parquet.Row) error {
		win, id := int(b[0].Int32()), int(b[1].Int32())
		gen := h.add(id, b, r.row, clock[win])
		if gen == 0 {
			return nil
		}
		// A transient gives two independent timestamped facts. No disclosure of
		// its death or final state in the creation projection.
		add := func(kind, key string, v parquet.Value) {
			if v.IsNull() {
				return
			}
			at := timestamp(v)
			rec := observation.Record{Manifest: src.Digest, Source: "entities", AtMS: at, Window: win, Row: r.row,
				Objects: []observation.Reference{{Field: "id", ID: id, Generation: gen}}, Values: map[string]any{"id": id, key: v.Uint32()}}
			all = append(all, Event{at, "entities", r.row, kind, rec})
		}
		switch b[2].String() {
		case "Created", "Transient":
			add("created", "sage:creationTime", b[3])
		}
		switch b[2].String() {
		case "Deleted", "Transient":
			add("deleted", "sage:deletionTime", b[4])
		}
		if len(all) > 1_000_000 {
			return errLimit
		}
		return nil
	})
	if err != nil {
		return nil, nil, err
	}
	for _, track := range []struct{ name, fields string }{{"commands", commands}, {"events", events}} {
		previous, order := int64(-1), 0
		err = scan(ctx, src, track.name, track.fields, func(r *rows, b parquet.Row) error {
			if len(all) >= 1_000_000 {
				return errLimit
			}
			at := timestamp(b[0])
			win, _ := slices.BinarySearch(clock, at)
			if win == len(clock) {
				win = -1
			}
			if previous != at {
				previous, order = at, 0
			}
			order++
			rec := record(src, h, r, b, at, win, order)
			all = append(all, Event{at, r.table, r.row, b[1].String(), rec})
			return nil
		})
		if err != nil {
			return nil, nil, err
		}
	}
	slices.SortFunc(all, compareEvent)
	order := 0
	for i := range all {
		if all[i].Source != "entities" {
			continue
		}
		if i == 0 || all[i-1].AtMS != all[i].AtMS || all[i-1].Source != "entities" {
			order = 0
		}
		order++
		all[i].Record.Order = order
	}
	return h, all, ctx.Err()
}
