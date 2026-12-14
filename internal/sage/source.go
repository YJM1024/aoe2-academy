// Package sage projects SAGE state tables into the analysis domain.
package sage

import (
	"errors"
	"fmt"
	"io"
	"os"
	"strings"

	"github.com/parquet-go/parquet-go"
)

type Source struct {
	Digest string
	Files  map[string]string
}

// Read only named columns. A repeated column, if any, must be last.
func (s *Source) scan(tab string, fields string, visit func(int, parquet.Row) error) (count int64, err error) {
	defer func() {
		if p := recover(); p != nil {
			err = fmt.Errorf("%s: malformed Parquet: %v", tab, p)
		}
	}()
	f, err := os.Open(s.Files[tab+".parquet"])
	if err != nil {
		return 0, err
	}
	defer f.Close()
	st, err := f.Stat()
	if err != nil {
		return 0, err
	}
	db, err := parquet.OpenFile(f, st.Size())
	if err != nil {
		return 0, fmt.Errorf("%s: %w", tab, err)
	}
	if db.NumRows() > 100_000_000 || db.NumRows() < 0 {
		return 0, errors.New("invalid table size")
	}
	names := strings.Fields(fields)
	indexes := make([]int, len(names))
	for i, name := range names {
		c, found := db.Schema().Lookup(strings.Split(name, ".")...)
		if !found || (c.MaxRepetitionLevel > 0 && i != len(names)-1) {
			return 0, fmt.Errorf("%s: incompatible column %s", tab, name)
		}
		indexes[i] = c.ColumnIndex
	}
	buf := make([]parquet.Row, 512)
	for _, g := range db.RowGroups() {
		cols := make([]parquet.ColumnChunk, len(indexes))
		for j, col := range indexes {
			cols[j] = g.ColumnChunks()[col]
		}
		reader := parquet.NewColumnChunkRowReader(cols)
		for {
			n, e := reader.ReadRows(buf)
			for _, row := range buf[:n] {
				count++
				if len(row) < len(names) {
					reader.Close()
					return 0, fmt.Errorf("%s row %d truncated", tab, count)
				}
				if err = visit(int(count), row); err != nil {
					reader.Close()
					return 0, fmt.Errorf("%s row %d: %w", tab, count, err)
				}
			}
			if e == io.EOF {
				break
			}
			if e != nil || n == 0 {
				reader.Close()
				return 0, fmt.Errorf("%s: invalid batch (%v)", tab, e)
			}
		}
		if e := reader.Close(); e != nil {
			return 0, e
		}
	}
	if count != db.NumRows() {
		return 0, fmt.Errorf("row count mismatch: %s", tab)
	}
	return count, nil
}
