package main

import (
	"bytes"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/academy"
	"github.com/YJM1024/aoe2-academy/internal/playback"
	"github.com/YJM1024/aoe2-academy/internal/viewer"
	"github.com/parquet-go/parquet-go"
)

// Use a tiny independent export with no player or command tables. The viewer
// must be able to open the packed result after the original tables disappear.
func sampleObservations(t *testing.T) string {
	t.Helper()
	dir := t.TempDir()
	type tile struct {
		X         int32 `parquet:"x"`
		Y         int32 `parquet:"y"`
		Elevation uint8 `parquet:"elevationLevel"`
		Terrain   uint8 `parquet:"terrainType"`
	}
	type clock struct {
		Window uint32 `parquet:"sage:windowId"`
		Time   uint32 `parquet:"time"`
	}
	type entity struct {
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
	var times []clock
	var rows []entity
	for i := uint32(0); i < 64; i++ {
		times = append(times, clock{i, 1000 + i*1100})
		rows = append(rows, entity{Window: i, Model: "CombatEntity", Duct: "Updated", ID: 55, Master: 12, RefMaster: 12, Owner: 1, X: float32(i) / 64, Y: 0.5, State: 2})
	}
	for _, err := range []error{
		parquet.WriteFile(filepath.Join(dir, "map.parquet"), []tile{{0, 0, 2, 14}}),
		parquet.WriteFile(filepath.Join(dir, "world.parquet"), times),
		parquet.WriteFile(filepath.Join(dir, "entities.parquet"), rows),
	} {
		if err != nil {
			t.Fatal(err)
		}
	}
	return dir
}

func TestStandaloneReplay(t *testing.T) {
	src := sampleObservations(t)
	root := t.TempDir()
	dest := filepath.Join(root, "saved.aoeobs")
	var report academy.SourceReport
	var output bytes.Buffer
	inspect := []string{"inspect", "-source", src}
	pack := []string{"pack", "-source", src, "-out", dest}
	for _, args := range [][]string{inspect, pack} {
		output.Reset()
		if err := run(args, &output); err != nil {
			t.Fatal(err)
		}
		var got academy.SourceReport
		if json.Unmarshal(output.Bytes(), &got) != nil || got.Windows != 64 || got.Commands != nil || got.Kind != "sage" || len(got.Digest) != 64 || got.EndVerified {
			t.Fatalf("unexpected capabilities %s", output.String())
		}
		if report.Digest != "" && report.Digest != got.Digest {
			t.Fatal("changed source identity")
		}
		report = got
	}
	for _, args := range [][]string{pack, {"pack", "-source", src}, {"inspect", "-source", src, "-out", dest}, {"pack", "-source", src, "-out", dest + ".txt"}, {"pack", "-source", example(t), "-out", dest + "-broken.aoeobs"}} {
		if run(args, &output) == nil {
			t.Fatalf("expected failure for %v", args)
		}
	}
	if files, err := os.ReadDir(root); err != nil || len(files) != 1 {
		t.Fatalf("unexpected files after failure: %v, %v", files, err)
	}
	if err := os.Rename(src, src+"-moved"); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(root, "index.html"), []byte("home"), 0600); err != nil {
		t.Fatal(err)
	}
	load := func() http.Handler {
		t.Helper()
		h, err := viewer.Handler(root, dest, "")
		if err != nil {
			t.Fatal(err)
		}
		return h
	}
	fetch := func(h http.Handler, path string, status int) []byte {
		t.Helper()
		rec := httptest.NewRecorder()
		h.ServeHTTP(rec, httptest.NewRequest("GET", "http://127.0.0.1:8080"+path, nil))
		if rec.Code != status {
			t.Fatalf("%s: got %d want %d", path, rec.Code, status)
		}
		return rec.Body.Bytes()
	}
	h := load()
	var match struct {
		ID, Source      string
		Events, Players []any
	}
	if err := json.Unmarshal(fetch(h, "/api/match", 200), &match); err != nil || match.ID != report.Digest || match.Source != "archive" || len(match.Events)+len(match.Players) != 0 {
		t.Fatalf("match: %+v", match)
	}
	fetch(h, "/api/frame?ms=999", 400)
	fetch(h, "/api/frame?ms=70301", 400)
	fetch(h, "/api/frame?ms=1000&view=player", 403)
	fetch(h, "/saved.aoeobs", 404)
	check := func(h http.Handler, path string, ms int64, x float32) {
		t.Helper()
		var f playback.Frame
		if json.Unmarshal(fetch(h, path, 200), &f) != nil || f.AtMS != ms || len(f.Entities) != 1 || f.Entities[0].X != x {
			t.Fatalf("bad observation: %+v", f)
		}
	}
	check(h, "/api/frame?ms=70300", 70300, 63.0/64)
	check(h, "/api/frame?ms=2099", 1000, 0)
	b, err := os.ReadFile(dest)
	if err != nil {
		t.Fatal(err)
	}
	b[50] ^= 1 // first byte after the 48-byte header and single tile
	if err := os.WriteFile(dest, b, 0600); err != nil {
		t.Fatal(err)
	}
	broken := load()
	fetch(broken, "/api/frame?ms=1000", 500)
	check(broken, "/api/frame?ms=36200", 36200, 0.5)
	check(h, "/api/frame?ms=1000", 1000, 0)
	b[10] ^= 1
	if err := os.WriteFile(dest, b, 0600); err != nil {
		t.Fatal(err)
	}
	if _, err := viewer.Handler(root, dest, ""); err == nil {
		t.Fatal("accepted corrupted metadata")
	}
}

func TestInspectLocalRecording(t *testing.T) {
	src := os.Getenv("AOE2_NEW_RECORDING")
	if src == "" {
		t.Skip("set AOE2_NEW_RECORDING")
	}
	var output bytes.Buffer
	if err := run([]string{"inspect", "-source", src}, &output); err != nil {
		t.Fatal(err)
	}
	var r academy.SourceReport
	if json.Unmarshal(output.Bytes(), &r) != nil || r.Build != 188329 || r.Commands == nil || *r.Commands == 0 || r.Windows != 0 || r.Digest == r.RecordingSHA256 || !r.EndVerified {
		t.Fatal("unexpected capabilities")
	}
	dir := t.TempDir()
	if err := run([]string{"pack", "-source", src, "-out", filepath.Join(dir, "bad.aoeobs")}, &output); err == nil {
		t.Fatal("ordinary replay converted without observations")
	}
	if files, err := os.ReadDir(dir); err != nil || len(files) != 0 {
		t.Fatal("partial file")
	}
}
