package statefeed

import (
	"context"
	"errors"
	"io"
	"os"
	"strings"

	"github.com/YJM1024/aoe2-academy/internal/observation"
	"github.com/YJM1024/aoe2-academy/internal/sage"
	"github.com/parquet-go/parquet-go"
)

// Project exactly the D1 evidence fields plus legacy map/entity columns.
// The validated source must remain immutable until Stream returns.
const (
	entityKey = "sage:windowId id sage:ductType sage:creationTime sage:deletionTime doppleFlag"
	entities  = entityKey + " ownerId sage:modelType masterId refMasterId worldX worldY worldZ facing state insideObjId built currentProductionQueueAction.objId currentProductionQueueAction.workDone heldAttributeType heldAttributeAmount currentAction.sage:modelType currentAction.type currentAction.state currentAction.startTime currentAction.stopTime currentAction.interrupted currentAction.targetId currentAction.targetX currentAction.targetY currentAction.targetZ currentAction.timer lastSeen.list.element"
	players   = "sage:windowId id currentAge population maxPop civilianPop militaryPop food wood gold stone"
	commands  = "worldTime sage:modelType issuer location1X location1Y location2X location2Y extend reset action orderType sequence controlHeld humanOrder instant unitIds.list.element targetIds.list.element waypoints.list.element"
	events    = "worldTime sage:modelType tag subjectPlayerId subjectEntity objectEntity techId worldX worldY"
)

type list struct {
	name  string
	empty int
}
type rows struct {
	table   string
	f       *os.File
	groups  []parquet.RowGroup
	cols    []int
	names   []string
	scalar  int
	lists   map[int]list
	missing []int
	buf     []parquet.Row
	batch   []parquet.Row
	padded  parquet.Row
	reader  parquet.RowReadCloser
	end     bool
	row     int
	total   int64
}

func (r *rows) invalid() error {
	return &observation.Issue{Table: r.table, Row: r.row, Window: -1, EndWindow: -1, FirstMS: -1, LastMS: -1, Reason: "invalid state stream"}
}
func open(src *sage.Source, table, fields string) (*rows, error) {
	r := &rows{table: table, names: strings.Fields(fields), lists: map[int]list{}, buf: make([]parquet.Row, 512)}
	path := src.Files[table+".parquet"]
	if path == "" {
		return r, nil
	}
	f, err := os.Open(path)
	if err != nil {
		return nil, r.invalid()
	}
	ok := false
	defer func() {
		if !ok {
			f.Close()
		}
	}()
	st, err := f.Stat()
	if err != nil {
		return nil, r.invalid()
	}
	pf, err := parquet.OpenFile(f, st.Size())
	if err != nil {
		return nil, r.invalid()
	}
	r.f, r.groups, r.total = f, pf.RowGroups(), pf.NumRows()
	for i, key := range r.names {
		repeated := strings.HasSuffix(key, ".list.element")
		if !repeated {
			r.scalar++
		}
		c, found := pf.Schema().Lookup(strings.Split(key, ".")...)
		if !found {
			if !repeated {
				r.missing = append(r.missing, i)
			}
			continue
		}
		// D1 has validated the other column types. Check the three
		// additional legacy fields before interpreting physical values.
		switch key {
		case "refMasterId", "heldAttributeType":
			if c.Node.Type().Kind() != parquet.Int32 {
				return nil, r.invalid()
			}
		case "heldAttributeAmount":
			if c.Node.Type().Kind() != parquet.Float {
				return nil, r.invalid()
			}
		}
		if repeated {
			empty := c.MaxDefinitionLevel - 1
			if c.Node.Optional() {
				empty--
			}
			r.lists[c.ColumnIndex] = list{key, empty}
		} else if c.MaxRepetitionLevel != 0 {
			return nil, r.invalid()
		}
		r.cols = append(r.cols, c.ColumnIndex)
	}
	ok = true
	return r, nil
}
func (r *rows) close() {
	if r.reader != nil {
		r.reader.Close()
	}
	if r.f != nil {
		r.f.Close()
	}
}

// next's row borrows the reader's backing buffers until the next call.
func (r *rows) next(ctx context.Context) (parquet.Row, error) {
	for len(r.batch) == 0 {
		if err := ctx.Err(); err != nil {
			return nil, err
		}
		if r.end {
			if r.reader.Close() != nil {
				return nil, r.invalid()
			}
			r.reader = nil
			r.end = false
		}
		if r.reader == nil {
			if len(r.groups) == 0 {
				if int64(r.row) != r.total {
					return nil, r.invalid()
				}
				return nil, nil
			}
			chunks := make([]parquet.ColumnChunk, len(r.cols))
			for i, c := range r.cols {
				chunks[i] = r.groups[0].ColumnChunks()[c]
			}
			r.groups = r.groups[1:]
			r.reader = parquet.NewColumnChunkRowReader(chunks)
		}
		n, err := r.reader.ReadRows(r.buf)
		if err != nil && err != io.EOF || n == 0 && err == nil {
			return nil, r.invalid()
		}
		r.end = err == io.EOF
		r.batch = r.buf[:n]
	}
	b := r.batch[0]
	r.batch = r.batch[1:]
	r.row++
	if len(b) < len(r.cols) || len(b) > 65536 || int64(r.row) > r.total {
		return nil, r.invalid()
	}
	if len(r.missing) == 0 {
		return b, nil
	}
	r.padded = r.padded[:0]
	for _, pos := range r.missing {
		n := pos - len(r.padded)
		r.padded = append(r.padded, b[:n]...)
		r.padded = append(r.padded, parquet.NullValue())
		b = b[n:]
	}
	r.padded = append(r.padded, b...)
	return r.padded, nil
}

func scan(ctx context.Context, src *sage.Source, table, fields string, visit func(*rows, parquet.Row) error) error {
	r, err := open(src, table, fields)
	if err != nil {
		return err
	}
	defer r.close()
	for {
		b, err := r.next(ctx)
		if err != nil || b == nil {
			return err
		}
		if err = visit(r, b); err != nil {
			return err
		}
	}
}

var errLimit = errors.New("state stream resource limit exceeded")
