package alignment

import (
	"context"
	"crypto/sha256"
	"encoding/hex"
	"fmt"
	"io"
	"math"
	"os"
	"slices"
	"strings"

	"github.com/parquet-go/parquet-go"

	"github.com/YJM1024/aoe2-academy/internal/sage"
)

// Hash and read the same open handles. File names and the digest order match
// the canonical ingest manifest, including tracks outside this comparison.
func openVerified(ctx context.Context, s *sage.Source) (map[string]*os.File, error) {
	files := make(map[string]*os.File)
	h := sha256.New()
	buf := make([]byte, 128<<10)
	left := int64(2 << 30)
	for _, name := range []string{"world.parquet", "players.parquet", "events.parquet", "commands.parquet",
		"entities.parquet", "map.parquet", "fow.parquet", "research-states.parquet", "masters.parquet", "settings.parquet",
		"strings.parquet", "descriptor.json"} {
		path, ok := s.Files[name]
		if !ok {
			continue
		}
		st, err := os.Lstat(path)
		if err != nil || !st.Mode().IsRegular() || st.Size() > left {
			return files, ErrReference
		}
		f, err := os.Open(path)
		if err != nil {
			return files, ErrReference
		}
		files[name] = f
		if info, err := f.Stat(); err != nil || !os.SameFile(info, st) {
			return files, ErrReference
		}
		hash := sha256.New()
		for {
			if err := ctx.Err(); err != nil {
				return files, err
			}
			n, e := f.Read(buf)
			left -= int64(n)
			if left < 0 {
				return files, ErrReference
			}
			hash.Write(buf[:n])
			if e == io.EOF {
				break
			}
			if e != nil || n == 0 {
				return files, ErrReference
			}
		}
		fmt.Fprintf(h, "%s:%x\n", name, hash.Sum(nil))
	}
	if len(files) != len(s.Files) || hex.EncodeToString(h.Sum(nil)) != s.Digest {
		return files, ErrIdentity
	}
	return files, nil
}

// This typed Parquet decoder deliberately does not use sage.scan or
// sage.Source.Load. Check for missing columns before projection: the generic
// reader can otherwise materialize a default value for an absent column.
func direct[T any](ctx context.Context, f *os.File, s *series, visit func(int, T) error) (err error) {
	if f == nil {
		s.issue = "missing_table"
		return nil
	}
	defer func() {
		if recover() != nil {
			err = ErrReference
		}
	}()
	info, err := f.Stat()
	if err != nil {
		return ErrReference
	}
	db, err := parquet.OpenFile(f, info.Size())
	limits := map[string]int64{"world": 1_000_000, "players": 1_000_000, "events": 2_000_000, "commands": 2_000_000, "entities": 100_000_000}
	if err != nil || db.NumRows() < 0 || db.NumRows() > limits[s.name] {
		return ErrReference
	}
	var record T
	for _, path := range parquet.SchemaOf(record).Columns() {
		if _, ok := db.Schema().Lookup(path...); !ok {
			if s.name == "entities" && (path[0] == "built" || path[0] == "currentProductionQueueAction") {
				s.rawRows = int(db.NumRows())
				s.issue = "missing_column:" + strings.Join(path, ".")
				return nil
			}
			return fmt.Errorf("%w: %s.%s", ErrReference, s.name, strings.Join(path, "."))
		}
	}
	r := parquet.NewGenericReader[T](db)
	defer r.Close()
	buf := make([]T, 2048)
	for {
		if err := ctx.Err(); err != nil {
			return err
		}
		n, e := r.Read(buf)
		for _, v := range buf[:n] {
			s.rawRows++
			if err := visit(s.rawRows, v); err != nil {
				return fmt.Errorf("%w: %s row %d", err, s.name, s.rawRows)
			}
		}
		if e == io.EOF {
			break
		}
		if e != nil || n == 0 {
			return fmt.Errorf("%w: %s", ErrReference, s.name)
		}
	}
	if int64(s.rawRows) != db.NumRows() {
		return ErrReference
	}
	return nil
}

type worldRow struct {
	Window *uint32 `parquet:"sage:windowId"`
	Time   *uint32 `parquet:"time"`
}

type playerRow struct {
	Window   *uint32  `parquet:"sage:windowId"`
	Side     *int32   `parquet:"id"`
	Age      *float32 `parquet:"currentAge"`
	Pop      *float32 `parquet:"population"`
	MaxPop   *float32 `parquet:"maxPop"`
	Civilian *float32 `parquet:"civilianPop"`
	Military *float32 `parquet:"militaryPop"`
	Food     *float32 `parquet:"food"`
	Wood     *float32 `parquet:"wood"`
	Gold     *float32 `parquet:"gold"`
	Stone    *float32 `parquet:"stone"`
}

type eventRow struct {
	Time   *uint32  `parquet:"worldTime"`
	Kind   string   `parquet:"sage:modelType"`
	Tag    *string  `parquet:"tag"`
	Side   *int32   `parquet:"subjectPlayerId"`
	Entity *int32   `parquet:"subjectEntity"`
	Object *int32   `parquet:"objectEntity"`
	Tech   *int32   `parquet:"techId"`
	X      *float32 `parquet:"worldX"`
	Y      *float32 `parquet:"worldY"`
}

type commandRow struct {
	Time  *uint32  `parquet:"worldTime"`
	Kind  string   `parquet:"sage:modelType"`
	Side  *uint32  `parquet:"issuer"`
	X     *float32 `parquet:"location1X"`
	Y     *float32 `parquet:"location1Y"`
	Units []*int32 `parquet:"unitIds,list,optional"`
}

type buildingRow struct {
	Window uint32   `parquet:"sage:windowId"`
	Kind   string   `parquet:"sage:modelType"`
	Change string   `parquet:"sage:ductType"`
	Owner  int32    `parquet:"ownerId"`
	Mirror *bool    `parquet:"doppleFlag"`
	ID     *int32   `parquet:"id"`
	Master *int32   `parquet:"masterId"`
	Built  bool     `parquet:"built"`
	X      *float32 `parquet:"worldX"`
	Y      *float32 `parquet:"worldY"`
	Task   *struct {
		ID   *int32   `parquet:"objId"`
		Work *float32 `parquet:"workDone"`
	} `parquet:"currentProductionQueueAction"`
}

func num[T int32 | uint32](p *T) int {
	if p == nil {
		return -1
	}
	return int(*p)
}

func observed(p *float32) any {
	if p == nil || math.IsNaN(float64(*p)) || math.IsInf(float64(*p), 0) {
		return nil
	}
	return *p
}

func (s *series) add(p point) error {
	if p.at < 0 || len(s.points) > 0 && p.at < s.points[len(s.points)-1].at {
		return ErrOrder
	}
	s.points = append(s.points, p)
	return nil
}

func readReference(ctx context.Context, source *sage.Source) ([]series, error) {
	files, err := openVerified(ctx, source)
	defer func() {
		for _, f := range files {
			f.Close()
		}
	}()
	if err != nil {
		return nil, err
	}
	world := series{name: "world", fields: []string{"time_ms"}}
	err = direct(ctx, files["world.parquet"], &world, func(row int, v worldRow) error {
		if num(v.Window) != row-1 || row > 1 && int64(num(v.Time)) <= world.points[row-2].at {
			return ErrOrder
		}
		return world.add(point{row: row, window: row - 1, at: int64(num(v.Time))})
	})
	if err != nil {
		return nil, err
	}
	if len(world.points) == 0 {
		return nil, ErrReference
	}
	players := series{name: "players", fields: strings.Fields("currentAge population maxPop civilianPop militaryPop food wood gold stone")}
	err = direct(ctx, files["players.parquet"], &players, func(row int, v playerRow) error {
		w, side := num(v.Window), num(v.Side)
		if side <= 0 {
			return nil
		}
		if w < 0 || w >= len(world.points) {
			return ErrReference
		}
		return players.add(point{row: row, window: w, at: world.points[w].at, side: side, values: []any{
			observed(v.Age), observed(v.Pop), observed(v.MaxPop), observed(v.Civilian), observed(v.Military),
			observed(v.Food), observed(v.Wood), observed(v.Gold), observed(v.Stone)}})
	})
	if err != nil {
		return nil, err
	}
	slices.SortFunc(players.points, playerOrder)
	for i := 1; i < len(players.points); i++ {
		if playerOrder(players.points[i-1], players.points[i]) == 0 {
			return nil, ErrOrder
		}
	}
	events := series{name: "events", fields: strings.Fields("sage:modelType tag subjectPlayerId subjectEntity objectEntity techId worldX worldY")}
	err = direct(ctx, files["events.parquet"], &events, func(row int, v eventRow) error {
		var tag string
		if v.Tag != nil && (v.Kind == "lifeCycle" || v.Kind == "techStatus" || v.Kind == "garrison") {
			tag = *v.Tag
		}
		return events.add(point{row: row, window: -1, at: int64(num(v.Time)), side: num(v.Side), entity: num(v.Entity),
			values: []any{v.Kind, tag, num(v.Side), num(v.Entity), num(v.Object), num(v.Tech), observed(v.X), observed(v.Y)}})
	})
	if err != nil {
		return nil, err
	}
	commands := series{name: "commands", fields: strings.Fields("sage:modelType issuer location1X location1Y unitIds")}
	err = direct(ctx, files["commands.parquet"], &commands, func(row int, v commandRow) error {
		side := num(v.Side)
		if side < 1 || side > 8 {
			side = -1
		}
		var units []int
		if v.Units != nil {
			units = make([]int, len(v.Units))
			for i, id := range v.Units {
				if id == nil {
					// facts/1 has no representation for a null list element.
					commands.issue = "unrepresentable_null_element:unitIds"
					break
				}
				units[i] = int(*id)
			}
		}
		return commands.add(point{row: row, window: -1, at: int64(num(v.Time)), side: side,
			values: []any{v.Kind, side, observed(v.X), observed(v.Y), unitIDs(units)}})
	})
	if err != nil {
		return nil, err
	}
	sites := series{name: "entities", fields: strings.Fields("ownerId id masterId worldX worldY objId workDone")}
	err = direct(ctx, files["entities.parquet"], &sites, func(row int, v buildingRow) error {
		if v.Kind != "BuildingEntity" || (v.Change != "Created" && v.Change != "Updated") ||
			v.Owner <= 0 || v.Mirror == nil || *v.Mirror || !v.Built || num(v.ID) < 0 {
			return nil
		}
		w := int(v.Window)
		if w >= len(world.points) {
			return ErrReference
		}
		task := -1
		var work any
		if v.Task != nil {
			task, work = num(v.Task.ID), observed(v.Task.Work)
		}
		return sites.add(point{row: row, window: w, at: world.points[w].at, side: int(v.Owner), entity: num(v.ID),
			values: []any{int(v.Owner), num(v.ID), num(v.Master), observed(v.X), observed(v.Y), task, work}})
	})
	if err != nil {
		return nil, err
	}
	return []series{world, players, events, commands, sites}, nil
}
