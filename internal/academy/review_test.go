package academy

import (
	"os"
	"path/filepath"
	"reflect"
	"testing"
)

func TestReviewFromStoredFacts(t *testing.T) {
	dir := t.TempDir()
	service, err := Open(dir)
	if err != nil {
		t.Fatal(err)
	}
	defer service.Close()
	path := filepath.Join(dir, "input.aoe2record")
	if err := os.WriteFile(path, syntheticRecording(t, 188329, 0x44e666), 0600); err != nil {
		t.Fatal(err)
	}
	first, err := service.Import(path)
	if err != nil {
		t.Fatal(err)
	}
	// Review and evidence recovery use stored facts, not another replay pass.
	if err := os.Rename(filepath.Join(dir, "sources"), filepath.Join(dir, "detached")); err != nil {
		t.Fatal(err)
	}
	q, err := service.ReviewQueue(first.ID, 10000, true)
	if err != nil {
		t.Fatal(err)
	}
	c := q.Queue.Counts
	if !q.Queue.Mock || c.Items != 1 || c.RawUnknownCommands != 1 || c.UnlinkedActions != 1 || c.UnresolvedPatterns != 0 {
		t.Fatal(c)
	}
	for _, width := range []int64{10000, 100, 20000} {
		next, err := service.ReviewQueue(first.ID, width, width == 10000)
		if err != nil || !reflect.DeepEqual(q.Queue, next.Queue) {
			t.Fatal("block-dependent review", width, err)
		}
	}
	item := q.Queue.Items[0]
	sel, err := q.Clip(item.ID, 0)
	if err != nil || len(sel.Evidence) != 1 || sel.Evidence[0].Ref != item.Evidence[0] || sel.From != sel.To || sel.From != 100 {
		t.Fatal("lost source", err)
	}
	if _, err := q.Clip("missing", 100); err == nil {
		t.Fatal("accepted a missing item")
	}
	if _, err := service.ReviewQueue(first.ID, 99, true); err == nil {
		t.Fatal("accepted an invalid block size")
	}
}
