package replaypack

import (
	"bytes"
	"encoding/binary"
	"math"
	"slices"
	"sort"
	"unicode/utf8"

	"github.com/YJM1024/aoe2-academy/internal/observation"
	"github.com/YJM1024/aoe2-academy/internal/statefeed"
)

// All integer fields are little endian. Nullable scalar tags and IEEE bits
// preserve missing vs zero, negative zero, and null list elements.
type encoder []byte

func (e *encoder) u(n uint32) { *e = binary.LittleEndian.AppendUint32(*e, n) }
func (e *encoder) i(n int)    { e.u(uint32(n)) }
func (e *encoder) l(n int64)  { *e = binary.LittleEndian.AppendUint64(*e, uint64(n)) }
func (e *encoder) b(ok bool) {
	if ok {
		*e = append(*e, 1)
	} else {
		*e = append(*e, 0)
	}
}
func (e *encoder) s(v string) { e.i(len(v)); *e = append(*e, v...) }
func (e *encoder) optInt(v *int) {
	e.b(v != nil)
	if v != nil {
		e.i(*v)
	}
}
func (e *encoder) optTime(v *int64) {
	e.b(v != nil)
	if v != nil {
		e.l(*v)
	}
}
func (e *encoder) optFloat(v *float32) {
	e.b(v != nil)
	if v != nil {
		e.u(math.Float32bits(*v))
	}
}
func (e *encoder) optBool(v *bool) {
	e.b(v != nil)
	if v != nil {
		e.b(*v)
	}
}
func (e *encoder) count(n int, isNil bool) {
	if isNil {
		n = -1
	}
	e.i(n)
}
func (e *encoder) entity(v statefeed.Entity) {
	e.i(v.ID)
	e.i(v.Generation)
	e.i(v.OwnerID)
	e.i(v.MasterID)
	e.i(v.RefMasterID)
	e.s(v.Model)
	e.s(v.DuctType)
	e.b(v.DoppleFlag)
	e.optTime(v.CreatedMS)
	e.optTime(v.DeletedMS)
	e.optFloat(v.X)
	e.optFloat(v.Y)
	e.optFloat(v.Z)
	e.optFloat(v.Facing)
	e.optInt(v.State)
	e.optInt(v.InsideObjID)
	e.optBool(v.Built)
	e.optInt(v.QueueID)
	e.optFloat(v.WorkDone)
	e.optInt(v.HeldType)
	e.optFloat(v.HeldAmount)
	e.b(v.Action != nil)
	if a := v.Action; a != nil {
		e.s(a.Model)
		e.optInt(a.Type)
		e.optInt(a.State)
		e.optFloat(a.StartTime)
		e.optFloat(a.StopTime)
		e.optBool(a.Interrupted)
		e.optInt(a.TargetID)
		e.optFloat(a.TargetX)
		e.optFloat(a.TargetY)
		e.optFloat(a.TargetZ)
		e.optFloat(a.Timer)
	}
	e.count(len(v.LastSeen), v.LastSeen == nil)
	for _, x := range v.LastSeen {
		e.b(x != nil)
		if x != nil {
			e.u(*x)
		}
	}
	e.optTime(v.LastSeenMS)
	e.i(v.SeenWindow)
	e.b(v.Remembered)
}
func (e *encoder) value(v any) error {
	switch x := v.(type) {
	case nil:
		*e = append(*e, 0)
	case int:
		*e = append(*e, 1)
		e.l(int64(x))
	case uint32:
		*e = append(*e, 2)
		e.u(x)
	case string:
		*e = append(*e, 3)
		e.s(x)
	case bool:
		*e = append(*e, 4)
		e.b(x)
	case float32:
		*e = append(*e, 5)
		e.u(math.Float32bits(x))
	case []any:
		*e = append(*e, 6)
		e.count(len(x), x == nil)
		for _, item := range x {
			if err := e.value(item); err != nil {
				return err
			}
		}
	default:
		return ErrInvalid
	}
	return nil
}
func (e *encoder) record(v observation.Record) error {
	e.s(v.Manifest)
	e.s(v.Source)
	e.i(v.Row)
	e.i(v.Window)
	e.l(v.AtMS)
	e.i(v.Order)
	e.count(len(v.Objects), v.Objects == nil)
	for _, r := range v.Objects {
		e.s(r.Field)
		e.i(r.ID)
		e.i(r.Generation)
	}
	e.count(len(v.Values), v.Values == nil)
	keys := make([]string, 0, len(v.Values))
	for k := range v.Values {
		keys = append(keys, k)
	}
	sort.Strings(keys)
	for _, k := range keys {
		e.s(k)
		if err := e.value(v.Values[k]); err != nil {
			return err
		}
	}
	return nil
}

type reference struct {
	index int
	data  []byte
}

func encodeFrame(raw *bytes.Buffer, f statefeed.Frame, previous map[int]reference) (map[int]reference, error) {
	if len(f.Entities) > 131072 || len(f.Fog) > 1000000 || len(f.Events) > 65536 || len(f.Players) > 4096 {
		return nil, ErrInvalid
	}
	e := make(encoder, 0, 20*len(f.Fog)+128*len(f.Entities))
	e.l(f.AtMS)
	e.i(f.Window)
	e.count(len(f.Players), f.Players == nil)
	for _, p := range f.Players {
		if err := e.record(p); err != nil {
			return nil, err
		}
	}
	e.count(len(f.Events), f.Events == nil)
	for _, v := range f.Events {
		e.l(v.AtMS)
		e.s(v.Source)
		e.i(v.Row)
		e.s(v.Kind)
		if err := e.record(v.Record); err != nil {
			return nil, err
		}
	}
	// FOW is often much denser than all other tracks. Preserve the actual
	// row order and redundant cells, compressing each column together.
	e.count(len(f.Fog), f.Fog == nil)
	for _, v := range f.Fog {
		e.u(uint32(v.AtMS))
	}
	for i, v := range f.Fog {
		e.i(v.Row - i)
	}
	for _, v := range f.Fog {
		e.i(v.X)
	}
	for _, v := range f.Fog {
		e.i(v.Y)
	}
	for _, v := range f.Fog {
		e.u(v.Mask)
	}
	e.count(len(f.Entities), f.Entities == nil)
	next := make(map[int]reference, len(f.Entities))
	var tmp encoder
	for i, v := range f.Entities {
		e.i(v.Row - i)
		tmp = tmp[:0]
		tmp.entity(v)
		// ID is only a lookup hint. Reuse requires byte identity, including
		// generation, visibility, orientation, action context and presence bits.
		if old, ok := previous[v.ID]; ok && bytes.Equal(tmp, old.data) {
			e.i(old.index)
			next[v.ID] = reference{i, old.data}
		} else {
			e.i(-len(tmp))
			e = append(e, tmp...)
			next[v.ID] = reference{i, e[len(e)-len(tmp):]}
		}
	}
	if raw.Len()+len(e) > maxRaw {
		return nil, ErrInvalid
	}
	raw.Write(e)
	return next, nil
}

type decoder struct {
	p   []byte
	bad bool
}

func (d *decoder) take(n int) []byte {
	if n < 0 || n > len(d.p) {
		d.bad = true
		return nil
	}
	out := d.p[:n:n]
	d.p = d.p[n:]
	return out
}
func (d *decoder) byte() byte {
	if len(d.p) == 0 {
		d.bad = true
		return 0
	}
	x := d.p[0]
	d.p = d.p[1:]
	return x
}
func (d *decoder) b() bool {
	x := d.byte()
	if x > 1 {
		d.bad = true
	}
	return x == 1
}
func (d *decoder) u() uint32 {
	if len(d.p) < 4 {
		d.bad = true
		return 0
	}
	x := binary.LittleEndian.Uint32(d.p)
	d.p = d.p[4:]
	return x
}
func (d *decoder) i() int { return int(int32(d.u())) }
func (d *decoder) l() int64 {
	if len(d.p) < 8 {
		d.bad = true
		return 0
	}
	return int64(binary.LittleEndian.Uint64(d.take(8)))
}
func (d *decoder) s() string {
	n := d.i()
	if n < 0 || n > 65536 {
		d.bad = true
		return ""
	}
	v := d.take(n)
	if !utf8.Valid(v) {
		d.bad = true
	}
	return string(v)
}
func (d *decoder) float() float32 {
	v := math.Float32frombits(d.u())
	if !(v >= -math.MaxFloat32 && v <= math.MaxFloat32) {
		d.bad = true
	}
	return v
}
func (d *decoder) optFloat() *float32 {
	if !d.b() {
		return nil
	}
	v := d.float()
	return &v
}
func (d *decoder) optTime() *int64 {
	if !d.b() {
		return nil
	}
	v := d.l()
	return &v
}
func (d *decoder) optInt() *int {
	if !d.b() {
		return nil
	}
	v := d.i()
	return &v
}
func (d *decoder) optBool() *bool {
	if !d.b() {
		return nil
	}
	v := d.b()
	return &v
}
func (d *decoder) count(limit, minBytes int) int {
	n := d.i()
	if d.bad || n < -1 || n > limit || n > len(d.p)/minBytes {
		d.bad = true
		return -1
	}
	return n
}
func (d *decoder) entity() statefeed.Entity {
	v := statefeed.Entity{ID: d.i(), Generation: d.i(), OwnerID: d.i(), MasterID: d.i(), RefMasterID: d.i(), Model: d.s(), DuctType: d.s(), DoppleFlag: d.b(),
		CreatedMS: d.optTime(), DeletedMS: d.optTime(), X: d.optFloat(), Y: d.optFloat(), Z: d.optFloat(), Facing: d.optFloat(), State: d.optInt(),
		InsideObjID: d.optInt(), Built: d.optBool(), QueueID: d.optInt(), WorkDone: d.optFloat(), HeldType: d.optInt(), HeldAmount: d.optFloat()}
	if d.b() {
		v.Action = &statefeed.Action{Model: d.s(), Type: d.optInt(), State: d.optInt(), StartTime: d.optFloat(), StopTime: d.optFloat(), Interrupted: d.optBool(),
			TargetID: d.optInt(), TargetX: d.optFloat(), TargetY: d.optFloat(), TargetZ: d.optFloat(), Timer: d.optFloat()}
	}
	if n := d.count(64, 1); n >= 0 {
		v.LastSeen = make([]*uint32, n)
		for i := range n {
			if d.b() {
				x := d.u()
				v.LastSeen[i] = &x
			}
		}
	}
	v.LastSeenMS = d.optTime()
	v.SeenWindow = d.i()
	v.Remembered = d.b()
	return v
}
func (d *decoder) value(list bool) any {
	switch d.byte() {
	case 0:
		return nil
	case 1:
		return int(d.l())
	case 2:
		return d.u()
	case 3:
		return d.s()
	case 4:
		return d.b()
	case 5:
		return d.float()
	case 6:
		if !list {
			d.bad = true
			return nil
		}
		n := d.count(131072, 1)
		if n < 0 {
			return []any(nil)
		}
		a := make([]any, n)
		for i := range a {
			a[i] = d.value(false)
		}
		return a
	}
	d.bad = true
	return nil
}
func (d *decoder) record() observation.Record {
	v := observation.Record{Manifest: d.s(), Source: d.s(), Row: d.i(), Window: d.i(), AtMS: d.l(), Order: d.i()}
	if n := d.count(131072, 12); n >= 0 {
		v.Objects = make([]observation.Reference, n)
		for i := range n {
			v.Objects[i] = observation.Reference{Field: d.s(), ID: d.i(), Generation: d.i()}
		}
	}
	if n := d.count(256, 5); n >= 0 {
		v.Values = make(map[string]any, n)
		last := ""
		for range n {
			k := d.s()
			if k <= last {
				d.bad = true
				break
			}
			last = k
			v.Values[k] = d.value(true)
		}
	}
	return v
}
func copyRecord(r observation.Record) observation.Record {
	r.Objects = slices.Clone(r.Objects)
	if r.Values != nil {
		m := make(map[string]any, len(r.Values))
		for key, v := range r.Values {
			if xs, ok := v.([]any); ok {
				v = slices.Clone(xs)
			}
			m[key] = v
		}
		r.Values = m
	}
	return r
}
