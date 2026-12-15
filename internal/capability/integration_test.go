package capability_test

import (
	"bytes"
	"encoding/json"
	"os"
	"path/filepath"
	"slices"
	"testing"

	"github.com/parquet-go/parquet-go"

	"github.com/YJM1024/aoe2-academy/internal/capability"
	"github.com/YJM1024/aoe2-academy/internal/ingest"
	"github.com/YJM1024/aoe2-academy/internal/observation"
	"github.com/YJM1024/aoe2-academy/internal/sage"
)

type worldRow struct {
	Window uint32 `parquet:"sage:windowId"`
	At     uint32 `parquet:"time"`
}

func source(t *testing.T, path string) *ingest.Source {
	t.Helper()
	s, err := ingest.OpenContext(t.Context(), path, nil)
	if err != nil {
		t.Fatal("cannot read approved material")
	}
	t.Cleanup(s.Close)
	return s
}

func observe(t *testing.T, s *ingest.Source) *observation.Report {
	t.Helper()
	o, err := (&sage.Source{Digest: s.Digest, Files: s.Files}).Observe(t.Context(), nil)
	if err != nil {
		t.Fatal("cannot read observation tracks")
	}
	return o
}

func TestObservationSupport(t *testing.T) {
	dir := t.TempDir()
	if err := parquet.WriteFile(filepath.Join(dir, "world.parquet"), []worldRow{
		{0, 100}, {1, 112}, {2, 120}, {3, 136}, {4, 350}, {5, 364},
	}); err != nil {
		t.Fatal(err)
	}
	o := observe(t, source(t, dir))
	r := capability.FromState(o)
	verifyReadOnly(t, r)
	world := track(t, r, "world")
	if world.MinIntervalMS != 8 || world.MaxIntervalMS != 214 || len(world.Gaps) == 0 ||
		!slices.Equal(world.Segments, []capability.Segment{
			{FirstMS: 100, LastMS: 136, Samples: 4}, {FirstMS: 350, LastMS: 364, Samples: 2},
		}) {
		t.Fatal("lost real intervals or bridged a clock gap")
	}
	for _, tr := range r.Tracks {
		if tr.Name != "world" && (tr.Readable || tr.FirstMS != -1 || tr.LastMS != -1) {
			t.Fatalf("missing track acquired measurements: %s", tr.Name)
		}
	}
	if r.Key.Build != 0 || r.Key.SaveCode != 0 || r.Key.Rules != "unknown" {
		t.Fatal("unverified version assigned to export")
	}
	key := r.Key
	key.Build, key.SaveCode = 188329, 0x44e666
	if got, err := capability.Match(r, key); err == nil || got.Readable {
		t.Fatal("unknown version was treated as a wildcard")
	}
	o.Rules = "self-declared"
	if capability.FromState(o).Readable {
		t.Fatal("unverified rule binding admitted")
	}
	o.Rules = ""
	o.Tracks["position"] = o.Tracks["world"]
	if capability.FromState(o).Readable {
		t.Fatal("clock reused as position evidence")
	}
	o.Facts = nil
	if capability.FromState(o).Readable || capability.FromState(nil).Readable {
		t.Fatal("missing source projection admitted")
	}
}

// Local material is read-only. No identifying values are logged, including
// file names, manifest digests, original digests or private sample counts.
func TestRecordingSupportReal(t *testing.T) {
	path := os.Getenv("AOE2_NEW_RECORDING")
	if path == "" {
		t.Skip("AOE2_NEW_RECORDING is required for the controlled recording test")
	}
	s := source(t, path)
	_, rec, err := s.DecodeContext(t.Context(), nil)
	if err != nil || rec == nil || rec.SourceSHA256 != s.RecordingSHA256 {
		t.Fatal("cannot verify imported recording")
	}
	r := capability.FromRecording(*rec)
	verifyReadOnly(t, r)
	if r.Key.Build != 188329 || r.Key.SaveCode != 0x44e666 || r.SaveCodeHex != "0x44e666" ||
		!r.PostgameClockVerified || !track(t, r, "terrain").Readable || track(t, r, "position").Readable {
		t.Fatal("unexpected version or state claim")
	}
	clock := track(t, r, "stream_clock_ms")
	if clock.LastMS != int64(rec.ClockMS) || clock.Samples != int64(rec.Syncs) || clock.MinIntervalMS <= 0 ||
		clock.MinIntervalMS != int64(rec.MinIntervalMS) || clock.MaxIntervalMS != int64(rec.MaxIntervalMS) {
		t.Fatal("sync precision changed")
	}
	var known, targets int64
	for _, c := range rec.Timeline {
		if c.Kind != "unknown" {
			known++
			if c.Position != nil {
				targets++
			}
		}
	}
	commands := track(t, r, "commands")
	if known == 0 || targets == 0 || len(commands.Gaps) == 0 || commands.Samples != known ||
		track(t, r, "command_target").Samples != targets || known+int64(len(commands.Gaps)) != int64(len(rec.Timeline)) ||
		track(t, r, "command_packets").Samples != int64(len(rec.Timeline)) {
		t.Fatal("packet, unknown and target counts do not reconcile")
	}
	p, err := json.Marshal(r)
	if err != nil || bytes.Contains(p, []byte(s.RecordingSHA256)) || bytes.Contains(p, []byte(s.Digest)) {
		t.Fatal("unexpected source identifier in support inventory")
	}
}

func TestStateSupportReal(t *testing.T) {
	path := os.Getenv("AOE_PLAYBACK_KOTD4")
	if path == "" {
		t.Skip("AOE_PLAYBACK_KOTD4 is required for the controlled export test")
	}
	s := source(t, path)
	o := observe(t, s)
	r := capability.FromState(o)
	verifyReadOnly(t, r)
	if r.Key.Source != "sage" || r.PostgameClockVerified || track(t, r, "visibility").Readable ||
		!track(t, r, "position").Readable || !track(t, r, "fow_mask").Readable ||
		track(t, r, "command_target").Source == track(t, r, "position").Source {
		t.Fatal("export confused with orders, player sight or engine results")
	}
	for _, tr := range r.Tracks {
		sample := o.Tracks[tr.Name]
		if tr.Samples != sample.Samples || tr.MinIntervalMS != sample.MinIntervalMS ||
			tr.FirstMS != sample.FirstMS || tr.LastMS != sample.LastMS || tr.Source != sample.Source {
			t.Fatalf("projection changed %s evidence", tr.Name)
		}
	}
	// Read original times separately from the production state decoder.
	rows, err := parquet.ReadFile[worldRow](s.Files["world.parquet"])
	if err != nil || len(rows) < 2 {
		t.Fatal("cannot verify source times")
	}
	lo, hi := int64(rows[1].At)-int64(rows[0].At), int64(0)
	for i := 1; i < len(rows); i++ {
		dt := int64(rows[i].At) - int64(rows[i-1].At)
		lo, hi = min(lo, dt), max(hi, dt)
	}
	w := track(t, r, "world")
	if lo <= 0 || lo >= hi || w.MinIntervalMS != lo || w.MaxIntervalMS != hi || w.Samples != int64(len(rows)) {
		t.Fatal("world sampling does not match original read")
	}
}
