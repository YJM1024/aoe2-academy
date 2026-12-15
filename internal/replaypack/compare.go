package replaypack

import (
	"context"
	"fmt"
	"math"
	"reflect"
	"slices"
	"strconv"

	"github.com/YJM1024/aoe2-academy/internal/observation"
	"github.com/YJM1024/aoe2-academy/internal/sage"
	"github.com/YJM1024/aoe2-academy/internal/statefeed"
)

type Difference struct {
	Window        int     `json:"window"`
	LastMatchMS   int64   `json:"last_match_ms"`
	AtMS          int64   `json:"at_ms"`
	Track         string  `json:"track"`
	Row           int     `json:"row"`
	Field         string  `json:"field"`
	Expected      string  `json:"expected"`
	Actual        string  `json:"actual"`
	Tolerance     float64 `json:"tolerance"`
	Missing       int     `json:"missing"`
	Extra         int     `json:"extra"`
	MaxError      float64 `json:"max_error"`
	MaxErrorField string  `json:"max_error_field,omitempty"`
}
type point struct {
	at     int64
	window int
	track  string
	row    int
}
type comparison struct {
	first *Difference
	last  int64
}

func (c *comparison) note(p point, field, expected, actual string, delta float64) {
	if c.first == nil {
		c.first = &Difference{LastMatchMS: c.last, AtMS: p.at}
	}
	d := c.first
	if d.Field == "" || p.at < d.AtMS {
		d.Window, d.AtMS, d.Track, d.Row = p.window, p.at, p.track, p.row
		d.Field, d.Expected, d.Actual = field, expected, actual
	}
	if delta > d.MaxError {
		d.MaxError = delta
		d.MaxErrorField = p.track + "." + field
	}
}
func (c *comparison) absent(p point, extra bool) {
	if extra {
		c.note(p, "record", "missing", "present", 0)
		c.first.Extra++
	} else {
		c.note(p, "record", "present", "missing", 0)
		c.first.Missing++
	}
}
func observed(v reflect.Value) string {
	if !v.IsValid() {
		return "missing"
	}
	switch v.Kind() {
	case reflect.Pointer, reflect.Interface, reflect.Slice, reflect.Map:
		if v.IsNil() {
			return "null"
		}
		if v.Kind() == reflect.Map || v.Kind() == reflect.Slice {
			return "length=" + strconv.Itoa(v.Len())
		}
		return observed(v.Elem())
	}
	return fmt.Sprint(v.Interface())
}
func numeric(v reflect.Value) (float64, bool) {
	switch v.Kind() {
	case reflect.Int, reflect.Int32, reflect.Int64:
		return float64(v.Int()), true
	case reflect.Uint16, reflect.Uint32:
		return float64(v.Uint()), true
	case reflect.Float32:
		return v.Float(), true
	}
	return 0, false
}

// Inspect only mismatching frames in detail. Compare original typed fields,
// including nested lists. Keep the first discrepancy and scan to the end
// for omitted records and maximum numeric error, with its field and units.
func (c *comparison) fields(p point, path string, a, b reflect.Value) {
	if !a.IsValid() || !b.IsValid() || a.Type() != b.Type() {
		c.note(p, path, observed(a), observed(b), 0)
		return
	}
	switch a.Kind() {
	case reflect.Pointer, reflect.Interface, reflect.Slice, reflect.Map:
		if a.IsNil() || b.IsNil() {
			if a.IsNil() != b.IsNil() {
				c.note(p, path, observed(a), observed(b), 0)
			}
			return
		}
	}
	switch a.Kind() {
	case reflect.Pointer, reflect.Interface:
		c.fields(p, path, a.Elem(), b.Elem())
	case reflect.Struct:
		for i := 0; i < a.NumField(); i++ {
			key := a.Type().Field(i).Name
			if path != "" {
				key = path + "." + key
			}
			c.fields(p, key, a.Field(i), b.Field(i))
		}
	case reflect.Slice:
		if a.Len() != b.Len() {
			c.note(p, path, observed(a), observed(b), 0)
		}
		for i := 0; i < min(a.Len(), b.Len()); i++ {
			c.fields(p, fmt.Sprintf("%s[%d]", path, i), a.Index(i), b.Index(i))
		}
	case reflect.Map:
		keys := make([]string, 0, a.Len()+b.Len())
		for _, v := range []reflect.Value{a, b} {
			for _, k := range v.MapKeys() {
				keys = append(keys, k.String())
			}
		}
		slices.Sort(keys)
		for _, key := range slices.Compact(keys) {
			k := reflect.ValueOf(key)
			c.fields(p, path+"."+key, a.MapIndex(k), b.MapIndex(k))
		}
	default:
		if a.Equal(b) && (a.Kind() != reflect.Float32 || math.Signbit(a.Float()) == math.Signbit(b.Float())) {
			return
		}
		x, _ := numeric(a)
		y, _ := numeric(b)
		c.note(p, path, observed(a), observed(b), math.Abs(x-y))
	}
}

type rowKey struct {
	source string
	row    int
	kind   string
}

func compareRows[T any](c *comparison, window int, a, b []T, identity func(T) (rowKey, int64)) {
	ids := make(map[rowKey][]int, len(b))
	used := make([]bool, len(b))
	for i, v := range b {
		k, _ := identity(v)
		ids[k] = append(ids[k], i)
	}
	last := -1
	for _, v := range a {
		k, at := identity(v)
		p := point{at, window, k.source, k.row}
		matches := ids[k]
		if len(matches) == 0 {
			c.absent(p, false)
			continue
		}
		j := matches[0]
		ids[k] = matches[1:]
		used[j] = true
		if j < last {
			c.note(p, "order", "source order", "reordered", 0)
		}
		last = j
		c.fields(p, "", reflect.ValueOf(v), reflect.ValueOf(b[j]))
	}
	for i, v := range b {
		k, at := identity(v)
		if !used[i] {
			c.absent(point{at, window, k.source, k.row}, true)
		}
	}
}
func (c *comparison) frame(a, b statefeed.Frame) {
	path := statefeed.FirstDifference(a, b)
	if path == "" {
		c.last = a.AtMS
		return
	}
	p := point{a.AtMS, a.Window, "world", a.Window + 1}
	if a.Window != b.Window {
		c.note(p, "Window", fmt.Sprint(a.Window), fmt.Sprint(b.Window), 0)
	}
	if a.AtMS != b.AtMS {
		c.note(p, "AtMS", fmt.Sprint(a.AtMS), fmt.Sprint(b.AtMS), math.Abs(float64(a.AtMS-b.AtMS)))
	}
	compareRows(c, a.Window, a.Events, b.Events, func(v statefeed.Event) (rowKey, int64) {
		kind := ""
		if v.Source == "entities" {
			kind = v.Kind
		}
		return rowKey{v.Source, v.Row, kind}, v.AtMS
	})
	compareRows(c, a.Window, a.Fog, b.Fog, func(v statefeed.Fog) (rowKey, int64) { return rowKey{"fow", v.Row, ""}, v.AtMS })
	compareRows(c, a.Window, a.Players, b.Players, func(v observation.Record) (rowKey, int64) { return rowKey{"players", v.Row, ""}, v.AtMS })
	compareRows(c, a.Window, a.Entities, b.Entities, func(v statefeed.Entity) (rowKey, int64) { return rowKey{"entities", v.Row, ""}, a.AtMS })
	if c.first == nil {
		c.note(p, path, "source container", "different container", 0)
	}
	for _, e := range a.Events {
		if e.AtMS < c.first.AtMS {
			c.first.LastMatchMS = max(c.first.LastMatchMS, e.AtMS)
		}
	}
	for _, v := range a.Fog {
		if v.AtMS < c.first.AtMS {
			c.first.LastMatchMS = max(c.first.LastMatchMS, v.AtMS)
		}
	}
}

// Compare is a transcription check against a fresh stream of the same
// source, not an independent engine claim.
func (r *Reader) Compare(ctx context.Context, src *sage.Source) (*Difference, error) {
	if src == nil || src.Digest != r.m.SourceSHA256 || r.m.Origin != originSage {
		return nil, ErrIdentity
	}
	q := r.begin(ctx, false, false)
	c := comparison{last: -1}
	block, row := 0, 0
	err := statefeed.Stream(ctx, src, func(h statefeed.Header) error {
		if !reflect.DeepEqual(h, r.header) {
			c.fields(point{-1, -1, "header", 0}, "header", reflect.ValueOf(h), reflect.ValueOf(r.header))
		}
		return nil
	}, func(want statefeed.Frame) error {
		if block >= len(r.m.Blocks) {
			c.absent(point{want.AtMS, want.Window, "world", want.Window + 1}, false)
			return nil
		}
		part, e := r.block(ctx, block, q)
		if e != nil {
			return e
		}
		v := part.frames[row]
		got := v.materialize()
		got.Events = v.Events
		c.frame(want, got)
		row++
		if row == len(part.frames) {
			block++
			row = 0
		}
		return nil
	})
	if err != nil {
		return nil, err
	}
	for ; block < len(r.m.Blocks); block++ {
		part, err := r.block(ctx, block, q)
		if err != nil {
			return nil, err
		}
		for _, f := range part.frames[row:] {
			c.absent(point{f.AtMS, f.Window, "world", f.Window + 1}, true)
		}
		row = 0
	}
	return c.first, r.check(ctx, q)
}
