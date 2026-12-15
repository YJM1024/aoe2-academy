package main

import (
	"bytes"
	"encoding/json"
	"os"
	"path/filepath"
	"reflect"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

func TestReviewQueueCLI(t *testing.T) {
	store := t.TempDir()
	runJSON := func(v any, args ...string) {
		t.Helper()
		var data bytes.Buffer
		if err := run(append(args, "-store", store), &data); err != nil {
			t.Fatal(err)
		}
		if err := json.Unmarshal(data.Bytes(), v); err != nil {
			t.Fatal(err)
		}
	}
	var in struct{ ID string }
	runJSON(&in, "import", "-source", example(t))
	cmd := []string{"review-queue", "-match", in.ID}
	var summary map[string]json.RawMessage
	runJSON(&summary, cmd...)
	if summary["Counts"] == nil || summary["Items"] != nil {
		t.Fatal("summary must omit full queue")
	}
	for _, extra := range [][]string{{"-section", "invalid"}, {"-point", "missing"}, {"-point", "missing", "-section", "all"}, {"-pad", "-1"}, {"-block-ms", "60001"}} {
		if run(append(append([]string{"review-queue", "-match", in.ID, "-store", store}, extra...), "-fresh"), &bytes.Buffer{}) == nil {
			t.Fatal("accepted invalid request", extra)
		}
	}
}

func TestReviewLocalRecording(t *testing.T) {
	path := os.Getenv("AOE2_NEW_RECORDING")
	if path == "" {
		t.Skip("set AOE2_NEW_RECORDING for real recording checks")
	}
	root := t.TempDir()
	var in struct{ ID string }
	cmd := func(v any, op string, args ...string) {
		t.Helper()
		var buf bytes.Buffer
		if err := run(append([]string{op, "-store", root}, args...), &buf); err != nil {
			t.Fatal(err)
		}
		if err := json.Unmarshal(buf.Bytes(), v); err != nil {
			t.Fatal(err)
		}
	}
	cmd(&in, "import", "-source", path)
	if err := os.Rename(filepath.Join(root, "sources"), filepath.Join(root, "detached")); err != nil {
		t.Fatal(err)
	}
	var base engine.ReviewQueue
	cmd(&base, "review-queue", "-match", in.ID, "-section", "all")
	for _, width := range []string{"100", "20000"} {
		var next engine.ReviewQueue
		cmd(&next, "review-queue", "-match", in.ID, "-section", "all", "-fresh", "-block-ms", width)
		if !reflect.DeepEqual(base, next) {
			t.Fatalf("changed review at %s ms", width)
		}
	}
	checked := map[string]bool{}
	for _, item := range base.Items {
		if checked[item.Reason] {
			continue
		}
		var clip engine.ReviewClip
		cmd(&clip, "review-queue", "-match", in.ID, "-point", item.ID, "-pad", "0")
		if !reflect.DeepEqual(clip.Item, item) || len(clip.Evidence) != len(item.Evidence) || clip.Match != in.ID || !clip.Mock {
			t.Fatal("lost review evidence")
		}
		checked[item.Reason] = true
	}
	if base.Counts.Items != base.Counts.UnlinkedActions+base.Counts.UnresolvedPatterns || !base.Mock {
		t.Fatal("accounting mismatch")
	}
}
