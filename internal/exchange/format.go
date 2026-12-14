// Package exchange implements the language-neutral, streaming v1 fact file.
// Domain models, SQLite payloads and parser-specific structs are never serialized directly.
package exchange

import (
	"bufio"
	"bytes"
	"compress/gzip"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

const Version = "aoe2-academy/facts/1"
const maxLine = 8 << 20
const maxSize = 512 << 20

type header struct {
	Format string           `json:"format"`
	Match  string           `json:"source_sha256"`
	Source string           `json:"source_kind"`
	Parser string           `json:"parser"`
	End    int64            `json:"command_end_ms"`
	Rows   map[string]int64 `json:"source_rows"`
	Gaps   []string         `json:"limitations"`
}
type site struct {
	ID     int      `json:"id"`
	Master int      `json:"type"`
	Row    int      `json:"row"`
	X      *float32 `json:"x"`
	Y      *float32 `json:"y"`
	Task   int      `json:"task"`
	Work   *float32 `json:"work"`
}
type frame struct {
	Window     *int        `json:"window"`
	Side       int         `json:"side"`
	Age        *float32    `json:"age"`
	Population *float32    `json:"population"`
	MaxPop     *float32    `json:"max_pop_raw"`
	Civilian   *float32    `json:"civilian"`
	Military   *float32    `json:"military"`
	Food       *float32    `json:"food"`
	Wood       *float32    `json:"wood"`
	Gold       *float32    `json:"gold"`
	Stone      *float32    `json:"stone"`
	Sites      []site      `json:"sites,omitempty"`
	Combat     map[int]int `json:"combat_entities,omitempty"`
}
type event struct {
	At         *int64   `json:"at_ms"`
	Source     string   `json:"track"`
	Row        int      `json:"row"`
	Kind       string   `json:"kind"`
	Tag        string   `json:"tag,omitempty"`
	Side       int      `json:"side"`
	Entity     int      `json:"entity"`
	Object     int      `json:"object"`
	Tech       int      `json:"tech"`
	Units      []int    `json:"units,omitempty"`
	Offset     int      `json:"offset,omitempty"`
	Length     int      `json:"length,omitempty"`
	BuildingID *uint32  `json:"building_type,omitempty"`
	X          *float32 `json:"x"`
	Y          *float32 `json:"y"`
}
type life struct {
	ID      int   `json:"id"`
	Side    int   `json:"side"`
	Row     int   `json:"row"`
	Created int64 `json:"created_ms"`
	Deleted int64 `json:"deleted_ms"`
}

type record struct {
	Header *header `json:"header,omitempty"`
	Clock  *int64  `json:"clock_ms,omitempty"`
	Frame  *frame  `json:"frame,omitempty"`
	Event  *event  `json:"event,omitempty"`
	Life   *life   `json:"transient,omitempty"`
	Digest string  `json:"sha256,omitempty"`
}

func (r record) kind() int {
	k := 0
	for i, present := range []bool{r.Header != nil, r.Clock != nil, r.Frame != nil, r.Event != nil, r.Life != nil, r.Digest != ""} {
		if present {
			if k != 0 {
				return 0
			}
			k = i + 1
		}
	}
	return k
}

func Write(dst io.Writer, x *engine.Facts, parser string) error {
	x, e := x.Ordered()
	if e != nil {
		return e
	}
	if e := validate(x, parser); e != nil {
		return e
	}
	w := bufio.NewWriter(dst)
	sum := sha256.New()
	size := 0
	send := func(r record) error {
		b, e := json.Marshal(r)
		if e != nil {
			return e
		}
		b = append(b, '\n')
		size += len(b)
		if len(b) >= maxLine || size > maxSize {
			return errors.New("fact file limit exceeded")
		}
		if r.Digest == "" {
			sum.Write(b)
		}
		_, e = w.Write(b)
		return e
	}
	if e := send(record{Header: &header{Version, x.ID, x.Source, parser, x.CommandEnd, x.Tracks, x.Gaps}}); e != nil {
		return e
	}
	for _, t := range x.Clock {
		if e := send(record{Clock: &t}); e != nil {
			return e
		}
	}
	for _, v := range x.Frames {
		f := frame{Window: &v.Window, Side: v.Side, Age: v.Age, Population: v.Population, MaxPop: v.MaxPopRaw, Civilian: v.Civilian, Military: v.Military, Food: v.Food, Wood: v.Wood, Gold: v.Gold, Stone: v.Stone, Combat: v.CombatEntities}
		for _, s := range v.Sites {
			f.Sites = append(f.Sites, site(s))
		}
		if e := send(record{Frame: &f}); e != nil {
			return e
		}
	}
	for _, v := range x.Events {
		ev := event{&v.At, v.Source, v.Row, v.Kind, v.Tag, v.Side, v.Entity, v.Object, v.Tech, v.Units, v.ByteOffset, v.ByteLength, v.BuildingID, v.X, v.Y}
		if e := send(record{Event: &ev}); e != nil {
			return e
		}
	}
	for _, v := range x.Transients {
		l := life(v)
		if e := send(record{Life: &l}); e != nil {
			return e
		}
	}
	if e := send(record{Digest: hex.EncodeToString(sum.Sum(nil))}); e != nil {
		return e
	}
	return w.Flush()
}

func Read(src io.Reader) (*engine.Facts, error) {
	buffered := bufio.NewReader(src)
	prefix, err := buffered.Peek(2)
	if err != nil {
		return nil, err
	}
	src = buffered
	if prefix[0] == 0x1f && prefix[1] == 0x8b {
		z, err := gzip.NewReader(buffered)
		if err != nil {
			return nil, err
		}
		defer z.Close()
		src = z
	}
	s := bufio.NewScanner(io.LimitReader(src, maxSize+1))
	s.Buffer(make([]byte, 65536), maxLine)
	sum := sha256.New()
	var x engine.Facts
	var parser string
	stage, size, line := 0, 0, 0
	for s.Scan() {
		line++
		size += len(s.Bytes()) + 1
		if size > maxSize {
			return nil, errors.New("fact file limit exceeded")
		}
		var r record
		dec := json.NewDecoder(bytes.NewReader(s.Bytes()))
		dec.DisallowUnknownFields()
		if err := dec.Decode(&r); err != nil {
			return nil, fmt.Errorf("line %d: %w", line, err)
		}
		k := r.kind()
		if dec.Decode(new(any)) != io.EOF || k == 0 || k < stage || stage == 6 || (k == 1) != (line == 1) {
			return nil, fmt.Errorf("invalid record sequence at line %d", line)
		}
		stage = k
		if k != 6 {
			sum.Write(s.Bytes())
			sum.Write([]byte{'\n'})
		}
		switch k {
		case 1:
			h := r.Header
			if h.Format != Version {
				return nil, fmt.Errorf("unsupported format %q", h.Format)
			}
			parser = h.Parser
			x = engine.Facts{ID: h.Match, Source: h.Source, CommandEnd: h.End, Tracks: h.Rows, Gaps: h.Gaps}
		case 2:
			x.Clock = append(x.Clock, *r.Clock)
		case 3:
			v := r.Frame
			if v.Window == nil || *v.Window < 0 || *v.Window >= len(x.Clock) {
				return nil, fmt.Errorf("invalid window at line %d", line)
			}
			f := engine.Frame{Window: *v.Window, Side: v.Side, At: x.Clock[*v.Window], Age: v.Age, Population: v.Population, MaxPopRaw: v.MaxPop, Civilian: v.Civilian, Military: v.Military, Food: v.Food, Wood: v.Wood, Gold: v.Gold, Stone: v.Stone, CombatEntities: v.Combat}
			for _, b := range v.Sites {
				f.Sites = append(f.Sites, engine.Site(b))
			}
			x.Frames = append(x.Frames, f)
		case 4:
			e := r.Event
			if e.At == nil {
				return nil, fmt.Errorf("missing event time at line %d", line)
			}
			x.Events = append(x.Events, engine.Event{At: *e.At, Source: e.Source, Row: e.Row, Kind: e.Kind, Tag: e.Tag, Side: e.Side, Entity: e.Entity, Object: e.Object, Tech: e.Tech, Units: e.Units, ByteOffset: e.Offset, ByteLength: e.Length, BuildingID: e.BuildingID, X: e.X, Y: e.Y})
		case 5:
			x.Transients = append(x.Transients, engine.Life(*r.Life))
		case 6:
			if r.Digest != hex.EncodeToString(sum.Sum(nil)) {
				return nil, errors.New("fact checksum mismatch")
			}
		}
	}
	if err := s.Err(); err != nil {
		return nil, err
	}
	if stage != 6 {
		return nil, errors.New("missing fact checksum")
	}
	if err := validate(&x, parser); err != nil {
		return nil, err
	}
	return x.Ordered()
}
func validate(x *engine.Facts, parser string) error {
	digest, err := hex.DecodeString(x.ID)
	if err != nil || len(digest) != 32 || parser == "" || x.CommandEnd < 0 {
		return errors.New("invalid source identity or clock")
	}
	if x.Source != "recording" && x.Source != "sage" {
		return errors.New("unsupported source")
	}
	if x.Source == "recording" && (len(x.Clock)+len(x.Frames)+len(x.Transients) > 0 || x.Tracks["events"] != 0 || x.Tracks["players"] != 0 || x.Tracks["entities"] != 0) {
		return errors.New("command source contains state")
	}
	if int64(len(x.Clock)) != x.Tracks["world"] {
		return errors.New("world clock mismatch")
	}
	for _, n := range x.Tracks {
		if n < 0 || n > 100000000 {
			return errors.New("invalid track length")
		}
	}
	seen := map[string]map[int]bool{"events": {}, "commands": {}}
	for _, e := range x.Events {
		rows := seen[e.Source]
		if rows == nil || e.Row <= 0 || int64(e.Row) > x.Tracks[e.Source] || rows[e.Row] || e.At < 0 || e.At > 1<<32-1 || e.Kind == "" || x.Source == "recording" && e.At > x.CommandEnd {
			return errors.New("invalid event locator or time")
		}
		rows[e.Row] = true
	}
	for track, rows := range seen {
		if int64(len(rows)) != x.Tracks[track] {
			return fmt.Errorf("missing %s rows", track)
		}
	}
	for _, l := range x.Transients {
		if l.Row < 1 || int64(l.Row) > x.Tracks["entities"] || l.Created < 0 || l.Deleted < l.Created {
			return errors.New("invalid transient")
		}
	}
	for _, f := range x.Frames {
		if f.Side > 8 {
			return errors.New("invalid side")
		}
		for _, b := range f.Sites {
			if b.Row < 1 || int64(b.Row) > x.Tracks["entities"] {
				return errors.New("invalid site locator")
			}
		}
	}
	return nil
}
