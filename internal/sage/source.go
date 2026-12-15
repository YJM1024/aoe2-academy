// Package sage reads discrete SAGE observations and preserves their provenance.
package sage

import (
	"context"
	"errors"
	"io"
	"os"
	"strings"

	"github.com/parquet-go/parquet-go"

	"github.com/YJM1024/aoe2-academy/internal/observation"
)

type Source struct {
	Digest string
	Files  map[string]string
}

// A ? column can be absent in an export revision. Missing values stay null.
// Repeated columns follow scalars. No player names, chat or free-form text
// are part of this projection.
type schema struct {
	name, fields string
	limit        int64
}

// In a Parquet LIST, the outer list and its elements can be independently
// optional. The repeated group's level separates an empty list from [null].
type listColumn struct {
	name       string
	emptyLevel int
}

var tables = []schema{
	{"world", "sage:windowId time", 1_000_000},
	{"players", "sage:windowId id currentAge population maxPop civilianPop militaryPop food wood gold stone", 1_000_000},
	{"events", "worldTime sage:modelType tag subjectPlayerId subjectEntity objectEntity techId worldX worldY", 2_000_000},
	{"commands", "worldTime sage:modelType issuer location1X location1Y ?location2X ?location2Y ?extend ?reset ?action ?orderType ?sequence ?controlHeld ?humanOrder ?instant unitIds.list.element ?targetIds.list.element ?waypoints.list.element", 2_000_000},
	{"entities", "sage:windowId id sage:ductType sage:creationTime sage:deletionTime doppleFlag ownerId sage:modelType masterId worldX worldY ?insideObjId ?built ?currentProductionQueueAction.objId ?currentProductionQueueAction.workDone ?worldZ ?state ?facing ?currentAction.type ?currentAction.state ?currentAction.startTime ?currentAction.stopTime ?currentAction.interrupted ?currentAction.targetId ?currentAction.targetX ?currentAction.targetY ?currentAction.targetZ ?currentAction.timer ?currentAction.sage:modelType ?lastSeen.list.element", 100_000_000},
	{"map", "x y terrainType elevationLevel", 4096 * 4096},
	{"fow", "time x y visibilityMask", 100_000_000},
}

func kind(name string) parquet.Kind {
	switch name {
	case "sage:modelType", "sage:ductType", "tag", "currentAction.sage:modelType":
		return parquet.ByteArray
	case "doppleFlag", "built", "currentAction.interrupted", "extend", "reset", "controlHeld", "humanOrder", "instant":
		return parquet.Boolean
	case "worldX", "worldY", "worldZ", "location1X", "location1Y", "location2X", "location2Y", "waypoints.list.element",
		"currentAge", "population", "maxPop", "civilianPop", "militaryPop", "food", "wood", "gold", "stone",
		"currentProductionQueueAction.workDone", "facing", "currentAction.startTime", "currentAction.stopTime",
		"currentAction.targetX", "currentAction.targetY", "currentAction.targetZ", "currentAction.timer":
		return parquet.Float
	default:
		return parquet.Int32
	}
}

func (d *decoder) issue(column, reason string) *observation.Issue {
	i := &observation.Issue{Table: d.table, Column: column, Reason: reason, Row: d.row, Window: d.win, EndWindow: d.win, FirstMS: d.at, LastMS: d.at}
	if d.row == 0 {
		i.Window, i.EndWindow = 0, len(d.facts.Clock)-1
		if i.EndWindow >= 0 {
			i.FirstMS, i.LastMS = d.facts.Clock[0], d.facts.Clock[i.EndWindow]
		} else if d.table == "world" && d.rows > 0 {
			i.EndWindow = int(d.rows) - 1
		} else {
			i.Window = -1
		}
	}
	return i
}

var errFound = errors.New("source row found")

// scan accepts only known tables and schema paths. It checks column kinds
// before reading, and reports locations without exposing library exceptions.
func (d *decoder) scan(ctx context.Context, p schema) (err error) {
	d.table, d.row, d.rows, d.win, d.at = p.name, 0, 0, -1, -1
	defer func() {
		if recover() != nil {
			err = d.issue("", "malformed Parquet")
		}
	}()
	f, err := os.Open(d.src.Files[p.name+".parquet"])
	if err != nil {
		return d.issue("", "cannot open source table")
	}
	defer f.Close()
	st, err := f.Stat()
	if err != nil {
		return d.issue("", "cannot read source table")
	}
	db, err := parquet.OpenFile(f, st.Size())
	if err != nil {
		return d.issue("", "invalid Parquet")
	}
	d.rows = db.NumRows()
	if d.rows < 0 || d.rows > p.limit {
		return d.issue("", "invalid table size")
	}
	d.names = strings.Fields(p.fields)
	d.scalars = len(d.names)
	d.lists = make(map[int]listColumn)
	d.pad = nil
	d.signedTimes = nil
	var cols []int
	var missing []int
	for i, name := range d.names {
		key := strings.TrimPrefix(name, "?")
		d.names[i] = key
		repeated := strings.HasSuffix(key, ".list.element")
		if repeated {
			d.scalars = min(d.scalars, i)
		}
		c, ok := db.Schema().Lookup(strings.Split(key, ".")...)
		if !ok {
			if key == name {
				return d.issue(key, "missing column")
			}
			missing = append(missing, i)
			if !repeated {
				d.pad = append(d.pad, i)
			}
			continue
		}
		if (c.MaxRepetitionLevel > 0) != repeated || c.Node.Type().Kind() != kind(key) {
			return d.issue(key, "incompatible column")
		}
		if repeated {
			empty := c.MaxDefinitionLevel - 1
			if c.Node.Optional() {
				empty--
			}
			if c.MaxRepetitionLevel != 1 || c.Node.Repeated() || empty < 0 || empty > 1 {
				return d.issue(key, "incompatible list")
			}
			d.lists[c.ColumnIndex] = listColumn{key, empty}
		}
		switch key {
		case "time", "worldTime", "sage:creationTime", "sage:deletionTime":
			// A negative signed source value must not wrap into a future
			// timestamp. SAGE's unsigned 32-bit clock keeps its full range.
			if c.Node.Type().Compare(parquet.Int32Value(-1), parquet.Int32Value(0)) < 0 {
				d.signedTimes = append(d.signedTimes, i)
			}
		}
		cols = append(cols, c.ColumnIndex)
	}
	d.missing = missing
	buf := make([]parquet.Row, 512)
	for _, group := range db.RowGroups() {
		if err := ctx.Err(); err != nil {
			return err
		}
		chunks := make([]parquet.ColumnChunk, len(cols))
		for j, col := range cols {
			chunks[j] = group.ColumnChunks()[col]
		}
		reader := parquet.NewColumnChunkRowReader(chunks)
		err = d.readBatch(ctx, reader, buf, len(cols))
		closeErr := reader.Close()
		if err != nil {
			return err
		}
		if closeErr != nil {
			return d.issue("", "cannot close source reader")
		}
	}
	if int64(d.row) != d.rows {
		return d.issue("", "row count mismatch")
	}
	return nil
}

func (d *decoder) readBatch(ctx context.Context, reader parquet.RowReader, buf []parquet.Row, ncols int) error {
	var expanded parquet.Row
	for {
		if err := ctx.Err(); err != nil {
			return err
		}
		n, e := reader.ReadRows(buf)
		for _, row := range buf[:n] {
			d.row++
			if len(row) < ncols || len(row) > 65536 || int64(d.row) > d.rows {
				return d.issue("", "invalid row length")
			}
			if len(d.pad) > 0 {
				expanded = expanded[:0]
				j := 0
				for _, idx := range d.pad {
					end := j + idx - len(expanded)
					expanded = append(expanded, row[j:end]...)
					expanded = append(expanded, parquet.NullValue())
					j = end
				}
				row = append(expanded, row[j:]...)
			}
			if err := d.read(row); err != nil {
				return err
			}
		}
		if d.progress != nil && d.row%65536 < n {
			d.progress(int64(d.index)*1000+int64(d.row)*1000/max(1, d.rows), int64(len(tables))*1000)
		}
		if e == io.EOF {
			return nil
		}
		if e != nil || n == 0 {
			return d.issue("", "invalid batch")
		}
	}
}
