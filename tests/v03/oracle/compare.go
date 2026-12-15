// Command oracle compares a sequential SAGEOBS2 read to DuckDB's independent
// projection. Nothing from a package is an input to the reference generator.
package main

import (
	"bufio"
	"bytes"
	"context"
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"hash"
	"io"
	"maps"
	"math"
	"os"
	"path/filepath"
	"reflect"
	"slices"
	"strconv"
	"strings"

	"github.com/YJM1024/aoe2-academy/internal/observation"
	"github.com/YJM1024/aoe2-academy/internal/replaypack"
	"github.com/YJM1024/aoe2-academy/internal/statefeed"
)

type reference struct {
	Clock           []int64
	Tiles           [][4]int
	Players, Events []observation.Record
	Generations     int
	Tracks          map[string]int64
}

type position struct {
	Track       string
	Row, Window int
	TimeMS      int64
}

func (p position) fail(field string, want, got any) {
	// This diagnostic is for the private QA log only.
	_ = json.NewEncoder(os.Stderr).Encode(map[string]any{"firstDifference": p, "field": field, "expected": want, "actual": got, "tolerance": 0})
	os.Exit(1)
}
func check[T comparable](p position, key string, want, got T) {
	if want != got {
		p.fail(key, want, got)
	}
}

func must(err error) {
	if err != nil {
		fmt.Fprintln(os.Stderr, "oracle:", err)
		os.Exit(1)
	}
}

// Rows contain only numeric scalars and schema enum strings, never free text.
// Parsing DuckDB's shortest round-tripping FLOAT literals as float32 also
// distinguishes signed zero. NULL is separate from the integer/float zero.
type table struct {
	position
	scan   *bufio.Scanner
	file   *os.File
	sum    hash.Hash
	fields [34]string
}

func open(dir, name string) *table {
	f, err := os.Open(filepath.Join(dir, name))
	must(err)
	t := &table{file: f, sum: sha256.New(), position: position{Track: name}}
	t.scan = bufio.NewScanner(io.TeeReader(f, t.sum))
	return t
}
func (t *table) next(n int) {
	t.Row++
	if !t.scan.Scan() {
		must(t.scan.Err())
		t.fail("row", "present", "missing in reference")
	}
	line := t.scan.Text()
	for i := 0; i < n; i++ {
		part, rest, ok := strings.Cut(line, "\t")
		if ok != (i < n-1) {
			t.fail("column count", n, i+1)
		}
		t.fields[i], line = part, rest
	}
	t.number(0, "physical row", t.Row)
}
func (t *table) finish() string {
	if t.scan.Scan() {
		t.Row++
		t.fail("row", "present", "missing in package")
	}
	must(t.scan.Err())
	must(t.file.Close())
	return fmt.Sprintf("%x", t.sum.Sum(nil))
}
func (t *table) number(i int, key string, got int) {
	v, err := strconv.Atoi(t.fields[i])
	must(err)
	check(t.position, key, v, got)
}
func (t *table) flag(i int, key string, got bool) {
	v, err := strconv.ParseBool(t.fields[i])
	must(err)
	check(t.position, key, v, got)
}
func optional[T int | int64 | uint32](t *table, i int, key string, got *T) {
	if t.fields[i] == "NULL" || got == nil {
		if t.fields[i] != "NULL" || got != nil {
			t.fail(key, t.fields[i], got)
		}
		return
	}
	t.number(i, key, int(*got))
}
func (t *table) decimal(i int, key string, got *float32) {
	s := t.fields[i]
	if s == "NULL" || s == "nan" || s == "inf" || s == "-inf" {
		if got != nil {
			t.fail(key, nil, got)
		}
		return
	}
	v, err := strconv.ParseFloat(s, 32)
	must(err)
	if got == nil || math.Float32bits(float32(v)) != math.Float32bits(*got) {
		t.fail(key, s, got)
	}
}

func (t *table) entity(e *statefeed.Entity) {
	t.next(34)
	t.number(1, "window", t.Window)
	check(t.position, "row", t.Row, e.Row)
	t.number(2, "id", e.ID)
	check(t.position, "duct", t.fields[3], e.DuctType)
	optional(t, 4, "created", e.CreatedMS)
	optional(t, 5, "deleted", e.DeletedMS)
	t.flag(6, "doppleFlag", e.DoppleFlag)
	gen := 1
	if e.DoppleFlag {
		gen = 0
	}
	check(t.position, "generation", gen, e.Generation)
	t.number(7, "owner", e.OwnerID)
	check(t.position, "model", t.fields[8], e.Model)
	t.number(9, "master", e.MasterID)
	t.number(10, "refMaster", e.RefMasterID)
	t.decimal(11, "worldX", e.X)
	t.decimal(12, "worldY", e.Y)
	t.decimal(13, "worldZ", e.Z)
	optional(t, 14, "state", e.State)
	optional(t, 15, "insideObjId", e.InsideObjID)
	if t.fields[16] == "NULL" || e.Built == nil {
		if t.fields[16] != "NULL" || e.Built != nil {
			t.fail("built", t.fields[16], e.Built)
		}
	} else {
		t.flag(16, "built", *e.Built)
	}
	optional(t, 17, "queue", e.QueueID)
	t.decimal(18, "work", e.WorkDone)
	optional(t, 19, "heldType", e.HeldType)
	t.decimal(20, "heldAmount", e.HeldAmount)
	present := false
	for _, v := range t.fields[21:30] {
		if v != "NULL" {
			present = true
			break
		}
	}
	check(t.position, "action presence", present, e.Action != nil)
	if a := e.Action; a != nil {
		model := t.fields[21]
		if model == "NULL" {
			model = ""
		}
		check(t.position, "action.model", model, a.Model)
		optional(t, 22, "action.type", a.Type)
		optional(t, 23, "action.state", a.State)
		t.decimal(24, "action.start", a.StartTime)
		optional(t, 25, "action.target", a.TargetID)
		t.decimal(26, "action.x", a.TargetX)
		t.decimal(27, "action.y", a.TargetY)
		t.decimal(28, "action.z", a.TargetZ)
		t.decimal(29, "action.timer", a.Timer)
		check(t.position, "action.stop", nil, a.StopTime)
		check(t.position, "action.interrupted", nil, a.Interrupted)
	}
	check(t.position, "lastSeen source slots", "3", t.fields[30])
	check(t.position, "lastSeen length", 3, len(e.LastSeen))
	optional(t, 31, "lastSeen[0]", e.LastSeen[0])
	optional(t, 32, "lastSeen[1]", e.LastSeen[1])
	optional(t, 33, "lastSeen[2]", e.LastSeen[2])
	check(t.position, "facing", nil, e.Facing)
	check(t.position, "seenWindow", 0, e.SeenWindow)
	check(t.position, "lastSeenMS", nil, e.LastSeenMS)
	check(t.position, "remembered", false, e.Remembered)
}

func (t *table) fog(f statefeed.Fog, prev int64) {
	t.next(5)
	check(t.position, "row", t.Row, f.Row)
	t.number(1, "time", int(f.AtMS))
	if f.AtMS <= prev || f.AtMS > t.TimeMS {
		t.fail("enclosing world interval", []int64{prev, t.TimeMS}, f.AtMS)
	}
	t.number(2, "x", f.X)
	t.number(3, "y", f.Y)
	t.number(4, "mask", int(f.Mask))
}

// json.Number keeps signed zero and the int/float distinction of Python's
// serialization. A nested null element is not an empty list or a null list.
func value(p position, k string, want, got any) {
	switch w := want.(type) {
	case json.Number:
		if strings.ContainsAny(string(w), ".eE") {
			v, err := strconv.ParseFloat(string(w), 32)
			must(err)
			a, ok := got.(float32)
			if !ok || math.Float32bits(float32(v)) != math.Float32bits(a) {
				p.fail(k, w, got)
			}
			return
		}
		i, err := w.Int64()
		must(err)
		if k == "issuer" || k == "worldTime" || k == "sage:creationTime" || k == "sage:deletionTime" {
			want = uint32(i)
		} else {
			want = int(i)
		}
	case []any:
		a, ok := got.([]any)
		if !ok || a == nil || len(w) != len(a) {
			p.fail(k, w, got)
		}
		for i, v := range w {
			value(p, fmt.Sprintf("%s[%d]", k, i), v, a[i])
		}
		return
	}
	if !reflect.DeepEqual(want, got) {
		p.fail(k, want, got)
	}
}
func compareRecord(p position, source string, w, a observation.Record) {
	check(p, "source", w.Source, a.Source)
	check(p, "manifest", source, a.Manifest)
	check(p, "row", w.Row, a.Row)
	check(p, "order", w.Order, a.Order)
	check(p, "window", w.Window, a.Window)
	check(p, "time", w.AtMS, a.AtMS)
	if !slices.Equal(w.Objects, a.Objects) {
		p.fail("objects", w.Objects, a.Objects)
	}
	check(p, "field count", len(w.Values), len(a.Values))
	keys := make([]string, 0, len(w.Values))
	for key := range w.Values {
		keys = append(keys, key)
	}
	slices.Sort(keys)
	for _, key := range keys {
		actual, ok := a.Values[key]
		if !ok {
			p.fail(key, "present", "absent")
		}
		value(p, key, w.Values[key], actual)
	}
}

func run(pack, dir, source string) {
	small, err := os.ReadFile(filepath.Join(dir, "small"))
	must(err)
	var ref reference
	dec := json.NewDecoder(bytes.NewReader(small))
	dec.UseNumber()
	dec.DisallowUnknownFields()
	must(dec.Decode(&ref))
	file, err := os.Open(pack)
	must(err)
	defer file.Close()
	info, err := file.Stat()
	must(err)
	ctx := context.Background()
	r, err := replaypack.Open(ctx, file, info.Size())
	must(err)
	m, h := r.Manifest(), r.Header()
	p := position{Track: "map", Window: -1}
	check(p, "origin", "sage", m.Origin)
	check(p, "source", source, m.SourceSHA256)
	check(p, "digest", source, h.Digest)
	check(p, "width", 120, h.Map.Width)
	check(p, "height", 120, h.Map.Height)
	check(p, "terrain count", len(ref.Tiles), len(h.Map.Terrain))
	check(p, "elevation count", len(ref.Tiles), len(h.Map.Elevation))
	for i, v := range ref.Tiles {
		p.Row = i + 1
		j := 120*v[1] + v[0]
		check(p, "terrain", v[2], int(h.Map.Terrain[j]))
		check(p, "elevation", v[3], int(h.Map.Elevation[j]))
	}
	p = position{Track: "world"}
	last := ref.Clock[len(ref.Clock)-1]
	check(p, "frames", len(ref.Clock), h.Map.Frames)
	check(p, "first", ref.Clock[0], h.Map.FirstMS)
	check(p, "last", last, h.Map.LastMS)
	check(p, "end", last, m.LastMS)
	check(p, "start", ref.Clock[0], m.FirstMS)
	check(p, "track count", len(ref.Tracks), len(h.Report.Tracks))
	for _, name := range slices.Sorted(maps.Keys(ref.Tracks)) {
		loc := position{Track: name, Window: -1}
		track, exists := h.Report.Tracks[name]
		check(loc, "track exists", true, exists)
		check(loc, "samples", ref.Tracks[name], track.Samples)
		if ref.Tracks[name] == 0 {
			hasGap := slices.ContainsFunc(h.Report.Gaps, func(g observation.Gap) bool {
				return g.Track == name && g.Reason != ""
			})
			check(loc, "gap", true, hasGap)
		}
	}
	ent, fog := open(dir, "entities"), open(dir, "fow")
	counts := map[string]int{"world": 0, "map": len(ref.Tiles), "players": 0, "events": 0, "commands": 0}
	prev := int64(-1)
	index, life := 0, 0
	must(r.Read(ctx, 0, last, func(f statefeed.Frame) error {
		win := counts["world"]
		p := position{"world", win + 1, win, f.AtMS}
		if win >= len(ref.Clock) {
			p.fail("frame", "absent", "extra")
		}
		check(p, "window", win, f.Window)
		check(p, "clock", ref.Clock[win], f.AtMS)
		counts["world"]++
		ent.TimeMS, ent.Window = f.AtMS, win
		for i := range f.Entities {
			ent.entity(&f.Entities[i])
		}
		fog.TimeMS, fog.Window = f.AtMS, win
		for _, v := range f.Fog {
			fog.fog(v, prev)
		}
		for _, a := range f.Players {
			i := counts["players"]
			loc := position{"players", i + 1, win, f.AtMS}
			if i >= len(ref.Players) {
				loc.fail("player", "absent", "extra")
			}
			check(loc, "enclosing window", ref.Players[i].Window, win)
			compareRecord(loc, source, ref.Players[i], a)
			counts["players"]++
		}
		for _, a := range f.Events {
			if index >= len(ref.Events) {
				p.fail("event", "absent", "extra")
			}
			w := ref.Events[index]
			loc := position{w.Source, w.Row, win, w.AtMS}
			check(loc, "event time", w.AtMS, a.AtMS)
			if w.AtMS <= prev || w.AtMS > f.AtMS {
				loc.fail("event enclosure", []int64{prev, f.AtMS}, w.AtMS)
			}
			check(loc, "event source", w.Source, a.Source)
			check(loc, "event row", w.Row, a.Row)
			kind, _ := w.Values["sage:modelType"].(string)
			if w.Source == "entities" {
				life++
				kind = "deleted"
				if _, ok := w.Values["sage:creationTime"]; ok {
					kind = "created"
				}
			} else {
				counts[w.Source]++
			}
			check(loc, "event kind", kind, a.Kind)
			compareRecord(loc, source, w, a.Record)
			index++
		}
		if index < len(ref.Events) && ref.Events[index].AtMS <= f.AtMS {
			w := ref.Events[index]
			position{w.Source, w.Row, win, w.AtMS}.fail("event", "present", "missing")
		}
		prev = f.AtMS
		return nil
	}))
	check(p, "windows", len(ref.Clock), counts["world"])
	check(p, "players", len(ref.Players), counts["players"])
	check(p, "event count", len(ref.Events), index)
	counts["entities"], counts["fow"] = ent.Row, fog.Row
	hashes := map[string]string{"entities": ent.finish(), "fow": fog.finish(), "small": fmt.Sprintf("%x", sha256.Sum256(small))}
	must(json.NewEncoder(os.Stdout).Encode(map[string]any{
		"rows": counts, "tracks": ref.Tracks, "reference_sha256": hashes,
		"source": source, "root": m.RootSHA256,
		"lifecycles": life, "generations": ref.Generations,
		"merged_events": index, "first_ms": ref.Clock[0],
		"last_ms": last, "first_difference": nil,
	}))
}
func main() {
	if len(os.Args) != 4 {
		fmt.Fprintln(os.Stderr, "usage: compare PACK REFERENCE SOURCE")
		os.Exit(1)
	}
	run(os.Args[1], os.Args[2], os.Args[3])
}
