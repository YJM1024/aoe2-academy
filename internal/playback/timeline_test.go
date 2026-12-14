package playback

import (
	"math"
	"os"
	"slices"
	"testing"

	"github.com/parquet-go/parquet-go"
)

func TestSAGEKotD4(t *testing.T) {
	dir := os.Getenv("AOE_PLAYBACK_KOTD4")
	if dir == "" {
		t.Skip("set AOE_PLAYBACK_KOTD4 to the SAGE KotD4-GF S01G1 export")
	}
	tl, err := Open(dir)
	if err != nil {
		t.Fatal(err)
	}
	i := tl.Info()
	if i.Width != 120 || i.Height != 120 || i.Frames != 1893 || i.FirstMS != 4946 || i.LastMS != 1909997 || i.Terrain[0] != 14 {
		t.Fatal("unexpected map or time range")
	}
	for ms, want := range map[int64]int{4946: 1719, 5953: 1719, 1909997: 1864} {
		f, ok := tl.At(ms)
		if !ok || f.AtMS > ms || len(f.Entities) != want {
			t.Fatalf("at %d got %d objects", ms, len(f.Entities))
		}
	}
	// Compare each last positive stock observation with the next snapshot,
	// where the export reports Deleted, state 8 and stock 0.
	for _, tc := range []struct {
		id, master int
		last, gone int64
	}{
		{1893, 1059, 491134, 492136},
		{1942, 66, 1370669, 1371676},
		{2010, 102, 1752372, 1753373},
	} {
		before, _ := tl.At(tc.last)
		after, _ := tl.At(tc.gone)
		if !slices.ContainsFunc(before.Entities, func(e Entity) bool {
			return e.ID == tc.id && e.OwnerID == 0 && e.State == 3 && e.MasterID == tc.master
		}) || slices.ContainsFunc(after.Entities, func(e Entity) bool { return e.ID == tc.id }) {
			t.Errorf("unexpected depletion for entity %d", tc.id)
		}
	}
	f, _ := tl.At(4946)
	for _, e := range f.Entities {
		if e.ID == 1827 && e.OwnerID == 1 && e.MasterID == 109 && e.Model == "BuildingEntity" && e.X == 87 && e.Y == 30 {
			return
		}
	}
	t.Fatal("missing reference building")
}

type testTile struct {
	X         int32 `parquet:"x"`
	Y         int32 `parquet:"y"`
	Elevation uint8 `parquet:"elevationLevel"`
	Terrain   uint8 `parquet:"terrainType"`
}
type testClock struct {
	Window uint32 `parquet:"sage:windowId"`
	Time   uint32 `parquet:"time"`
}
type testEntity struct {
	Window    uint32  `parquet:"sage:windowId"`
	Model     string  `parquet:"sage:modelType"`
	Duct      string  `parquet:"sage:ductType"`
	Dopple    bool    `parquet:"doppleFlag"`
	ID        int32   `parquet:"id"`
	Master    int32   `parquet:"masterId"`
	RefMaster int32   `parquet:"refMasterId"`
	Owner     uint8   `parquet:"ownerId"`
	X         float32 `parquet:"worldX"`
	Y         float32 `parquet:"worldY"`
	State     uint8   `parquet:"state"`
	Inside    int32   `parquet:"insideObjId"`
	Kind      int32   `parquet:"heldAttributeType"`
	Amount    float32 `parquet:"heldAttributeAmount"`
}

func writeTable[T any](t *testing.T, dir, table string, rows []T) {
	t.Helper()
	if err := parquet.WriteFile(dir+"/"+table+".parquet", rows, parquet.MaxRowsPerRowGroup(2)); err != nil {
		t.Fatal(err)
	}
}
func fixture(t *testing.T) string {
	t.Helper()
	dir := t.TempDir()
	writeTable(t, dir, "map", []testTile{{1, 0, 2, 3}, {0, 0, 4, 5}})
	writeTable(t, dir, "world", []testClock{{0, 5000}, {1, 6050}})
	unit := testEntity{ID: 1, Master: 12, RefMaster: 12, Owner: 1, Model: "CombatEntity", Duct: "Updated", X: 0.5, Y: 0.25, State: 2}
	site := testEntity{ID: 2, Master: -1, RefMaster: 70, Owner: 2, Model: "BuildingEntity", Duct: "Created", X: 1.25, Y: 0.5, State: 0}
	rows := []testEntity{unit, site}
	for _, change := range []func(*testEntity){
		func(e *testEntity) { e.Dopple = true },
		func(e *testEntity) { e.Duct = "Deleted" },
		func(e *testEntity) { e.Duct = "Transient" },
		func(e *testEntity) { e.Model = "DoppleEntity" },
		func(e *testEntity) { e.Inside = 2 },
		func(e *testEntity) { e.X = 2 },
		func(e *testEntity) { e.Y = -1 },
		func(e *testEntity) { e.State = 3 },
		func(e *testEntity) { e.ID = -1 },
	} {
		e := unit
		change(&e)
		rows = append(rows, e)
	}
	unit.Window = 1
	unit.X = 1.5
	rows = append(rows, unit)
	writeTable(t, dir, "entities", rows)
	return dir
}
func TestSeek(t *testing.T) {
	dir := fixture(t)
	tl, err := Open(dir)
	if err != nil {
		t.Fatal(err)
	}
	if err := os.Rename(dir+"/entities.parquet", dir+"/offline"); err != nil {
		t.Fatal(err)
	}
	i := tl.Info()
	if i.Width != 2 || i.Height != 1 || i.Terrain[0] != 5 || i.Elevation[1] != 2 {
		t.Fatal(i)
	}
	i.Terrain[0] = 0
	if tl.Info().Terrain[0] != 5 {
		t.Fatal("map mutated")
	}
	if _, ok := tl.At(4999); ok {
		t.Fatal("future frame")
	}
	for _, ms := range []int64{6050, 5000, 9999, 6049} {
		f, ok := tl.At(ms)
		if !ok || f.AtMS > ms {
			t.Fatalf("missing or future frame at %d", ms)
		}
		if ms < 6050 {
			if f.Window != 0 || f.AtMS != 5000 || len(f.Entities) != 2 || f.Entities[0].X != 0.5 || f.Entities[1].MasterID != -1 || f.Entities[1].RefMasterID != 70 {
				t.Fatal(f)
			}
		} else if f.Window != 1 || f.AtMS != 6050 || len(f.Entities) != 1 || f.Entities[0].X != 1.5 {
			t.Fatal(f)
		}
		f.Entities[0].X = 0
	}
}

func TestGaiaResources(t *testing.T) {
	dir := fixture(t)
	stock := testEntity{ID: 1, Model: "Entity", Duct: "Updated", X: 0.5, Y: 0.5, State: 3, Master: 66, RefMaster: 66, Kind: 3, Amount: 0.25}
	rows := []testEntity{stock}
	for _, change := range []func(*testEntity){
		func(e *testEntity) { e.Owner = 1 },
		func(e *testEntity) { e.Model = "CombatEntity" },
		func(e *testEntity) { e.Kind = 12 },
		func(e *testEntity) { e.Kind = -1 },
		func(e *testEntity) { e.Amount = float32(math.NaN()) },
		func(e *testEntity) { e.Amount = float32(math.Inf(1)) },
		func(e *testEntity) { e.Duct = "Deleted" },
	} {
		e := stock
		e.ID = int32(len(rows) + 1)
		change(&e)
		rows = append(rows, e)
	}
	stock.Window = 1
	stock.Amount = 0
	rows = append(rows, stock, testEntity{Window: 1, ID: 20, Model: "Entity", Duct: "Updated", State: 3, Master: 1059, RefMaster: 1059, Kind: 0, Amount: 125})
	writeTable(t, dir, "entities", rows)
	tl, err := Open(dir)
	if err != nil {
		t.Fatal(err)
	}
	for ms, want := range map[int64]int{5000: 1, 6049: 1, 6050: 20} {
		f, ok := tl.At(ms)
		if !ok || len(f.Entities) != 1 || f.Entities[0].ID != want {
			t.Fatalf("at %d: %+v", ms, f)
		}
	}
}

func TestInvalidExports(t *testing.T) {
	if _, err := Open(t.TempDir()); err == nil {
		t.Fatal("accepted missing map")
	}
	for name, corrupt := range map[string]func(*testing.T, string){
		"broken": func(t *testing.T, d string) {
			if err := os.WriteFile(d+"/map.parquet", []byte("oops"), 0600); err != nil {
				t.Fatal(err)
			}
		},
		"duplicate tile":   func(t *testing.T, d string) { writeTable(t, d, "map", []testTile{{1, 0, 0, 1}, {1, 0, 0, 2}}) },
		"gap":              func(t *testing.T, d string) { writeTable(t, d, "map", []testTile{{2, 0, 0, 1}}) },
		"wrong schema":     func(t *testing.T, d string) { writeTable(t, d, "world", []testTile{{}}) },
		"clock":            func(t *testing.T, d string) { writeTable(t, d, "world", []testClock{{0, 1}, {1, 1}}) },
		"unknown window":   func(t *testing.T, d string) { writeTable(t, d, "world", []testClock{{0, 1}}) },
		"missing snapshot": func(t *testing.T, d string) { writeTable(t, d, "world", []testClock{{0, 1}, {1, 2}, {2, 3}}) },
	} {
		t.Run(name, func(t *testing.T) {
			dir := fixture(t)
			corrupt(t, dir)
			if _, err := Open(dir); err == nil {
				t.Fatal("accepted bad export")
			}
		})
	}
}
