package compat

import (
	"math"
	"reflect"
	"slices"

	"github.com/YJM1024/aoe2-academy/internal/capability"
	"github.com/YJM1024/aoe2-academy/internal/recording"
)

type Difference struct {
	Track     string `json:"track"`
	Field     string `json:"field"`
	Index     int    `json:"index"`
	TimeMS    int64  `json:"time_ms"`
	ByteStart int    `json:"byte_start"`
	ByteEnd   int    `json:"byte_end"`
	Expected  any    `json:"expected"`
	Actual    any    `json:"actual"`
}
type Result struct {
	Status      string             `json:"status"`
	Reference   Reference          `json:"reference"`
	First       *Difference        `json:"first,omitempty"`
	LastEqualMS int64              `json:"last_equal_ms"`
	Omitted     int                `json:"omitted"`
	Extra       int                `json:"extra"`
	MaxError    map[string]float64 `json:"max_error"`
	Tolerance   int                `json:"tolerance"`
	Invalidated []string           `json:"invalidated"`
	Retained    []string           `json:"retained"`
	Scope       string             `json:"scope"`
}

func value[T any](p *T) any {
	if p == nil {
		return nil
	}
	return *p
}

// Compare treats original bytes as expected and the archive as actual.
// A raw offset identifies a packet even when many share a game tick.
func Compare(archive, original Evidence) (Result, error) {
	if archive.ref != nil || original.ref == nil || archive.rec.SourceSHA256 != original.rec.SourceSHA256 {
		return Result{}, ErrIdentity
	}
	if archive.key != original.key {
		return Result{}, capability.ErrMismatch
	}
	for _, e := range []Evidence{archive, original} {
		if _, err := capability.Match(e.Support, e.key); err != nil {
			return Result{}, err
		}
	}
	exp, got := original.rec, archive.rec
	r := Result{Status: "equal", Reference: *original.ref, LastEqualMS: -1, MaxError: map[string]float64{}, Invalidated: []string{}, Retained: []string{},
		Scope: "仅核对原件与归档的指令转录。未知按动作或布局未识别计，另列槽位为零或超出人数的包数。原始槽位不证明玩家身份。地形仅复查解析尺寸。真实引擎行为未核验。"}
	if r.Reference.Method == "de-header/1" {
		r.Scope = "仅核对录像头。该构建和存档码没有指令流参考，时钟和真实引擎行为未核验。"
	}
	invalid := map[string]bool{}
	mark := func(d Difference) {
		if r.First == nil || d.ByteStart < r.First.ByteStart {
			r.First = &d
		}
		r.Status = "different"
		invalid[d.Track] = true
		switch d.Track {
		case "de_header":
			invalid["terrain"] = true
			fallthrough
		case "stream_clock_ms":
			invalid["command_packets"] = true
			fallthrough
		case "command_packets":
			invalid["commands"] = true
			fallthrough
		case "commands":
			invalid["command_target"] = true
		}
	}
	loc := Difference{Index: -1, TimeMS: -1, ByteEnd: exp.HeaderBytes}
	check := func(track, field string, want, have any) {
		if reflect.DeepEqual(want, have) {
			return
		}
		d := loc
		d.Track, d.Field, d.Expected, d.Actual = track, field, want, have
		if want != nil && have != nil {
			w, a := reflect.ValueOf(want), reflect.ValueOf(have)
			t := reflect.TypeOf(float64(0))
			if w.CanConvert(t) && a.CanConvert(t) {
				delta := math.Abs(w.Convert(t).Float() - a.Convert(t).Float())
				r.MaxError[field] = max(r.MaxError[field], delta)
			}
		}
		mark(d)
	}
	check("de_header", "header_bytes", exp.HeaderBytes, got.HeaderBytes)
	check("de_header", "players", exp.Players, got.Players)
	check("de_header", "map_id", exp.MapID, got.MapID)
	check("de_header", "save_version", exp.SaveVersion, got.SaveVersion)
	check("terrain", "initial_map", exp.InitialMap, got.InitialMap)
	// Count missing packet identities independently of their ordinal positions.
	byOffset := make(map[int]int, len(got.Timeline))
	for i, c := range got.Timeline {
		byOffset[c.Offset] = i
	}
	for i, c := range exp.Timeline {
		loc = Difference{Index: i, TimeMS: int64(c.TimeMS), ByteStart: c.Offset, ByteEnd: c.Offset + c.Length}
		j, ok := byOffset[c.Offset]
		if !ok {
			r.Omitted++
			check("command_packets", "missing", c.Offset, nil)
			continue
		}
		delete(byOffset, c.Offset)
		a := got.Timeline[j]
		if i != j && i < len(got.Timeline) {
			check("command_packets", "offset", c.Offset, got.Timeline[i].Offset)
		}
		check("command_packets", "length", c.Length, a.Length)
		check("command_packets", "time_ms", c.TimeMS, a.TimeMS)
		check("command_packets", "code", c.Code, a.Code)
		check("commands", "kind", c.Kind, a.Kind)
		check("commands", "slot", c.Slot, a.Slot)
		check("commands", "building_type_id", value(c.BuildingID), value(a.BuildingID))
		check("commands", "unit_type_id", value(c.UnitID), value(a.UnitID))
		check("commands", "technology_id", value(c.TechID), value(a.TechID))
		if c.Position == nil || a.Position == nil {
			check("command_target", "position", value(c.Position), value(a.Position))
		} else {
			for k, name := range []string{"x", "y"} {
				v, w := c.Position[k], a.Position[k]
				check("command_target", name, v, w)
				if v == w && math.Float32bits(v) != math.Float32bits(w) {
					check("command_target", name+"_bits", math.Float32bits(v), math.Float32bits(w))
				}
			}
		}
	}
	r.Extra = len(got.Timeline) - len(exp.Timeline) + r.Omitted
	if r.Extra > 0 {
		seen := map[int]bool{}
		for i, c := range got.Timeline {
			_, extra := byOffset[c.Offset]
			if extra || seen[c.Offset] {
				loc = Difference{Index: i, TimeMS: int64(c.TimeMS), ByteStart: c.Offset, ByteEnd: c.Offset + c.Length}
				check("command_packets", "extra", nil, c.Offset)
			}
			seen[c.Offset] = true
		}
	}
	end := exp.Gaps[0].End
	loc = Difference{Index: -1, TimeMS: int64(exp.ClockMS), ByteStart: end, ByteEnd: end}
	check("stream_clock_ms", "clock_ms", exp.ClockMS, got.ClockMS)
	check("stream_clock_ms", "syncs", exp.Syncs, got.Syncs)
	check("stream_clock_ms", "checks", exp.ClockChecks, got.ClockChecks)
	check("stream_clock_ms", "min_interval_ms", exp.MinIntervalMS, got.MinIntervalMS)
	check("stream_clock_ms", "max_interval_ms", exp.MaxIntervalMS, got.MaxIntervalMS)
	check("stream_clock_ms", "postgame", exp.Postgame, got.Postgame)
	for i := 0; i < max(len(exp.Gaps), len(got.Gaps)); i++ {
		var x, y *recording.Gap
		if i < len(exp.Gaps) {
			x = &exp.Gaps[i]
		}
		if i < len(got.Gaps) {
			y = &got.Gaps[i]
		}
		if x != nil && y != nil && *x == *y {
			continue
		}
		g := x
		if g == nil || y != nil && y.Start < g.Start {
			g = y
		}
		loc = Difference{Index: i, TimeMS: int64(exp.ClockMS), ByteStart: g.Start, ByteEnd: g.End}
		track := "stream_clock_ms"
		if g.Reason == "unknown_action_or_layout" {
			track = "commands"
		}
		if j, _ := slices.BinarySearchFunc(exp.Timeline, g.Start, func(c recording.Command, n int) int { return c.Offset - n }); j < len(exp.Timeline) {
			loc.TimeMS = int64(exp.Timeline[j].TimeMS)
		}
		check(track, "gap", x, y)
	}
	for _, t := range original.Support.Tracks {
		if invalid[t.Name] {
			r.Invalidated = append(r.Invalidated, t.Name)
		} else if t.Readable {
			r.Retained = append(r.Retained, t.Name)
		}
	}
	if r.First == nil && exp.Syncs > 0 {
		r.LastEqualMS = int64(exp.ClockMS)
	} else if r.First != nil {
		for _, c := range exp.Timeline {
			if c.Offset >= r.First.ByteStart {
				break
			}
			r.LastEqualMS = int64(c.TimeMS)
		}
	}
	return r, nil
}
