package sage

import (
	"context"
	"errors"

	"github.com/parquet-go/parquet-go"

	"github.com/YJM1024/aoe2-academy/internal/observation"
)

var errNoRow = errors.New("unknown state table or row")

// Lookup reopens a verified private snapshot using the same reader as Observe.
// Input is a whitelisted table name and a one-based physical row, never a
// path. Only the selected row is converted to a response.
func (s *Source) Lookup(ctx context.Context, table string, row int) (observation.Record, error) {
	var zero observation.Record
	if err := ctx.Err(); err != nil {
		return zero, err
	}
	if row <= 0 {
		return zero, errNoRow
	}
	d := s.decoder()
	d.wantTable, d.wantRow = table, row
	for _, p := range tables {
		if p.name != table {
			continue
		}
		if s.Files[p.name+".parquet"] == "" {
			return zero, errNoRow
		}
		if table != "world" {
			if err := d.scan(ctx, tables[0]); err != nil {
				return zero, err
			}
		}
		err := d.scan(ctx, p)
		if err == nil {
			return zero, errNoRow
		}
		if !errors.Is(err, errFound) {
			return zero, err
		}
		if (table == "commands" || table == "events") && len(d.found.Objects) > 0 && s.Files["entities.parquet"] != "" {
			// A command can precede the first snapshot containing its units.
			// Resolve only against observed lifetimes, never against a bare ID.
			identity := schema{"entities", "sage:windowId id sage:ductType sage:creationTime sage:deletionTime doppleFlag", 100_000_000}
			d.identityOnly = true
			if err := d.scan(ctx, identity); err != nil {
				return zero, err
			}
			for i, ref := range d.found.Objects {
				// Negative IDs occur on short-lived objects. Keep -1 unresolved
				// in references because it also denotes an unavailable ID.
				if ref.ID != -1 {
					d.found.Objects[i].Generation = d.resolve(ref.ID, d.found.AtMS)
				}
			}
		}
		if err := ctx.Err(); err != nil {
			return zero, err
		}
		return d.found, nil
	}
	return zero, errNoRow
}

func (d *decoder) record(row parquet.Row, gen int) observation.Record {
	out := observation.Record{Manifest: d.src.Digest, Source: d.table, Row: d.row, AtMS: d.at, Window: d.win, Order: d.order, Values: map[string]any{}}
	for i, name := range d.names[:d.scalars] {
		out.Values[name] = raw(name, row[i])
		if !row[i].IsNull() && (d.table == "entities" && name == "id" || d.table == "events" && (name == "subjectEntity" || name == "objectEntity")) {
			out.Objects = append(out.Objects, observation.Reference{Field: name, ID: number(row[i]), Generation: gen})
		}
	}
	for _, name := range d.names[d.scalars:] {
		out.Values[name] = nil
	}
	for _, v := range row[d.scalars:] {
		list := d.lists[v.Column()]
		name := list.name
		if v.DefinitionLevel() < list.emptyLevel {
			continue
		}
		if v.DefinitionLevel() == list.emptyLevel {
			out.Values[name] = []any{}
			continue
		}
		items, _ := out.Values[name].([]any)
		out.Values[name] = append(items, raw(name, v))
		if (name == "unitIds.list.element" || name == "targetIds.list.element") && !v.IsNull() {
			out.Objects = append(out.Objects, observation.Reference{Field: name, ID: number(v)})
		}
	}
	return out
}

func raw(name string, v parquet.Value) any {
	if v.IsNull() {
		return nil
	}
	switch v.Kind() {
	case parquet.Int32:
		switch name {
		case "time", "worldTime", "sage:creationTime", "sage:deletionTime", "lastSeen.list.element", "visibilityMask", "issuer":
			return v.Uint32()
		default:
			return number(v)
		}
	case parquet.ByteArray:
		return v.String()
	case parquet.Boolean:
		return v.Boolean()
	case parquet.Float:
		if finite(v) {
			return v.Float()
		}
	}
	return nil
}
