package ingest

import (
	"context"
	"crypto/sha256"
	"errors"
	"fmt"
	"io"
	"maps"
	"os"
	"path/filepath"
	"testing"
)

func fileDigest(t *testing.T, path string) string {
	t.Helper()
	f, err := os.Open(path)
	if err != nil {
		t.Fatal("cannot open local input")
	}
	defer f.Close()
	h := sha256.New()
	if _, err := io.Copy(h, f); err != nil {
		t.Fatal("cannot hash local input")
	}
	return fmt.Sprintf("%x", h.Sum(nil))
}

// Authorized originals and manifests stay on the test host. Avoid writing
// paths, per-file hashes or match identifiers to test output.
func TestLocalMaterial(t *testing.T) {
	raw, archive := os.Getenv("AOE2_NEW_RECORDING"), os.Getenv("ACADEMY_E2E_ZIP")
	a, b := os.Getenv("AOE_PLAYBACK_KOTD4"), os.Getenv("ACADEMY_DES05_CANCEL")
	if raw == "" || archive == "" || a == "" || b == "" {
		t.Skip("set AOE2_NEW_RECORDING, ACADEMY_E2E_ZIP, AOE_PLAYBACK_KOTD4 and ACADEMY_DES05_CANCEL")
	}
	plain, zipped := openInput(t, raw), openInput(t, archive)
	original := fileDigest(t, raw)
	if plain.RecordingSHA256 != original || plain.TransportSHA256 != original ||
		zipped.TransportSHA256 != fileDigest(t, archive) || zipped.TransportSHA256 == original ||
		zipped.RecordingSHA256 != original || plain.Digest != zipped.Digest ||
		plain.Digest != digest([]byte("match.aoe2record:"+original+"\n")) {
		t.Fatal("wrong transport or recording identity")
	}

	for _, src := range []*Source{plain, zipped} {
		ctx, cancel := context.WithCancel(t.Context())
		x, r, err := src.DecodeContext(ctx, func(done, total int64) {
			if done > total/2 {
				cancel()
			}
		})
		cancel()
		if x != nil || r != nil || !errors.Is(err, context.Canceled) {
			t.Fatal("late cancellation published output")
		}
		x, r, err = src.Decode()
		if err != nil || r.SourceSHA256 != original || r.Build != 188329 || r.SaveCode != 0x44e666 ||
			r.InitialMap == nil || !r.Postgame || x.ID != plain.Digest || x.CommandEnd != int64(r.ClockMS) ||
			len(x.Frames) > 0 || len(x.Transients) > 0 || len(x.Clock) > 0 || len(x.Tracks) != 1 ||
			len(x.Events) != len(r.Timeline) || x.Tracks["commands"] != int64(len(r.Timeline)) {
			t.Fatal("recording projection diverged or invented entity states")
		}
		for i, c := range r.Timeline {
			event := x.Events[i]
			if event.Row != i+1 || event.Kind != c.Kind || event.At != int64(c.TimeMS) || event.ByteOffset != c.Offset ||
				event.ByteLength != c.Length || c.Kind == "unknown" && event.Side != -1 {
				t.Fatal("lost packet ordering, evidence span or attribution")
			}
		}
	}

	seen := map[string]bool{plain.Digest: true}
	for _, path := range []string{a, b} {
		src, copy := openInput(t, path), openInput(t, path)
		if src.Format != "sage" || src.Digest != copy.Digest || seen[src.Digest] || src.TransportSHA256 != "" ||
			src.RecordingSHA256 != "" || !maps.Equal(src.SHA256, copy.SHA256) {
			t.Fatal("wrong state identity or collision")
		}
		seen[src.Digest] = true
		h := sha256.New()
		count := 0
		for _, name := range []string{"world.parquet", "players.parquet", "events.parquet", "commands.parquet", "entities.parquet", "map.parquet", "fow.parquet", "research-states.parquet", "masters.parquet", "settings.parquet", "strings.parquet", "descriptor.json"} {
			file := filepath.Join(path, name)
			if _, err := os.Stat(file); errors.Is(err, os.ErrNotExist) {
				continue
			}
			count++
			sum := fileDigest(t, file)
			if src.SHA256[name] != sum {
				t.Fatal("changed table")
			}
			fmt.Fprintf(h, "%s:%s\n", name, sum)
		}
		if len(src.SHA256) != count || fmt.Sprintf("%x", h.Sum(nil)) != src.Digest {
			t.Fatal("manifest mismatch")
		}
	}
}
