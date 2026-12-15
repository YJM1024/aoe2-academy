package playback

import (
	"bytes"
	"os"
	"path/filepath"
	"reflect"
	"testing"
	"time"
)

// Optional test over the local, content-addressed export store. Public output
// contains only counts, never the source contents or local absolute paths.
func TestObservationStore(t *testing.T) {
	root := os.Getenv("ACADEMY_OBSERVATION_STORE")
	if root == "" {
		t.Skip("set ACADEMY_OBSERVATION_STORE to a store with archived SAGE inputs")
	}
	entries, err := os.ReadDir(filepath.Join(root, "sources"))
	if err != nil {
		t.Fatal(err)
	}
	runs := 0
	for _, e := range entries {
		if !e.IsDir() || len(e.Name()) != 64 {
			continue
		}
		dir := filepath.Join(root, "sources", e.Name())
		if _, err := os.Stat(filepath.Join(dir, "world.parquet")); os.IsNotExist(err) {
			continue
		}
		runs++
		t.Run(e.Name()[:8], func(t *testing.T) {
			tl, err := Open(dir)
			if err != nil {
				t.Fatal(err)
			}
			start := time.Now()
			var buf bytes.Buffer
			if err := tl.WriteArchive(&buf, e.Name()); err != nil {
				t.Fatal(err)
			}
			encoded := time.Since(start)
			start = time.Now()
			a := readTestArchive(t, buf.Bytes())
			f, ok, err := a.At(a.info.FirstMS)
			if !ok || err != nil || f.Window != 0 {
				t.Fatalf("first window: %v", err)
			}
			first := time.Since(start)
			if a.SourceSHA256() != e.Name() || !reflect.DeepEqual(a.Info(), tl.Info()) {
				t.Fatal("wrong origin or map")
			}
			var entities int
			for i, ms := range tl.clock {
				compareArchiveAt(t, tl, a, ms)
				entities += len(tl.windows[i])
			}
			// Seek backwards across every block boundary, including gaps.
			for j := len(a.index) - 1; j >= 0; j-- {
				ms := int64(a.index[j].First)
				compareArchiveAt(t, tl, a, ms)
				compareArchiveAt(t, tl, a, ms-1)
			}
			t.Logf("range=%d..%d frames=%d entities=%d bytes=%d encoding=%s first_in_memory=%s", a.info.FirstMS, a.info.LastMS, a.info.Frames, entities, buf.Len(), encoded, first)
		})
	}
	if runs == 0 {
		t.Fatal("no export directories")
	}
	t.Logf("checked %d exports", runs)
}
