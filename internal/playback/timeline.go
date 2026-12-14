// Package playback indexes SAGE full-map snapshots for offline review.
// A position is an observation at world.time, never an interpolated position.
package playback

import (
	"errors"
	"fmt"
	"math"
	"slices"
	"sort"

	"github.com/parquet-go/parquet-go"
)

// Info contains raw tile codes at y*Width+x. Use numeric arrays even for
// byte-sized codes so encoding/json does not convert them to base64.
type Info struct {
	Width     int      `json:"width"`
	Height    int      `json:"height"`
	Terrain   []uint16 `json:"terrain"`
	Elevation []uint16 `json:"elevation"`
	FirstMS   int64    `json:"firstMs"`
	LastMS    int64    `json:"lastMs"`
	Frames    int      `json:"frames"`
}

// Entity preserves SAGE's model and both master identifiers. Some local
// masters have negative IDs. Neutral objects (owner 0) include animals.
// A building can have multiple component objects, each with its own ID.
type Entity struct {
	ID          int     `json:"id"`
	MasterID    int     `json:"masterId"`
	RefMasterID int     `json:"refMasterId"`
	OwnerID     int     `json:"ownerId"`
	Model       string  `json:"model"`
	X           float32 `json:"x"`
	Y           float32 `json:"y"`
	State       int     `json:"state"`
}

type Frame struct {
	Window   int      `json:"window"`
	AtMS     int64    `json:"atMs"`
	Entities []Entity `json:"entities"`
}

// Timeline is immutable after Open. Repeated observations (especially
// trees) share storage, but each window explicitly lists its own members.
type Timeline struct {
	info    Info
	clock   []int64
	windows [][]uint32
	objects []Entity
}

func (t *Timeline) Info() Info {
	info := t.info
	info.Terrain = slices.Clone(info.Terrain)
	info.Elevation = slices.Clone(info.Elevation)
	return info
}

// At returns the last observed snapshot at or before ms. Before the first
// observation there is no frame. Seeking never reopens the Parquet files.
func (t *Timeline) At(ms int64) (Frame, bool) {
	i := sort.Search(len(t.clock), func(i int) bool { return t.clock[i] > ms }) - 1
	if i < 0 {
		return Frame{}, false
	}
	f := Frame{Window: i, AtMS: t.clock[i], Entities: make([]Entity, len(t.windows[i]))}
	for j, index := range t.windows[i] {
		f.Entities[j] = t.objects[index]
	}
	return f, true
}

// Open reads only scalar columns in bounded batches. All three tracks are
// required so a missing map or snapshot cannot be confused with empty land.
func Open(dir string) (*Timeline, error) {
	t := new(Timeline)
	if err := t.readMap(dir); err != nil {
		return nil, err
	}
	err := scan(dir, "world", 1_000_000, []column{{"sage:windowId", parquet.Int32}, {"time", parquet.Int32}}, func(r parquet.Row) error {
		if r[0].IsNull() || r[1].IsNull() || int(r[0].Uint32()) != len(t.clock) {
			return errors.New("invalid world window")
		}
		ms := int64(r[1].Uint32())
		if n := len(t.clock); n > 0 && ms <= t.clock[n-1] {
			return errors.New("non-increasing world time")
		}
		t.clock = append(t.clock, ms)
		return nil
	})
	if err != nil {
		return nil, err
	}
	t.info.Frames = len(t.clock)
	t.info.FirstMS = t.clock[0]
	t.info.LastMS = t.clock[len(t.clock)-1]
	t.windows = make([][]uint32, len(t.clock))
	if err := t.readEntities(dir); err != nil {
		return nil, err
	}
	return t, nil
}

func (t *Timeline) readMap(dir string) error {
	type tile struct{ x, y, terrain, height int }
	var tiles []tile
	err := scan(dir, "map", 4096*4096, []column{
		{"x", parquet.Int32}, {"y", parquet.Int32},
		{"terrainType", parquet.Int32}, {"elevationLevel", parquet.Int32},
	}, func(r parquet.Row) error {
		for _, v := range r {
			if v.IsNull() {
				return errors.New("missing tile field")
			}
		}
		p := tile{int(r[0].Int32()), int(r[1].Int32()), int(r[2].Int32()), int(r[3].Int32())}
		if p.x < 0 || p.x >= 4096 || p.y < 0 || p.y >= 4096 || p.terrain < 0 || p.terrain > 255 || p.height < 0 || p.height > 255 {
			return errors.New("invalid tile")
		}
		t.info.Width = max(t.info.Width, p.x+1)
		t.info.Height = max(t.info.Height, p.y+1)
		tiles = append(tiles, p)
		return nil
	})
	if err != nil {
		return err
	}
	if len(tiles) != t.info.Width*t.info.Height {
		return errors.New("incomplete map grid")
	}
	seen := make([]bool, len(tiles))
	t.info.Terrain = make([]uint16, len(tiles))
	t.info.Elevation = make([]uint16, len(tiles))
	for _, p := range tiles {
		i := p.y*t.info.Width + p.x
		if seen[i] {
			return fmt.Errorf("duplicate tile (%d,%d)", p.x, p.y)
		}
		seen[i] = true
		t.info.Terrain[i] = uint16(p.terrain)
		t.info.Elevation[i] = uint16(p.height)
	}
	return nil
}

func (t *Timeline) readEntities(dir string) error {
	fields := []column{
		{"sage:windowId", parquet.Int32}, {"sage:ductType", parquet.ByteArray},
		{"doppleFlag", parquet.Boolean}, {"sage:modelType", parquet.ByteArray},
		{"id", parquet.Int32}, {"masterId", parquet.Int32},
		{"refMasterId", parquet.Int32}, {"ownerId", parquet.Int32},
		{"worldX", parquet.Float}, {"worldY", parquet.Float},
		{"state", parquet.Int32}, {"insideObjId", parquet.Int32},
		{"heldAttributeType", parquet.Int32}, {"heldAttributeAmount", parquet.Float},
	}
	type entry struct {
		window int
		index  uint32
	}
	last := make(map[int]entry)
	prev := -1
	err := scan(dir, "entities", 100_000_000, fields, func(r parquet.Row) error {
		w := int(r[0].Uint32())
		if r[0].IsNull() || w < prev || w >= len(t.clock) {
			return errors.New("invalid entity window")
		}
		prev = w
		switch string(r[1].ByteArray()) {
		case "Created", "Updated":
		default:
			return nil
		}
		// Resource fields are only needed to interpret state 3.
		for _, v := range r[:12] {
			if v.IsNull() {
				return nil
			}
		}
		if r[2].Boolean() || r[11].Int32() != 0 {
			return nil
		}
		var model string
		switch string(r[3].ByteArray()) {
		case "BuildingEntity":
			model = "BuildingEntity"
		case "CombatEntity":
			model = "CombatEntity"
		case "Entity":
			model = "Entity"
		default:
			return nil
		}
		e := Entity{
			ID: int(r[4].Int32()), MasterID: int(r[5].Int32()),
			RefMasterID: int(r[6].Int32()), OwnerID: int(r[7].Int32()),
			Model: model, X: r[8].Float(), Y: r[9].Float(), State: int(r[10].Int32()),
		}
		if e.ID < 0 || e.OwnerID < 0 || e.OwnerID > 8 ||
			!(e.X >= 0 && e.X < float32(t.info.Width) && e.Y >= 0 && e.Y < float32(t.info.Height)) {
			return nil
		}
		switch e.State {
		case 0, 2: // Foundation or active object.
		case 3:
			// Gaia mines and berry bushes start in state 3, as do some
			// wood sources after felling. Keep only observed positive stock
			// of food, wood, stone or gold. Never carry it to another window.
			if e.OwnerID != 0 || e.Model != "Entity" || r[12].IsNull() || r[13].IsNull() {
				return nil
			}
			kind, amount := r[12].Int32(), r[13].Float()
			if kind < 0 || kind > 3 || !(amount > 0 && amount <= math.MaxFloat32) {
				return nil
			}
		default:
			return nil
		}
		old, ok := last[e.ID]
		if ok && old.window == w {
			return fmt.Errorf("duplicate id %d in window %d", e.ID, w)
		}
		index := old.index
		if !ok || t.objects[index] != e {
			index = uint32(len(t.objects))
			t.objects = append(t.objects, e)
		}
		last[e.ID] = entry{w, index}
		t.windows[w] = append(t.windows[w], index)
		return nil
	})
	if err != nil {
		return err
	}
	for w, ids := range t.windows {
		if len(ids) == 0 {
			return fmt.Errorf("no usable entities in window %d", w)
		}
	}
	return nil
}
