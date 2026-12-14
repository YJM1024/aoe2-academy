package playback

import (
	"fmt"
	"io"
	"os"
	"path/filepath"

	"github.com/parquet-go/parquet-go"
)

type column struct {
	name string
	kind parquet.Kind
}

func scan(dir, table string, limit int64, fields []column, visit func(parquet.Row) error) (err error) {
	defer func() {
		if v := recover(); v != nil {
			err = fmt.Errorf("invalid parquet: %v", v)
		}
		if err != nil {
			err = fmt.Errorf("%s.parquet: %w", table, err)
		}
	}()
	file, err := os.Open(filepath.Join(dir, table+".parquet"))
	if err != nil {
		return err
	}
	defer file.Close()
	st, err := file.Stat()
	if err != nil {
		return err
	}
	db, err := parquet.OpenFile(file, st.Size())
	if err != nil {
		return err
	}
	if db.NumRows() < 1 || db.NumRows() > limit {
		return fmt.Errorf("invalid row count %d", db.NumRows())
	}
	var indexes []int
	for _, field := range fields {
		c, ok := db.Schema().Lookup(field.name)
		if !ok || c.MaxRepetitionLevel != 0 || c.Node.Type().Kind() != field.kind {
			return fmt.Errorf("incompatible column %s", field.name)
		}
		indexes = append(indexes, c.ColumnIndex)
	}
	buf := make([]parquet.Row, 1024)
	var count int64
	for _, group := range db.RowGroups() {
		cols := make([]parquet.ColumnChunk, len(indexes))
		for i, c := range indexes {
			cols[i] = group.ColumnChunks()[c]
		}
		reader := parquet.NewColumnChunkRowReader(cols)
		for {
			n, readErr := reader.ReadRows(buf)
			for _, r := range buf[:n] {
				count++
				if len(r) != len(indexes) || count > db.NumRows() {
					reader.Close()
					return fmt.Errorf("invalid row %d", count)
				}
				if err := visit(r); err != nil {
					reader.Close()
					return fmt.Errorf("row %d: %w", count, err)
				}
			}
			if readErr == io.EOF {
				break
			}
			if readErr != nil || n == 0 {
				reader.Close()
				return fmt.Errorf("invalid batch: %v", readErr)
			}
		}
		if err := reader.Close(); err != nil {
			return err
		}
	}
	if count != db.NumRows() {
		return fmt.Errorf("read %d of %d rows", count, db.NumRows())
	}
	return nil
}
