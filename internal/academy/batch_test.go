package academy

import (
	"bytes"
	"context"
	"errors"
	"io"
	"os"
	"path/filepath"
	"runtime"
	"slices"
	"strings"
	"testing"
)

func openBatchTest(t *testing.T, root string) *Service {
	t.Helper()
	s, err := Open(root)
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { s.Close() })
	return s
}

func batchRecording(t *testing.T, path string, build uint32) string {
	t.Helper()
	if err := os.WriteFile(path, syntheticRecording(t, build, 0x44e666), 0600); err != nil {
		t.Fatal(err)
	}
	return path
}

func batchFile(t *testing.T, root string) string {
	t.Helper()
	files, err := filepath.Glob(filepath.Join(root, "batches", "*.json"))
	if err != nil || len(files) != 1 {
		t.Fatal(files, err)
	}
	return files[0]
}

func TestBatchCancelResume(t *testing.T) {
	root, dir := t.TempDir(), t.TempDir()
	s := openBatchTest(t, root)
	paths := []string{
		batchRecording(t, filepath.Join(dir, "header.aoe2record"), 999999),
		batchRecording(t, filepath.Join(dir, "actions.aoe2record"), 188329),
		filepath.Join(dir, "missing.zip"),
	}
	ctx, cancel := context.WithCancel(t.Context())
	defer cancel()
	var events []string
	sum, err := s.ImportBatch(ctx, paths, BatchStart, func(p BatchProgress) error {
		events = append(events, p.State+p.Track)
		if p.Index == 2 && p.State == "waiting_analysis" {
			cancel()
		}
		return nil
	})
	want := []string{"parsing", "waiting_analysis", "succeededmetadata_only", "parsing", "waiting_analysis", "canceled"}
	if !errors.Is(err, context.Canceled) || !slices.Equal(events, want) || sum != (BatchSummary{Total: 3, Succeeded: 1, Canceled: 1, Pending: 1}) {
		t.Fatal(sum, err, events)
	}
	if matches, err := s.List(); err != nil || len(matches) != 1 {
		t.Fatal("canceled import published", matches, err)
	}
	if err := s.Close(); err != nil {
		t.Fatal(err)
	}
	s = openBatchTest(t, root)
	sum, err = s.ImportBatch(t.Context(), paths, BatchRetry, nil)
	if err != nil || sum.Skipped != 3 || sum.Canceled != 1 || sum.Pending != 1 {
		t.Fatal(sum, err)
	}
	var ready bool
	sum, err = s.ImportBatch(t.Context(), paths, BatchResume, func(p BatchProgress) error {
		if p.State == "succeeded" && p.Index == 2 && p.Track == "commands" {
			ready = true
		}
		return nil
	})
	if err != nil || !ready || sum != (BatchSummary{Total: 3, Succeeded: 2, Failed: 1, Skipped: 1}) {
		t.Fatal(sum, err)
	}
}

func TestBatchRetryInterrupted(t *testing.T) {
	dir := t.TempDir()
	paths := []string{filepath.Join(dir, "a.aoe2record"), filepath.Join(dir, "b.aoe2record")}
	s := openBatchTest(t, t.TempDir())
	sum, err := s.ImportBatch(t.Context(), paths, BatchStart, nil)
	if err != nil || sum.Failed != 2 {
		t.Fatal(sum, err)
	}
	for _, path := range paths {
		batchRecording(t, path, 188329)
	}
	sum, err = s.ImportBatch(t.Context(), paths, BatchRetry, func(p BatchProgress) error {
		return io.ErrClosedPipe
	})
	if !errors.Is(err, io.ErrClosedPipe) || sum.Pending != 1 || sum.Failed != 1 {
		t.Fatal(sum, err)
	}
	sum, err = s.ImportBatch(t.Context(), paths, BatchResume, nil)
	if err != nil || sum.Succeeded != 1 || sum.Failed != 1 || sum.Skipped != 1 {
		t.Fatal(sum, err)
	}
	var reused bool
	sum, err = s.ImportBatch(t.Context(), paths, BatchRetry, func(p BatchProgress) error {
		if p.Index == 2 && p.ReusedReport && p.ReusedFacts {
			reused = true
		}
		return nil
	})
	if err != nil || sum.Succeeded != 2 || sum.Skipped != 1 || !reused {
		t.Fatal(sum, err)
	}
}

func TestBatchLostCheckpointAfterCommit(t *testing.T) {
	root := t.TempDir()
	s := openBatchTest(t, root)
	path := batchRecording(t, filepath.Join(t.TempDir(), "one.aoe2record"), 188329)
	paths := []string{path}
	var file string
	sum, err := s.ImportBatch(t.Context(), paths, BatchStart, func(p BatchProgress) error {
		if p.State == "succeeded" {
			t.Fatal("success emitted before checkpoint")
		}
		if p.State == "waiting_analysis" {
			file = batchFile(t, root)
			if _, err := s.ImportBatch(t.Context(), paths, BatchStart, nil); err == nil {
				t.Fatal("concurrent writer accepted")
			}
			if err := os.Rename(file, file+".previous"); err != nil {
				t.Fatal(err)
			}
			if err := os.Mkdir(file, 0700); err != nil {
				t.Fatal(err)
			}
		}
		return nil
	})
	if !errors.Is(err, errBatchWrite) || sum.Pending != 1 {
		t.Fatal(sum, err)
	}
	if matches, err := s.List(); err != nil || len(matches) != 1 {
		t.Fatal(matches, err)
	}
	if err := os.Remove(file); err != nil {
		t.Fatal(err)
	}
	if err := os.Rename(file+".previous", file); err != nil {
		t.Fatal(err)
	}
	ctx, cancel := context.WithCancel(t.Context())
	defer cancel()
	sum, err = s.ImportBatch(ctx, paths, BatchResume, func(p BatchProgress) error {
		if p.State == "parsing" {
			cancel()
		}
		return nil
	})
	if !errors.Is(err, context.Canceled) || sum.Canceled != 1 {
		t.Fatal(sum, err)
	}
	batchRecording(t, path, 999999)
	if _, err := s.ImportBatch(t.Context(), paths, BatchResume, nil); err == nil {
		t.Fatal("cancellation erased the in-flight source binding")
	}
	batchRecording(t, path, 188329)
	for _, missing := range []bool{true, false} {
		_, err := s.ImportBatch(t.Context(), paths, BatchResume, func(p BatchProgress) error {
			if p.State != "parsing" {
				t.Fatal("source change accepted after validation", p)
			}
			if missing {
				return os.Remove(path)
			}
			batchRecording(t, path, 999999)
			return nil
		})
		if err == nil || !strings.Contains(err.Error(), "重新导入") {
			t.Fatal("source missing or changed during recovery", err)
		}
		batchRecording(t, path, 188329)
	}
	// An unavailable database can turn the next recovery into a failed
	// attempt. Even a subsequent -retry must preserve the original identity.
	sum, err = s.ImportBatch(t.Context(), paths, BatchResume, func(p BatchProgress) error {
		if p.State == "parsing" {
			return s.Close()
		}
		return nil
	})
	if err != nil || sum.Failed != 1 {
		t.Fatal(sum, err)
	}
	s = openBatchTest(t, root)
	batchRecording(t, path, 999999)
	if _, err := s.ImportBatch(t.Context(), paths, BatchRetry, nil); err == nil {
		t.Fatal("retry erased the in-flight source binding")
	}
	batchRecording(t, path, 188329)
	var result BatchProgress
	sum, err = s.ImportBatch(t.Context(), paths, BatchRetry, func(p BatchProgress) error {
		result = p
		return nil
	})
	if err != nil || sum.Succeeded != 1 || !result.ReusedReport {
		t.Fatal(sum, err, result)
	}
	if matches, err := s.List(); err != nil || len(matches) != 1 {
		t.Fatal("published a second source", matches, err)
	}
}

func TestBatchRejectStale(t *testing.T) {
	root, dir := t.TempDir(), t.TempDir()
	s := openBatchTest(t, root)
	paths := []string{filepath.Join(dir, "private-a.aoe2record"), batchRecording(t, filepath.Join(dir, "private-b.aoe2record"), 188329)}
	sum, err := s.ImportBatch(t.Context(), paths, BatchStart, nil)
	if err != nil || sum.Failed != 1 || sum.Succeeded != 1 {
		t.Fatal(sum, err)
	}
	file := batchFile(t, root)
	data, err := os.ReadFile(file)
	if err != nil || bytes.Contains(data, []byte("private-")) || bytes.Contains(data, []byte(dir)) {
		t.Fatal("unexpected checkpoint", err)
	}
	if stat, err := os.Stat(file); err != nil || runtime.GOOS != "windows" && stat.Mode().Perm()&0077 != 0 {
		t.Fatal("checkpoint permissions", err)
	}
	reject := func(db *Service, inputs []string, mode BatchMode) {
		t.Helper()
		_, err := db.ImportBatch(t.Context(), inputs, mode, func(p BatchProgress) error {
			t.Fatalf("unexpected processing: %+v", p)
			return nil
		})
		if err == nil || strings.Contains(err.Error(), dir) || !strings.Contains(err.Error(), "重新导入") {
			t.Fatal(err)
		}
	}
	batchRecording(t, paths[0], 999998)
	batchRecording(t, paths[1], 999999)
	reject(s, paths, BatchRetry)
	reject(s, paths, BatchResume)
	reject(s, []string{paths[1], paths[0]}, BatchRetry)
	reject(openBatchTest(t, t.TempDir()), paths, BatchRetry)
	batchRecording(t, paths[1], 188329)
	for _, broken := range [][]byte{data[:len(data)/2], bytes.Replace(data, []byte("failed"), []byte("pending"), 1), bytes.Repeat([]byte(" "), 2048)} {
		if err := os.WriteFile(file, broken, 0600); err != nil {
			t.Fatal(err)
		}
		reject(s, paths, BatchRetry)
	}
	if matches, err := s.List(); err != nil || len(matches) != 1 {
		t.Fatal(matches, err)
	}
}
