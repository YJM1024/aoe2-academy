package sage

import (
	"context"
	"encoding/json"
	"errors"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"testing"

	"github.com/parquet-go/parquet-go"

	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/observation"
)

type worldRow struct {
	Window uint32 `parquet:"sage:windowId"`
	Time   uint32 `parquet:"time"`
}

type entityRow struct {
	Window  uint32     `parquet:"sage:windowId"`
	Model   string     `parquet:"sage:modelType"`
	Duct    string     `parquet:"sage:ductType"`
	Created uint32     `parquet:"sage:creationTime"`
	Deleted *uint32    `parquet:"sage:deletionTime,optional"`
	ID      int32      `parquet:"id"`
	Master  int16      `parquet:"masterId"`
	Owner   uint8      `parquet:"ownerId"`
	Dopple  bool       `parquet:"doppleFlag"`
	X       float32    `parquet:"worldX"`
	Y       float32    `parquet:"worldY"`
	Facing  *float32   `parquet:"facing,optional"`
	Action  *actionRow `parquet:"currentAction,optional"`
}

type actionRow struct {
	Type        int16    `parquet:"type"`
	State       int8     `parquet:"state"`
	Start       float32  `parquet:"startTime"`
	Stop        *float32 `parquet:"stopTime,optional"`
	Interrupted *bool    `parquet:"interrupted,optional"`
}

type commandRow struct {
	Time      uint32  `parquet:"worldTime"`
	Kind      string  `parquet:"sage:modelType"`
	Issuer    uint32  `parquet:"issuer"`
	LocationX float32 `parquet:"location1X"`
	LocationY float32 `parquet:"location1Y"`
	Units     []int32 `parquet:"unitIds,list"`
}

type eventRow struct {
	Time   uint32   `parquet:"worldTime"`
	Kind   string   `parquet:"sage:modelType"`
	Tag    string   `parquet:"tag"`
	Player int32    `parquet:"subjectPlayerId"`
	ID     int32    `parquet:"subjectEntity"`
	Object *int32   `parquet:"objectEntity,optional"`
	Tech   *int32   `parquet:"techId,optional"`
	X      *float32 `parquet:"worldX,optional"`
	Y      *float32 `parquet:"worldY,optional"`
}

func writeRows[T any](t *testing.T, s *Source, table string, rows []T) {
	t.Helper()
	path := filepath.Join(t.TempDir(), table+".parquet")
	if err := parquet.WriteFile(path, rows, parquet.MaxRowsPerRowGroup(2)); err != nil {
		t.Fatal(err)
	}
	s.Files[table+".parquet"] = path
}

func clockSource(t *testing.T, times ...uint32) *Source {
	t.Helper()
	s := &Source{Files: map[string]string{}}
	clock := make([]worldRow, len(times))
	for i, at := range times {
		clock[i] = worldRow{uint32(i), at}
	}
	writeRows(t, s, "world", clock)
	return s
}

func wantIssue(t *testing.T, s *Source, table, column string, row, win int) *observation.Issue {
	t.Helper()
	r, err := s.Observe(t.Context(), nil)
	var issue *observation.Issue
	if r != nil || !errors.As(err, &issue) || issue.Table != table || issue.Column != column || issue.Row != row || issue.Window != win {
		t.Fatalf("incorrect error location, got %v", err)
	}
	if strings.Contains(err.Error(), string(os.PathSeparator)) {
		t.Fatal("exposed path")
	}
	return issue
}

func TestClockAndColumnIssues(t *testing.T) {
	wantIssue(t, clockSource(t, 20, 25, 22), "world", "time", 3, 2)
	wantIssue(t, clockSource(t, 20, 25, 25), "world", "time", 3, 2)
	s := clockSource(t, 0, 50, 90)
	writeRows(t, s, "players", []struct {
		Window uint32 `parquet:"sage:windowId"`
		ID     int8   `parquet:"id"`
	}{{0, 1}})
	if i := wantIssue(t, s, "players", "currentAge", 0, 0); i.EndWindow != 2 || i.LastMS != 90 {
		t.Fatal(i)
	}
	delete(s.Files, "players.parquet")
	a := entityRow{Window: 2, ID: 8, Owner: 1, Model: "CombatEntity", Duct: "Updated"}
	b := a
	b.Window = 0
	writeRows(t, s, "entities", []entityRow{a, b})
	wantIssue(t, s, "entities", "sage:windowId", 2, 0)
	delete(s.Files, "entities.parquet")
	writeRows(t, s, "events", []eventRow{{Time: 60, Kind: "lifeCycle"}, {Time: 40, Kind: "lifeCycle"}})
	wantIssue(t, s, "events", "worldTime", 2, 1)
	delete(s.Files, "events.parquet")
	writeRows(t, s, "commands", []commandRow{{Time: 60, Kind: "move"}, {Time: 45, Kind: "move"}})
	wantIssue(t, s, "commands", "worldTime", 2, 1)
}

func TestSourceCancellation(t *testing.T) {
	clock := make([]uint32, 5000)
	for i := range clock {
		clock[i] = uint32(i)
	}
	s := clockSource(t, clock...)
	ctx, cancel := context.WithCancel(t.Context())
	defer cancel()
	r, err := s.Observe(ctx, func(done, total int64) {
		if done < 0 || done > total {
			t.Errorf("progress %d/%d", done, total)
		}
		cancel()
	})
	if r != nil || !errors.Is(err, context.Canceled) {
		t.Fatalf("canceled scan returned %v", err)
	}
	if _, err := s.Lookup(ctx, "world", 1); !errors.Is(err, context.Canceled) {
		t.Fatal(err)
	}
}

func TestTrackSegments(t *testing.T) {
	s := clockSource(t, 100, 112, 120, 136, 350, 364)
	a := entityRow{ID: 1, Owner: 1, Model: "CombatEntity", Duct: "Updated"}
	var entities []entityRow
	for _, i := range []uint32{0, 1, 3, 4, 5} {
		a.Window = i
		entities = append(entities, a)
	}
	writeRows(t, s, "entities", entities)
	r, err := s.Observe(t.Context(), nil)
	if err != nil {
		t.Fatal(err)
	}
	clock, pos := r.Tracks["world"], r.Tracks["position"]
	if clock.MinIntervalMS != 8 || clock.MaxIntervalMS != 214 ||
		!slices.Equal(clock.Segments, []observation.Segment{{FirstMS: 100, LastMS: 136, Samples: 4}, {FirstMS: 350, LastMS: 364, Samples: 2}}) {
		t.Fatal(clock)
	}
	if pos.MinIntervalMS != 12 || pos.Samples != 5 || len(pos.Segments) != 3 || !slices.ContainsFunc(r.Gaps, func(g observation.Gap) bool { return g.Track == "position" && g.Window == 2 }) {
		t.Fatal(pos, r.Gaps)
	}
}

func TestOrderAndGeneration(t *testing.T) {
	s := clockSource(t, 0, 50, 100)
	a := entityRow{ID: 7, Owner: 1, Model: "CombatEntity", Duct: "Created", X: 7, Y: 5}
	b := a
	b.Window = 1
	b.Duct = "Deleted"
	deleted := uint32(45)
	b.Deleted = &deleted
	c := a
	c.Created = 50
	c.Window = 1
	c.X = 1
	facing := float32(0)
	c.Facing = &facing
	d := c
	d.Window = 2
	d.Duct = "Updated"
	stop, interrupted := float32(80), true
	d.Action = &actionRow{Type: 8, State: 2, Start: 52, Stop: &stop, Interrupted: &interrupted}
	writeRows(t, s, "entities", []entityRow{a, b, c, d})
	cmd := commandRow{Time: 40, Kind: "move", Issuer: 1, LocationX: 50, LocationY: 60, Units: []int32{7, 20}}
	later := cmd
	later.Time = 70
	later.Units = []int32{7}
	writeRows(t, s, "commands", []commandRow{cmd, later, later})
	writeRows(t, s, "events", []eventRow{{Time: 40, ID: 7, Kind: "lifeCycle"}, {Time: 46, ID: 7, Kind: "lifeCycle"}, {Time: 70, ID: 7, Kind: "lifeCycle"}})
	r, err := s.Observe(t.Context(), nil)
	if err != nil {
		t.Fatal(err)
	}
	if r.Tracks["position"].Samples != 3 || r.Tracks["facing"].Samples != 2 || r.Tracks["visibility"].Samples != 0 {
		t.Fatal(r.Tracks)
	}
	for _, track := range []string{"action", "action_start", "action_stop", "interruption"} {
		if tr := r.Tracks[track]; tr.Samples != 1 || tr.FirstMS != 100 || tr.MinIntervalMS != 0 {
			t.Fatal(track, tr)
		}
	}
	if tr := r.Tracks["commands"]; tr.MinIntervalMS != 30 || tr.Samples != 3 || r.Tracks["command_target"].Samples != 3 {
		t.Fatal(tr)
	}
	for table, expected := range map[string][]int{"commands": {1, 2, 2}, "events": {1, 0, 2}} {
		for j, want := range expected {
			row, err := s.Lookup(t.Context(), table, j+1)
			if err != nil || len(row.Objects) == 0 || row.Objects[0].Generation != want {
				t.Fatal("wrong object generation", row, err)
			}
			if table == "commands" {
				if _, ok := row.Values["worldX"]; ok || row.Values["location1X"] != float32(50) {
					t.Fatal("command confused with a position", row)
				}
				if j == 0 && (len(row.Objects) != 2 || row.Objects[1].Generation != 0) || j == 2 && row.Order != 2 {
					t.Fatal("lost source order or unknown unit", row)
				}
			}
		}
	}
	for i, w := range []struct{ generation, order int }{{1, 1}, {1, 1}, {2, 2}, {2, 1}} {
		row, err := s.Lookup(t.Context(), "entities", i+1)
		if err != nil || row.Row != i+1 || len(row.Objects) != 1 || row.Objects[0].Generation != w.generation || row.Order != w.order {
			t.Fatal(row, err)
		}
		if i == 2 && row.Values["facing"] != float32(0) {
			t.Fatal("lost zero-valued direction")
		}
	}
	for _, table := range []string{"../entities", "players", "unknown"} {
		if _, err := s.Lookup(t.Context(), table, 1); err == nil {
			t.Fatal("unexpected lookup", table)
		}
	}
	if _, err := s.Lookup(t.Context(), "entities", 5); err == nil {
		t.Fatal("accepted invalid row")
	}
	bytes, err := json.Marshal(r)
	if err != nil || strings.Contains(string(bytes), "parquet") || strings.Contains(string(bytes), "Facts") {
		t.Fatal("unsafe inspect output", err)
	}
}

// Compare two independently measured source exports. The change cases write
// only small, controlled projections into a temporary test directory.
func TestRealStateExports(t *testing.T) {
	for _, tc := range []struct {
		key                                           string
		n, first, last, minStep, maxStep              int64
		commands, events, positions, actions, targets int64
		firstMask, commandStep                        int64
		actionRow                                     int
	}{
		{"AOE_PLAYBACK_KOTD4", 1893, 4946, 1909997, 468, 1018, 6240, 10787, 3435946, 192664, 4743, 4946, 191, 22},
		{"ACADEMY_DES05_CANCEL", 1801, 1040, 1802424, 546, 1040, 7499, 7924, 5699643, 164040, 4746, 104, 104, 73},
	} {
		t.Run(tc.key, func(t *testing.T) {
			dir := os.Getenv(tc.key)
			if dir == "" {
				t.Skip("set " + tc.key + " to the authorized SAGE export")
			}
			s := &Source{Files: map[string]string{}}
			for _, name := range []string{"world", "players", "entities", "events", "commands", "map", "fow"} {
				s.Files[name+".parquet"] = filepath.Join(dir, name+".parquet")
			}
			commands := &Source{Files: map[string]string{
				"world.parquet": s.Files["world.parquet"], "commands.parquet": s.Files["commands.parquet"],
			}}
			cases := map[int]string{2: "null"}
			if tc.key == "AOE_PLAYBACK_KOTD4" {
				cases[1527] = "[]"
			}
			for n, want := range cases {
				row, err := commands.Lookup(t.Context(), "commands", n)
				if err != nil {
					t.Fatal(err)
				}
				value, ok := row.Values["unitIds.list.element"]
				got, err := json.Marshal(value)
				if !ok || err != nil || string(got) != want {
					t.Errorf("commands row %d: got %s, want %s", n, got, want)
				}
			}
			eventRowNumber, entityRowNumber := 36, 206220
			if tc.key == "ACADEMY_DES05_CANCEL" {
				eventRowNumber, entityRowNumber = 32, 209913
			}
			event, err := s.Lookup(t.Context(), "events", eventRowNumber)
			if err != nil {
				t.Fatal(err)
			}
			entity, err := s.Lookup(t.Context(), "entities", entityRowNumber)
			if err != nil {
				t.Fatal(err)
			}
			if len(event.Objects) != 1 || len(entity.Objects) != 1 || event.Objects[0].ID >= -1 ||
				event.Objects[0].ID != entity.Objects[0].ID || entity.Objects[0].Generation != 1 ||
				event.Objects[0].Generation != entity.Objects[0].Generation {
				t.Errorf("signed reference mismatch at event %d and entity %d", eventRowNumber, entityRowNumber)
			}
			players, err := parquet.ReadFile[playerRow](s.Files["players.parquet"])
			if err != nil {
				t.Fatal("cannot read player reference")
			}
			reduced := &Source{Files: map[string]string{"world.parquet": s.Files["world.parquet"]}}
			players = slices.DeleteFunc(players, func(p playerRow) bool { return p.Window == 10 && p.ID == 1 })
			writeRows(t, reduced, "players", players)
			part, err := reduced.Observe(t.Context(), nil)
			if err != nil {
				t.Fatal(err)
			}
			if part.Tracks["players"].Samples != tc.n*3-1 || !slices.ContainsFunc(part.Gaps, func(g observation.Gap) bool {
				return g.Track == "players" && strings.Contains(g.Reason, "玩家 1 ") && g.Window == 10 && g.FirstMS == part.Facts.Clock[10] && g.LastMS == g.FirstMS
			}) {
				t.Error("missing single-player gap at window 10")
			}
			r, err := s.Observe(t.Context(), nil)
			if err != nil {
				t.Fatal(err)
			}
			w := r.Tracks["world"]
			if w.Samples != tc.n || w.FirstMS != tc.first || w.LastMS != tc.last || w.MinIntervalMS != tc.minStep || w.MaxIntervalMS != tc.maxStep || len(w.Segments) != 1 {
				t.Fatal(w)
			}
			if r.Tracks["fow_mask"].FirstMS != tc.firstMask || r.Tracks["commands"].MinIntervalMS != tc.commandStep || r.Tracks["events"].MinIntervalMS != 13 {
				t.Fatal("lost independent track clock")
			}
			for track, want := range map[string]int64{
				"players": tc.n * 3, "commands": tc.commands, "events": tc.events,
				"position": tc.positions, "action": tc.actions, "command_target": tc.targets,
				"visibility": 0, "facing": 0, "action_start": 0, "action_stop": 0, "interruption": 0,
			} {
				if v, ok := r.Tracks[track]; !ok || v.Samples != want {
					t.Errorf("track %s: %d, want %d", track, v.Samples, want)
				}
			}
			row, err := s.Lookup(t.Context(), "entities", tc.actionRow)
			if err != nil || row.AtMS != tc.first || row.Window != 0 || row.Values["currentAction.type"] == nil || row.Values["worldX"] == nil || len(row.Objects) == 0 || row.Objects[0].Generation != 1 {
				t.Fatalf("action source row %d: %v", tc.actionRow, err)
			}
			if _, found := row.Values["location1X"]; found {
				t.Fatal("command coordinates in world observation")
			}
			checkActionSource(t, s.Files["entities.parquet"], row)
			for _, name := range []string{"position", "action"} {
				tr := r.Tracks[name]
				if tr.FirstMS != tc.first || tr.LastMS != tc.last || tr.MinIntervalMS != tc.minStep || tr.MaxIntervalMS != tc.maxStep || len(tr.Segments) != 1 {
					t.Fatalf("incorrect %s observation clock", name)
				}
			}
			if tc.key == "ACADEMY_DES05_CANCEL" {
				if !slices.ContainsFunc(r.Gaps, func(g observation.Gap) bool {
					return g.Track == "commands" && strings.Contains(g.Reason, "38/7499") && strings.Contains(g.Reason, "unknowncommand")
				}) {
					t.Error("lost unrecognized command count")
				}
				if !slices.ContainsFunc(r.Facts.Transients, func(v engine.Life) bool { return v.Row == 3187281 && v.Created == 1008202 && v.Deleted == 1009021 }) {
					t.Fatal("lost short-lived object")
				}
			}
			world, err := parquet.ReadFile[worldRow](s.Files["world.parquet"])
			if err != nil {
				t.Fatal("cannot read clock reference")
			}
			for i, src := range world {
				if int64(src.Time) != r.Facts.Clock[i] || int(src.Window) != i {
					t.Fatalf("clock at source row %d", i+1)
				}
			}
			bad := &Source{Files: map[string]string{}}
			world[5], world[6] = world[6], world[5]
			writeRows(t, bad, "world", world)
			wantIssue(t, bad, "world", "sage:windowId", 6, 6)
			type windowOnly struct {
				Window uint32 `parquet:"sage:windowId"`
			}
			ids, err := parquet.ReadFile[windowOnly](s.Files["world.parquet"])
			if err != nil {
				t.Fatal("cannot read window reference")
			}
			writeRows(t, bad, "world", ids)
			if i := wantIssue(t, bad, "world", "time", 0, 0); i.EndWindow != len(world)-1 {
				t.Fatal(i)
			}
		})
	}
}

// Read a typed projection independently of scan's selected-column layout.
func checkActionSource(t *testing.T, path string, row observation.Record) {
	t.Helper()
	type referenceAction struct {
		Type  *int16 `parquet:"type,optional"`
		State *int8  `parquet:"state,optional"`
	}
	type referenceEntity struct {
		X      *float32         `parquet:"worldX,optional"`
		Y      *float32         `parquet:"worldY,optional"`
		Action *referenceAction `parquet:"currentAction,optional"`
	}
	f, err := os.Open(path)
	if err != nil {
		t.Fatal("cannot open entity reference")
	}
	defer f.Close()
	reader := parquet.NewGenericReader[referenceEntity](f)
	defer reader.Close()
	rows := make([]referenceEntity, row.Row)
	if n, err := reader.Read(rows); n != row.Row || err != nil {
		t.Fatal("cannot read entity reference")
	}
	v := rows[row.Row-1]
	if v.X == nil || v.Y == nil || v.Action == nil || v.Action.Type == nil || v.Action.State == nil ||
		row.Values["worldX"] != *v.X || row.Values["worldY"] != *v.Y ||
		row.Values["currentAction.type"] != int(*v.Action.Type) || row.Values["currentAction.state"] != int(*v.Action.State) {
		t.Fatalf("position or action differs at entity row %d", row.Row)
	}
}

func TestNullableLists(t *testing.T) {
	s := clockSource(t, 0, 10)
	type nullableCommand struct {
		Time    uint32   `parquet:"worldTime"`
		Kind    string   `parquet:"sage:modelType"`
		Issuer  uint32   `parquet:"issuer"`
		X       float32  `parquet:"location1X"`
		Y       float32  `parquet:"location1Y"`
		Units   []*int32 `parquet:"unitIds,list,optional"`
		Targets []int32  `parquet:"targetIds,list"`
	}
	id := int32(9)
	writeRows(t, s, "commands", []nullableCommand{
		{Time: 1, Kind: "move", Issuer: 1},
		{Time: 2, Kind: "move", Issuer: 1, Units: []*int32{}},
		{Time: 3, Kind: "move", Issuer: 1, Units: []*int32{nil}},
		{Time: 4, Kind: "move", Issuer: 1, Units: []*int32{&id, nil, &id}},
	})
	for i, want := range []string{"null", "[]", "[null]", "[9,null,9]"} {
		row, err := s.Lookup(t.Context(), "commands", i+1)
		if err != nil {
			t.Fatal(err)
		}
		got, _ := json.Marshal(row.Values["unitIds.list.element"])
		targets, _ := json.Marshal(row.Values["targetIds.list.element"])
		if string(got) != want || string(targets) != "[]" || row.Values["waypoints.list.element"] != nil || len(row.Objects) != []int{0, 0, 0, 2}[i] {
			t.Errorf("row %d: unitIds %s, want %s; targetIds %s", i+1, got, want, targets)
		}
	}
	r, err := s.Observe(t.Context(), nil)
	if err != nil {
		t.Fatal(err)
	}
	if r.Facts.Events[0].Units != nil || r.Facts.Events[1].Units == nil || !slices.Equal(r.Facts.Events[3].Units, []int{9, 9}) {
		t.Error("lost null versus empty unit list or created phantom unit")
	}
}

type playerRow struct {
	Window uint32   `parquet:"sage:windowId"`
	ID     int8     `parquet:"id"`
	Age    *float32 `parquet:"currentAge,optional"`
	Pop    *float32 `parquet:"population,optional"`
	Max    *float32 `parquet:"maxPop,optional"`
	Civ    *float32 `parquet:"civilianPop,optional"`
	Mil    *float32 `parquet:"militaryPop,optional"`
	Food   *float32 `parquet:"food,optional"`
	Wood   *float32 `parquet:"wood,optional"`
	Gold   *float32 `parquet:"gold,optional"`
	Stone  *float32 `parquet:"stone,optional"`
}

func TestPerPlayerGaps(t *testing.T) {
	s := clockSource(t, 0, 11, 20, 30, 45, 55)
	n := float32(1)
	var rows []playerRow
	for i := range 6 {
		for _, side := range []int8{1, 2} {
			if side == 1 && i != 1 && i != 4 {
				continue
			}
			rows = append(rows, playerRow{uint32(i), side, &n, &n, &n, &n, &n, &n, &n, &n, &n})
		}
	}
	writeRows(t, s, "players", rows)
	writeRows(t, s, "entities", []entityRow{{Window: 2, Owner: 1, ID: 1, Duct: "Created", Model: "CombatEntity"}})
	r, err := s.Observe(t.Context(), nil)
	if err != nil {
		t.Fatal(err)
	}
	if r.Tracks["players"].Samples != 8 || r.PlayerRows[[2]int{2, 1}] != 0 || r.PlayerRows[[2]int{2, 2}] == 0 {
		t.Fatal("player evidence changed")
	}
	for _, name := range []string{"entities", "position"} {
		tr := r.Tracks[name]
		if tr.Samples != 1 || tr.FirstMS != 20 || tr.LastMS != 20 ||
			!slices.ContainsFunc(r.Gaps, func(g observation.Gap) bool {
				return g.Track == name && g.Window == 0 && g.FirstMS == 0 && g.LastMS == 11
			}) ||
			!slices.ContainsFunc(r.Gaps, func(g observation.Gap) bool {
				return g.Track == name && g.Window == 3 && g.FirstMS == 30 && g.LastMS == 55
			}) {
			t.Errorf("%s missing leading or trailing gap", name)
		}
	}
	for _, g := range []struct {
		window      int
		first, last int64
	}{{0, 0, 0}, {2, 20, 30}, {5, 55, 55}} {
		if !slices.ContainsFunc(r.Gaps, func(gap observation.Gap) bool {
			return gap.Track == "players" && strings.Contains(gap.Reason, "玩家 1 ") && gap.Window == g.window && gap.FirstMS == g.first && gap.LastMS == g.last
		}) {
			t.Errorf("missing player gap at window %d", g.window)
		}
	}
}

func TestSignedClockAndLimits(t *testing.T) {
	s := clockSource(t, 0, 1<<31, 1<<32-1)
	r, err := s.Observe(t.Context(), nil)
	if err != nil || r.Tracks["world"].LastMS != 1<<32-1 {
		t.Fatal("unsigned clock truncated", err)
	}
	writeRows(t, s, "world", []struct {
		Window uint32 `parquet:"sage:windowId"`
		Time   int32  `parquet:"time"`
	}{{0, 0}, {1, -1}})
	if issue := wantIssue(t, s, "world", "time", 2, 1); issue.FirstMS != -1 || issue.Reason != "negative game time" {
		t.Fatal(issue)
	}
	d := s.decoder()
	err = d.scan(t.Context(), schema{"world", tables[0].fields, 1})
	var issue *observation.Issue
	if !errors.As(err, &issue) || issue.Reason != "invalid table size" {
		t.Fatal(err)
	}
}

// An observed negative identifier can represent a real transient object.
// Keep the unavailable reference marker, mirrors and ambiguous boundaries
// unresolved. A null object field does not create an object at all.
func TestSignedObjectReferences(t *testing.T) {
	s := clockSource(t, 10, 20, 30)
	death := uint32(20)
	writeRows(t, s, "entities", []entityRow{
		{Window: 0, ID: -9, Duct: "Created"},
		{Window: 0, ID: -1, Duct: "Created"},
		{Window: 0, ID: -8, Duct: "Created", Dopple: true},
		{Window: 1, ID: -9, Duct: "Deleted", Deleted: &death},
		{Window: 1, ID: -9, Duct: "Created", Created: 20},
		{Window: 2, ID: -9, Duct: "Updated", Created: 20},
	})
	mirror := int32(-8)
	writeRows(t, s, "events", []eventRow{
		{Time: 5, Kind: "lifeCycle", ID: -9},
		{Time: 5, Kind: "lifeCycle", ID: -1, Object: &mirror},
		{Time: 20, Kind: "lifeCycle", ID: -9},
		{Time: 26, Kind: "lifeCycle", ID: -9},
		{Time: 31, Kind: "lifeCycle", ID: -9},
	})
	for i, want := range [][]int{{1}, {0, 0}, {0}, {2}, {0}} {
		row, err := s.Lookup(t.Context(), "events", i+1)
		if err != nil || len(row.Objects) != len(want) {
			t.Fatalf("event %d incorrect reference count: %v", i+1, err)
		}
		for j, gen := range want {
			if row.Objects[j].Generation != gen {
				t.Errorf("event %d reference %d: generation %d, want %d", i+1, j, row.Objects[j].Generation, gen)
			}
		}
	}
}
