package main

import (
	"bytes"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/academy"
)

func TestBatchCLI(t *testing.T) {
	root, good := t.TempDir(), example(t)
	bad := filepath.Join(t.TempDir(), "private-repair")
	if err := os.Mkdir(bad, 0700); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(bad, "world.parquet"), []byte("private-broken"), 0600); err != nil {
		t.Fatal(err)
	}
	invoke := func(success bool, extra ...string) ([]academy.BatchProgress, academy.BatchSummary) {
		t.Helper()
		args := append([]string{"batch", "-store", root}, extra...)
		var buf bytes.Buffer
		err := run(append(args, good, bad, good), &buf)
		if (err == nil) != success || strings.Contains(buf.String(), "private-") || strings.Contains(buf.String(), good) {
			t.Fatal(err, buf.String())
		}
		lines := bytes.Split(bytes.TrimSpace(buf.Bytes()), []byte("\n"))
		var events []academy.BatchProgress
		for _, line := range lines[:len(lines)-1] {
			var event academy.BatchProgress
			if err := json.Unmarshal(line, &event); err != nil || event.Total != 3 {
				t.Fatal(err, event)
			}
			events = append(events, event)
		}
		var result struct{ Summary academy.BatchSummary }
		if err := json.Unmarshal(lines[len(lines)-1], &result); err != nil {
			t.Fatal(err)
		}
		return events, result.Summary
	}
	progress, sum := invoke(false)
	if sum != (academy.BatchSummary{Total: 3, Succeeded: 2, Failed: 1}) || len(progress) != 7 ||
		progress[2].Track != "observations" || progress[4].Error != "import_failed" ||
		progress[6].Match != progress[2].Match || !progress[6].ReusedReport {
		t.Fatal(sum, progress)
	}
	for _, name := range []string{"world.parquet", "players.parquet"} {
		data, err := os.ReadFile(filepath.Join(good, name))
		if err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(filepath.Join(bad, name), data, 0600); err != nil {
			t.Fatal(err)
		}
	}
	if err := os.WriteFile(filepath.Join(bad, "descriptor.json"), []byte("{}"), 0600); err != nil {
		t.Fatal(err)
	}
	progress, sum = invoke(false, "-resume")
	if len(progress) != 3 || sum.Skipped != 3 || sum.Failed != 1 {
		t.Fatal(sum, progress)
	}
	progress, sum = invoke(true, "-retry")
	if len(progress) != 5 || sum.Succeeded != 3 || sum.Skipped != 2 || !progress[0].Skipped || !progress[4].Skipped ||
		progress[3].Index != 2 || progress[3].Match == progress[0].Match || progress[3].ReusedReport {
		t.Fatal(sum, progress)
	}
	progress, sum = invoke(true, "-retry")
	if len(progress) != 3 || sum.Skipped != 3 {
		t.Fatal(sum, progress)
	}
	var list bytes.Buffer
	var matches []academy.Match
	if err := run([]string{"list", "-store", root}, &list); err != nil || json.Unmarshal(list.Bytes(), &matches) != nil || len(matches) != 2 {
		t.Fatal(matches, err)
	}
	for _, args := range [][]string{{"batch"}, {"batch", "-retry", "-resume", good}} {
		if run(args, &bytes.Buffer{}) == nil {
			t.Fatal("invalid options accepted", args)
		}
	}
}
