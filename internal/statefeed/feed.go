package statefeed

import (
	"context"
	"errors"
	"math"
	"sort"

	"github.com/YJM1024/aoe2-academy/internal/playback"
	"github.com/YJM1024/aoe2-academy/internal/sage"
	"github.com/parquet-go/parquet-go"
)

func readMap(ctx context.Context, src *sage.Source, clock []int64) (playback.Info, error) {
	m := playback.Info{Frames: len(clock), FirstMS: clock[0], LastMS: clock[len(clock)-1]}
	type tile struct{ x, y, terrain, elevation uint16 }
	var tiles []tile
	err := scan(ctx, src, "map", "x y terrainType elevationLevel", func(r *rows, b parquet.Row) error {
		x, y := int(b[0].Int32()), int(b[1].Int32())
		if x < 0 || y < 0 || x >= 4096 || y >= 4096 || b[2].Uint32() > 65535 || b[3].Uint32() > 65535 {
			return r.invalid()
		}
		m.Width, m.Height = max(m.Width, x+1), max(m.Height, y+1)
		tiles = append(tiles, tile{uint16(x), uint16(y), uint16(b[2].Uint32()), uint16(b[3].Uint32())})
		return nil
	})
	if err != nil {
		return m, err
	}
	if len(tiles) == 0 || len(tiles) != m.Width*m.Height {
		return m, errors.New("incomplete map")
	}
	used := make([]bool, len(tiles))
	m.Terrain, m.Elevation = make([]uint16, len(tiles)), make([]uint16, len(tiles))
	for _, t := range tiles {
		i := int(t.y)*m.Width + int(t.x)
		if used[i] {
			return m, errors.New("duplicate map cell")
		}
		used[i], m.Terrain[i], m.Elevation[i] = true, t.terrain, t.elevation
	}
	return m, nil
}

func integer(v parquet.Value) *int {
	if v.IsNull() {
		return nil
	}
	return new(int(v.Int32()))
}
func decimal(v parquet.Value) *float32 {
	if !v.IsNull() && v.Float() >= -math.MaxFloat32 && v.Float() <= math.MaxFloat32 {
		return new(v.Float())
	}
	return nil
}
func flag(v parquet.Value) *bool {
	if v.IsNull() {
		return nil
	}
	return new(v.Boolean())
}
func instant(v parquet.Value) *int64 {
	if v.IsNull() {
		return nil
	}
	return new(timestamp(v))
}
func action(b parquet.Row) *Action {
	for _, v := range b {
		if !v.IsNull() {
			a := &Action{Type: integer(b[1]), State: integer(b[2]), StartTime: decimal(b[3]), StopTime: decimal(b[4]), Interrupted: flag(b[5]), TargetID: integer(b[6]), TargetX: decimal(b[7]), TargetY: decimal(b[8]), TargetZ: decimal(b[9]), Timer: decimal(b[10])}
			if !b[0].IsNull() {
				a.Model = b[0].String()
			}
			return a
		}
	}
	return nil
}

func entity(h history, r *rows, b parquet.Row) (Entity, error) {
	for _, i := range []int{1, 2, 5, 6, 7, 8, 9} {
		if b[i].IsNull() {
			return Entity{}, r.invalid()
		}
	}
	e := Entity{
		Row: r.row, ID: int(b[1].Int32()), DuctType: b[2].String(), CreatedMS: instant(b[3]), DeletedMS: instant(b[4]),
		DoppleFlag: b[5].Boolean(), OwnerID: int(b[6].Int32()), Model: b[7].String(), MasterID: int(b[8].Int32()), RefMasterID: int(b[9].Int32()),
		X: decimal(b[10]), Y: decimal(b[11]), Z: decimal(b[12]), Facing: decimal(b[13]), State: integer(b[14]),
		InsideObjID: integer(b[15]), Built: flag(b[16]), QueueID: integer(b[17]), WorkDone: decimal(b[18]),
		HeldType: integer(b[19]), HeldAmount: decimal(b[20]), Action: action(b[21:32]),
	}
	if !e.DoppleFlag {
		e.Generation = h.generation(e.ID, r.row)
	}
	tail := b[r.scalar:]
	if len(tail) > 0 {
		empty := r.lists[tail[0].Column()].empty
		if tail[0].DefinitionLevel() == empty {
			e.LastSeen = []*uint32{}
		}
		if tail[0].DefinitionLevel() > empty {
			e.LastSeen = make([]*uint32, len(tail))
			for i, v := range tail {
				if !v.IsNull() {
					e.LastSeen[i] = new(v.Uint32())
				}
			}
		}
	}
	return e, nil
}

// Stream takes an immutable, caller-authorized SAGE snapshot. Validation and
// coverage reporting use the D1 decoder before streaming any frames. A caller
// must discard the full output on any error, including cancellation.
func Stream(ctx context.Context, src *sage.Source, begin func(Header) error, emit func(Frame) error) (err error) {
	if err = ctx.Err(); err != nil {
		return err
	}
	if src == nil || src.Files["entities.parquet"] == "" || begin == nil || emit == nil {
		return errors.New("incomplete state source or consumer")
	}
	defer func() {
		if recover() != nil {
			err = errors.New("invalid state projection")
		}
	}()
	report, err := src.Observe(ctx, nil)
	if err != nil {
		return err
	}
	clock := report.Facts.Clock
	report.Facts, report.PlayerRows = nil, nil
	m, err := readMap(ctx, src, clock)
	if err != nil {
		return err
	}
	if err = begin(Header{src.Digest, *report, m}); err != nil {
		return err
	}
	h, ev, err := index(ctx, src, clock)
	if err != nil {
		return err
	}
	er, err := open(src, "entities", entities)
	if err != nil {
		return err
	}
	defer er.close()
	pr, err := open(src, "players", players)
	if err != nil {
		return err
	}
	defer pr.close()
	fr, err := open(src, "fow", "time x y visibilityMask")
	if err != nil {
		return err
	}
	defer fr.close()
	eb, err := er.next(ctx)
	if err != nil {
		return err
	}
	pb, err := pr.next(ctx)
	if err != nil {
		return err
	}
	fb, err := fr.next(ctx)
	if err != nil {
		return err
	}
	// Size the next batch from its predecessor without reusing memory
	// retained by the consumer. Never manufacture empty slices for gaps.
	entityHint := 0
	for win := 0; win <= len(clock); win++ {
		if err = ctx.Err(); err != nil {
			return err
		}
		f := Frame{Window: win}
		if win < len(clock) {
			f.AtMS = clock[win]
		} else {
			if eb != nil || pb != nil {
				return errors.New("unconsumed window rows")
			}
			if len(ev) == 0 && fb == nil {
				break
			}
			f.Window = -1
			if len(ev) > 0 {
				f.AtMS = ev[len(ev)-1].AtMS
			}
		}
		for eb != nil && int(eb[0].Int32()) == win {
			if f.Entities == nil && entityHint > 0 {
				f.Entities = make([]Entity, 0, entityHint)
			}
			if len(f.Entities) >= 131_072 {
				return errLimit
			}
			e, readErr := entity(h, er, eb)
			if readErr != nil {
				return readErr
			}
			f.Entities = append(f.Entities, e)
			if eb, err = er.next(ctx); err != nil {
				return err
			}
		}
		entityHint = min(131_072, len(f.Entities)+64)
		for pb != nil && int(pb[0].Int32()) == win {
			if len(f.Players) >= 4096 {
				return errLimit
			}
			f.Players = append(f.Players, record(src, h, pr, pb, f.AtMS, win, len(f.Players)+1))
			if pb, err = pr.next(ctx); err != nil {
				return err
			}
		}
		for fb != nil && (f.Window < 0 || timestamp(fb[0]) <= f.AtMS) {
			if len(f.Fog) >= 1_000_000 {
				return errLimit
			}
			if f.Fog == nil {
				f.Fog = make([]Fog, 0, min(65536, m.Width*m.Height))
			}
			fog := Fog{timestamp(fb[0]), fr.row, int(fb[1].Int32()), int(fb[2].Int32()), fb[3].Uint32()}
			f.Fog = append(f.Fog, fog)
			f.AtMS = max(f.AtMS, fog.AtMS)
			if fb, err = fr.next(ctx); err != nil {
				return err
			}
		}
		n := sort.Search(len(ev), func(i int) bool { return ev[i].AtMS > f.AtMS })
		if n > 65_536 {
			return errLimit
		}
		if n > 0 {
			f.Events, ev = ev[:n:n], ev[n:]
		}
		if err = ctx.Err(); err != nil {
			return err
		}
		if err = emit(f); err != nil {
			return err
		}
	}
	return ctx.Err()
}
