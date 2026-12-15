package synctime

import (
	"context"
	"crypto/sha256"
	"encoding/hex"
	"fmt"
	"io"
	"os"

	"github.com/YJM1024/aoe2-academy/internal/sage"
	"github.com/parquet-go/parquet-go"
)

// Keep manifest order identical to ingest. A path or a caller-provided ID
// alone cannot vouch for either of the two table digests.
func verify(ctx context.Context, src *sage.Source, keep string) (*os.File, string, error) {
	var retained *os.File
	var digest string
	success := false
	defer func() {
		if !success && retained != nil {
			retained.Close()
		}
	}()
	h := sha256.New()
	buf := make([]byte, 128<<10)
	left := int64(2 << 30)
	count := 0
	for _, name := range []string{"world.parquet", "players.parquet", "events.parquet", "commands.parquet", "entities.parquet", "map.parquet", "fow.parquet", "research-states.parquet", "masters.parquet", "settings.parquet", "strings.parquet", "descriptor.json"} {
		path, ok := src.Files[name]
		if !ok {
			continue
		}
		count++
		stat, e := os.Lstat(path)
		if e != nil || !stat.Mode().IsRegular() || stat.Size() > left {
			return nil, "", ErrSource
		}
		f, e := os.Open(path)
		if e != nil {
			return nil, "", ErrSource
		}
		if name == keep {
			retained = f
		} else {
			defer f.Close()
		}
		info, e := f.Stat()
		if e != nil || !os.SameFile(info, stat) {
			return nil, "", ErrSource
		}
		sum := sha256.New()
		n := int64(0)
		for {
			if e := ctx.Err(); e != nil {
				return nil, "", e
			}
			size, e := f.Read(buf)
			n += int64(size)
			if n > stat.Size() {
				return nil, "", ErrSource
			}
			sum.Write(buf[:size])
			if e == io.EOF {
				break
			}
			if e != nil || size == 0 {
				return nil, "", ErrSource
			}
		}
		if n != stat.Size() {
			return nil, "", ErrSource
		}
		left -= n
		value := hex.EncodeToString(sum.Sum(nil))
		fmt.Fprintf(h, "%s:%s\n", name, value)
		if name == keep {
			digest = value
		}
	}
	if retained == nil || src.Files["world.parquet"] == "" || count != len(src.Files) || hex.EncodeToString(h.Sum(nil)) != src.Digest {
		return nil, "", ErrSource
	}
	success = true
	return retained, digest, nil
}

const anchorLimit = 65536

func read(ctx context.Context, a, b *sage.Source) (s streams, eventHash, birthHash string, err error) {
	events, eventHash, err := verify(ctx, a, "events.parquet")
	if err != nil {
		return
	}
	defer events.Close()
	births, birthHash, err := verify(ctx, b, "entities.parquet")
	if err != nil {
		return
	}
	defer births.Close()
	s = streams{unit: "game_ms", initial: map[int]point{}, reused: map[int]bool{}, built: map[int]bool{}}
	err = scan(ctx, events, 2_000_000, []string{"worldTime", "subjectEntity", "subjectPlayerId", "sage:modelType", "tag"}, func(i int, r parquet.Row) error {
		if r[3].String() != "lifeCycle" || r[4].String() != "underConstruction" {
			return nil
		}
		if r[0].IsNull() || r[1].IsNull() || r[2].IsNull() || len(s.events) >= anchorLimit {
			return ErrSource
		}
		s.events = append(s.events, point{i, int(r[1].Int32()), int(r[2].Int32()), int64(r[0].Uint32())})
		return nil
	})
	if err != nil {
		return
	}
	// Count all physical object generations, including prior non-buildings.
	type generation struct {
		at     int64
		closed bool
		window int
	}
	seen := map[int]generation{}
	lastWindow := -1
	err = scan(ctx, births, 100_000_000, []string{"sage:creationTime", "id", "ownerId", "sage:modelType", "sage:ductType", "doppleFlag", "sage:windowId", "built"}, func(i int, r parquet.Row) error {
		if r[5].IsNull() || r[6].IsNull() || int(r[6].Int32()) < lastWindow {
			return ErrSource
		}
		lastWindow = int(r[6].Int32())
		if r[5].Boolean() {
			return nil
		}
		if r[1].IsNull() {
			return ErrSource
		}
		id := int(r[1].Int32())
		kind := r[4].String()
		fresh := kind == "Created" || kind == "Transient"
		if !fresh && kind != "Deleted" && kind != "Updated" {
			return ErrSource
		}
		prev, exists := seen[id]
		at := int64(-1)
		if !r[0].IsNull() {
			at = int64(r[0].Uint32())
		}
		if exists && (fresh || prev.closed || prev.at >= 0 && at >= 0 && prev.at != at || (prev.at < 0 || at < 0) && lastWindow > prev.window+1) {
			s.reused[id] = true
		}
		first := !exists
		if first {
			if len(seen) >= 1_000_000 {
				return ErrSource
			}
		}
		seen[id] = generation{at, kind == "Deleted" || kind == "Transient", lastWindow}
		if r[3].String() != "BuildingEntity" || !fresh && (!first || kind != "Updated" || r[0].IsNull() || r[0].Uint32() != 0) {
			return nil
		}
		if r[0].IsNull() || r[2].IsNull() || len(s.births)+len(s.initial) >= anchorLimit {
			return ErrSource
		}
		p := point{i, id, int(r[2].Int32()), int64(r[0].Uint32())}
		if fresh {
			s.births = append(s.births, p)
			s.built[id] = !r[7].IsNull() && r[7].Boolean()
		} else {
			s.initial[id] = p
		}
		return nil
	})
	return
}

// Read only scalar anchor columns. Preserve one-based physical row numbers
// even for unrelated, mirrored and excluded rows.
func scan(ctx context.Context, f *os.File, limit int64, names []string, visit func(int, parquet.Row) error) (err error) {
	defer func() {
		if recover() != nil {
			err = ErrSource
		}
	}()
	info, e := f.Stat()
	if e != nil {
		return ErrSource
	}
	db, e := parquet.OpenFile(f, info.Size())
	if e != nil || db.NumRows() < 0 || db.NumRows() > limit {
		return ErrSource
	}
	kinds := []parquet.Kind{parquet.Int32, parquet.Int32, parquet.Int32, parquet.ByteArray, parquet.ByteArray, parquet.Boolean, parquet.Int32, parquet.Boolean}
	columns := make([]int, len(names))
	signed := false
	for i, name := range names {
		col, ok := db.Schema().Lookup(name)
		if !ok || col.MaxRepetitionLevel != 0 || col.Node.Type().Kind() != kinds[i] {
			return ErrSource
		}
		columns[i] = col.ColumnIndex
		if i == 0 {
			signed = col.Node.Type().Compare(parquet.Int32Value(-1), parquet.Int32Value(0)) < 0
		}
	}
	rows := make([]parquet.Row, 1024)
	count := 0
	for _, group := range db.RowGroups() {
		chunks := make([]parquet.ColumnChunk, len(columns))
		for i, col := range columns {
			chunks[i] = group.ColumnChunks()[col]
		}
		reader := parquet.NewColumnChunkRowReader(chunks)
		err = func() error {
			defer reader.Close()
			for {
				if e := ctx.Err(); e != nil {
					return e
				}
				n, e := reader.ReadRows(rows)
				for _, row := range rows[:n] {
					count++
					if len(row) != len(names) || int64(count) > db.NumRows() || signed && !row[0].IsNull() && row[0].Int32() < 0 {
						return ErrSource
					}
					if err := visit(count, row); err != nil {
						return err
					}
				}
				if e == io.EOF {
					return nil
				}
				if e != nil || n == 0 {
					return ErrSource
				}
			}
		}()
		if err != nil {
			return err
		}
	}
	if int64(count) != db.NumRows() {
		return ErrSource
	}
	return nil
}
