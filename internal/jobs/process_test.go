package jobs

import (
	"bytes"
	"context"
	"crypto/sha256"
	"errors"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"testing"
	"time"
)

// Spawn this very test binary as a separate CLI worker. It opens its own
// SQLite connections and hashes the actual file before binding the attempt.
func TestMain(m *testing.M) {
	if mode := os.Getenv("ACADEMY_JOBS_TEST_WORKER"); mode != "" {
		if err := workerProcess(mode, os.Getenv("ACADEMY_JOBS_TEST_DB"), os.Getenv("ACADEMY_JOBS_TEST_ID")); err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(1)
		}
		os.Exit(0)
	}
	os.Exit(m.Run())
}

func workerProcess(mode, path, id string) error {
	q, err := openDB(path)
	if err != nil {
		return err
	}
	defer q.db.Close()
	ctx := context.Background()
	j, err := q.Get(ctx, "owner", id)
	if err != nil {
		return err
	}
	if mode == "pin" {
		_, err = q.Snapshot(ctx, j, func(work context.Context) (string, error) {
			<-work.Done()
			return "", work.Err()
		})
		return err
	}
	out, err := q.Run(ctx, j, func(work context.Context) (Result, error) {
		data, err := os.ReadFile(j.Path)
		if err != nil {
			return Result{}, err
		}
		key := fmt.Sprintf("%x", sha256.Sum256(data))
		if _, err = q.Bind(work, j, key); err != nil {
			return Result{}, err
		}
		if err = q.Progress(work, j, "validating", 1, 2); err != nil {
			return Result{}, err
		}
		if mode == "hold" {
			for {
				_, err = os.Stat(path + ".release")
				if err == nil {
					break
				}
				if !errors.Is(err, os.ErrNotExist) {
					return Result{}, err
				}
				select {
				case <-work.Done():
					return Result{}, work.Err()
				case <-time.After(10 * time.Millisecond):
				}
			}
		}
		if mode == "cancel" {
			<-work.Done()
			// Deliberately return late success. The transaction must be barred.
		}
		return version(j.Owner, key), nil
	})
	if mode == "cancel" && errors.Is(err, context.Canceled) && out.State == "canceled" {
		return nil
	}
	if err != nil {
		return err
	}
	if out.State != "succeeded" || mode == "cancel" {
		return fmt.Errorf("unexpected result %s", out.State)
	}
	return nil
}

type workerCmd struct {
	cmd    *exec.Cmd
	output bytes.Buffer
}

func startWorker(t *testing.T, path string, j Job, mode string) *workerCmd {
	t.Helper()
	binary, err := os.Executable()
	ok(t, err)
	ctx, cancel := context.WithTimeout(t.Context(), 30*time.Second)
	child := &workerCmd{cmd: exec.CommandContext(ctx, binary)}
	child.cmd.Env = append(os.Environ(), "ACADEMY_JOBS_TEST_WORKER="+mode, "ACADEMY_JOBS_TEST_DB="+path, "ACADEMY_JOBS_TEST_ID="+j.ID)
	child.cmd.Stderr = &child.output
	child.cmd.Stdout = &child.output
	ok(t, child.cmd.Start())
	t.Cleanup(func() {
		cancel()
		if child.cmd.ProcessState == nil {
			_ = child.cmd.Wait()
		}
	})
	return child
}
func (w *workerCmd) wait(t *testing.T) {
	t.Helper()
	if err := w.cmd.Wait(); err != nil {
		t.Fatalf("worker: %v %s", err, w.output.String())
	}
}
func waitStage(t *testing.T, q *Queue, j Job, stage string) {
	t.Helper()
	until := time.Now().Add(10 * time.Second)
	for {
		current, err := q.Get(t.Context(), j.Owner, j.ID)
		ok(t, err)
		if current.State == "running" && current.Stage == stage {
			return
		}
		if (current.State != "running" && current.State != "queued") || time.Now().After(until) {
			t.Fatalf("waiting for %s, got %+v", stage, current)
		}
		time.Sleep(10 * time.Millisecond)
	}
}
func enqueueFile(t *testing.T, q *Queue, path string) Job {
	t.Helper()
	ok(t, os.WriteFile(path, []byte("equal content across separate paths"), 0600))
	j, err := q.Start(t.Context(), "owner", path, 30*time.Second)
	ok(t, err)
	return j
}

func TestProcessDuplicateIsSerialized(t *testing.T) {
	root := t.TempDir()
	path := filepath.Join(root, "local.sqlite")
	q := open(t, path)
	first := enqueueFile(t, q, filepath.Join(root, "original"))
	second := enqueueFile(t, q, filepath.Join(root, "renamed"))
	a := startWorker(t, path, first, "hold")
	waitStage(t, q, first, "validating")
	b := startWorker(t, path, second, "publish")
	waitStage(t, q, second, "waiting_duplicate")
	if versions(t, q) != 0 {
		t.Fatal("published while first worker was still validating")
	}
	ok(t, os.WriteFile(path+".release", nil, 0600))
	a.wait(t)
	b.wait(t)
	one, err := q.Get(t.Context(), first.Owner, first.ID)
	ok(t, err)
	two, err := q.Get(t.Context(), second.Owner, second.ID)
	ok(t, err)
	if one.Reused || !two.Reused || one.MaterialID != two.MaterialID || one.Key != two.Key || versions(t, q) != 1 {
		t.Fatal(one, two)
	}
}

func TestProcessCancelAndCrashRecovery(t *testing.T) {
	root := t.TempDir()
	path := filepath.Join(root, "local.sqlite")
	q := open(t, path)
	j := enqueueFile(t, q, filepath.Join(root, "input"))
	ctx := t.Context()
	worker := startWorker(t, path, j, "cancel")
	waitStage(t, q, j, "validating")
	canceled, err := q.Cancel(ctx, j.Owner, j.ID)
	ok(t, err)
	worker.wait(t)
	if canceled.State != "canceled" || versions(t, q) != 0 {
		t.Fatal(canceled)
	}

	retry, err := q.Retry(ctx, j.Owner, j.ID, 0)
	ok(t, err)
	crash := startWorker(t, path, retry, "hold")
	waitStage(t, q, retry, "validating")
	ok(t, crash.cmd.Process.Kill())
	if err = crash.cmd.Wait(); err == nil {
		t.Fatal("worker did not terminate abnormally")
	}
	reopened := open(t, path)
	interrupted, err := reopened.Get(ctx, j.Owner, j.ID)
	ok(t, err)
	if interrupted.State != "interrupted" || interrupted.Attempt != 2 || interrupted.Key == "" || versions(t, q) != 0 {
		t.Fatal(interrupted)
	}
	resumed, err := reopened.Retry(ctx, j.Owner, j.ID, 0)
	ok(t, err)
	startWorker(t, path, resumed, "publish").wait(t)
	final, err := reopened.Get(ctx, j.Owner, j.ID)
	ok(t, err)
	if final.State != "succeeded" || final.Attempt != 3 || final.Key != interrupted.Key || versions(t, q) != 1 {
		t.Fatal(final)
	}
	preflight := enqueueFile(t, q, filepath.Join(root, "another"))
	pin := startWorker(t, path, preflight, "pin")
	waitStage(t, q, preflight, "pinning")
	ok(t, pin.cmd.Process.Kill())
	if err := pin.cmd.Wait(); err == nil {
		t.Fatal("queueing process did not terminate abnormally")
	}
	orphan, err := reopened.Get(ctx, preflight.Owner, preflight.ID)
	ok(t, err)
	if orphan.Stage != "pinning" || orphan.State != "interrupted" || orphan.Key != "" {
		t.Fatal(orphan)
	}
}

func TestClaimIsExclusive(t *testing.T) {
	q, peer := pair(t)
	ctx := t.Context()
	j := start(t, q, "owner", 0)
	entered, release := make(chan struct{}), make(chan struct{})
	defer func() {
		select {
		case <-release:
		default:
			close(release)
		}
	}()
	done := make(chan error, 1)
	go func() {
		_, err := q.Run(ctx, j, func(work context.Context) (Result, error) {
			_, err := q.Bind(work, j, "same")
			close(entered)
			<-release
			return version(j.Owner, "same"), err
		})
		done <- err
	}()
	<-entered
	if _, err := peer.Run(ctx, j, func(context.Context) (Result, error) { panic("double claim") }); !errors.Is(err, ErrInvalidState) {
		t.Fatal(err)
	}
	if _, err := peer.Retry(ctx, j.Owner, j.ID, 0); !errors.Is(err, ErrInvalidState) {
		t.Fatal(err)
	}
	close(release)
	ok(t, <-done)
	if versions(t, q) != 1 {
		t.Fatal("unexpected publication count")
	}
}
