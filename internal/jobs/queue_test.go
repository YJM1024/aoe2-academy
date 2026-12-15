package jobs

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"fmt"
	"path/filepath"
	"slices"
	"strings"
	"sync"
	"sync/atomic"
	"testing"
	"time"

	_ "modernc.org/sqlite"
)

func openDB(path string) (*Queue, error) {
	db, err := sql.Open("sqlite", "file:"+path+"?_pragma=busy_timeout(10000)&_pragma=foreign_keys(1)&_txlock=immediate")
	if err != nil {
		return nil, err
	}
	if _, err = db.Exec(`PRAGMA journal_mode=WAL;
		CREATE TABLE IF NOT EXISTS versions (
			id INTEGER PRIMARY KEY AUTOINCREMENT, owner TEXT, digest TEXT, UNIQUE(owner,digest)
		)`); err != nil {
		db.Close()
		return nil, err
	}
	q, err := New(db)
	if err != nil {
		db.Close()
	}
	return q, err
}

func ok(t *testing.T, err error) {
	t.Helper()
	if err != nil {
		t.Fatal(err)
	}
}
func open(t *testing.T, path string) *Queue {
	t.Helper()
	q, err := openDB(path)
	ok(t, err)
	t.Cleanup(func() { ok(t, q.db.Close()) })
	return q
}
func pair(t *testing.T) (*Queue, *Queue) {
	t.Helper()
	path := filepath.Join(t.TempDir(), "queue.db")
	return open(t, path), open(t, path)
}
func start(t *testing.T, q *Queue, owner string, timeout time.Duration) Job {
	t.Helper()
	j, err := q.Start(t.Context(), owner, "private-fixture", timeout)
	ok(t, err)
	return j
}

// Exercise the caller-owned unique material write in the same SQLite transaction
// as the final event. No import, decoder or access behavior is inferred here.
func version(owner, key string) Result {
	return Result{Track: "commands", Playable: true, PendingAnalysis: true, Commit: func(tx *sql.Tx, res *Result) error {
		result, err := tx.Exec("INSERT INTO versions(owner,digest) VALUES(?,?) ON CONFLICT DO NOTHING", owner, key)
		if err != nil {
			return err
		}
		n, err := result.RowsAffected()
		if err != nil {
			return err
		}
		res.Reused = n == 0
		return tx.QueryRow("SELECT id FROM versions WHERE owner=? AND digest=?", owner, key).Scan(&res.MaterialID)
	}}
}
func run(t *testing.T, q *Queue, j Job, key string) Job {
	t.Helper()
	out, err := q.Run(t.Context(), j, func(ctx context.Context) (Result, error) {
		_, err := q.Bind(ctx, j, key)
		return version(j.Owner, key), err
	})
	ok(t, err)
	return out
}
func versions(t *testing.T, q *Queue) int {
	t.Helper()
	var n int
	ok(t, q.db.QueryRow("SELECT count(*) FROM versions").Scan(&n))
	return n
}
func states(j Job) []string {
	var states []string
	for _, e := range j.Events {
		states = append(states, e.State)
	}
	return states
}

func TestProgressHistoryAndOwnerBoundary(t *testing.T) {
	q, peer := pair(t)
	ctx := t.Context()
	j := start(t, q, "sensitive-owner", 0)
	if j.State != "queued" || j.Timeout != DefaultTimeout || j.Attempt != 1 || !filepath.IsAbs(j.Path) {
		t.Fatal(j)
	}
	for _, f := range []func(context.Context, string, string) (Job, error){peer.Get, peer.Cancel} {
		if _, err := f(ctx, "other", j.ID); !errors.Is(err, ErrNotFound) {
			t.Fatal(err)
		}
	}
	if _, err := peer.Retry(ctx, "other", j.ID, 0); !errors.Is(err, ErrNotFound) {
		t.Fatal(err)
	}
	if _, err := q.Bind(ctx, j, "sensitive-key"); !errors.Is(err, ErrInvalidState) {
		t.Fatal(err)
	}
	out, err := q.Run(ctx, j, func(work context.Context) (Result, error) {
		ok(t, q.Progress(work, j, "snapshot", 17, 21))
		if _, err := q.Bind(work, j, "sensitive-key"); err != nil {
			return Result{}, err
		}
		ok(t, q.Progress(work, j, "parsing", 3, 4))
		current, err := peer.Get(ctx, j.Owner, j.ID)
		ok(t, err)
		if current.State != "running" || current.Stage != "parsing" || current.Done != 3 || current.Total != 4 || current.Playable {
			t.Fatal(current)
		}
		ok(t, q.Progress(work, j, "validating", 0, 0))
		ok(t, q.Progress(work, j, "archiving", 3, 3))
		return version(j.Owner, "sensitive-key"), nil
	})
	ok(t, err)
	if !out.Playable || !out.PendingAnalysis || out.Track != "commands" || out.Reused ||
		!slices.Equal(states(out), []string{"queued", "snapshot", "parsing", "validating", "archiving", "publishing", "playable", "waiting_analysis", "succeeded"}) {
		t.Fatalf("%+v", out)
	}
	data, err := json.Marshal(out)
	ok(t, err)
	for _, private := range []string{j.Owner, j.Path, out.Key} {
		if strings.Contains(string(data), private) {
			t.Fatal("private job field in progress")
		}
	}
	final, err := peer.Cancel(ctx, j.Owner, j.ID)
	ok(t, err)
	if final.State != "succeeded" || final.MaterialID != out.MaterialID || len(final.Events) != len(out.Events) {
		t.Fatal(final)
	}
	if _, err := q.Retry(ctx, j.Owner, j.ID, 0); !errors.Is(err, ErrInvalidState) {
		t.Fatal(err)
	}
	reused := run(t, q, start(t, q, j.Owner, 0), out.Key)
	if !reused.Reused || reused.MaterialID != out.MaterialID {
		t.Fatal(reused)
	}
	other := run(t, q, start(t, q, "other", 0), out.Key)
	if other.Reused || other.MaterialID == out.MaterialID {
		t.Fatal(other)
	}
}

func TestMetadataOnlyAndPinnedRetry(t *testing.T) {
	q, peer := pair(t)
	ctx := t.Context()
	j := start(t, q, "owner", 0)
	j, err := q.Snapshot(ctx, j, func(context.Context) (string, error) { return "original", nil })
	ok(t, err)
	failed, err := peer.Run(ctx, j, func(work context.Context) (Result, error) {
		_, err := peer.Bind(work, j, "changed")
		return version(j.Owner, "changed"), err
	})
	if !errors.Is(err, ErrInputChanged) || failed.State != "failed" || failed.Error != "input_changed" || failed.Key != "original" || versions(t, q) != 0 {
		t.Fatalf("%+v %v", failed, err)
	}
	next, err := peer.Retry(ctx, j.Owner, j.ID, 0)
	ok(t, err)
	if _, err = q.Run(ctx, j, func(context.Context) (Result, error) { panic("old run") }); !errors.Is(err, ErrInvalidState) {
		t.Fatal(err)
	}
	out, err := q.Run(ctx, next, func(work context.Context) (Result, error) {
		_, err := q.Bind(work, next, "original")
		r := version(next.Owner, "original")
		r.Track, r.Playable, r.PendingAnalysis = "metadata_only", false, false
		return r, err
	})
	ok(t, err)
	if out.Attempt != 2 || out.State != "succeeded" || slices.Contains(states(out), "playable") || slices.Contains(states(out), "waiting_analysis") {
		t.Fatal(out)
	}
}

func TestCanceledAttemptCannotPublishOverRetry(t *testing.T) {
	q, peer := pair(t)
	ctx := t.Context()
	j := start(t, q, "owner", 0)
	entered := make(chan struct{})
	release := make(chan struct{})
	done := make(chan error, 1)
	var called atomic.Bool
	go func() {
		old, err := q.Run(ctx, j, func(work context.Context) (Result, error) {
			_, e := q.Bind(work, j, "same")
			close(entered)
			if e != nil {
				return Result{}, e
			}
			<-release
			return Result{Commit: func(*sql.Tx, *Result) error { called.Store(true); return nil }}, nil
		})
		if old.Attempt != 1 || old.State != "canceled" || old.MaterialID != "" || len(old.Events) != 4 {
			t.Errorf("late response claimed another attempt: %+v", old)
		}
		done <- err
	}()
	<-entered
	for range 2 {
		canceled, err := peer.Cancel(ctx, j.Owner, j.ID)
		ok(t, err)
		if canceled.State != "canceled" || len(canceled.Events) != 4 {
			t.Fatal(canceled)
		}
	}
	retry, err := peer.Retry(ctx, j.Owner, j.ID, 0)
	ok(t, err)
	success := run(t, peer, retry, "same")
	close(release)
	if err := <-done; !errors.Is(err, ErrInterrupted) || called.Load() {
		t.Fatal(err, called.Load())
	}
	current, err := q.Get(ctx, j.Owner, j.ID)
	ok(t, err)
	if success.MaterialID != current.MaterialID || current.Attempt != 2 || current.State != "succeeded" || versions(t, q) != 1 {
		t.Fatal(current)
	}
}

func TestTimeoutPanicAndRollback(t *testing.T) {
	q, peer := pair(t)
	ctx := t.Context()
	for _, which := range []string{"timeout", "worker_panic", "commit_panic", "commit_error", "cancel_commit", "no_binding"} {
		t.Run(which, func(t *testing.T) {
			var deadline time.Duration
			if which == "timeout" {
				deadline = 150 * time.Millisecond
			}
			j := start(t, q, "owner", deadline)
			caller, cancel := context.WithCancel(ctx)
			defer cancel()
			out, err := q.Run(caller, j, func(work context.Context) (Result, error) {
				r := version(j.Owner, "same")
				if which == "no_binding" {
					return r, nil
				}
				if _, err := q.Bind(work, j, "same"); err != nil {
					return Result{}, err
				}
				switch which {
				case "worker_panic":
					panic("sensitive-panic")
				case "timeout":
					<-work.Done()
					return r, nil
				}
				commit := r.Commit
				r.Commit = func(tx *sql.Tx, out *Result) error {
					if err := commit(tx, out); err != nil {
						return err
					}
					switch which {
					case "commit_panic":
						panic("sensitive-panic")
					case "cancel_commit":
						cancel()
						return nil
					}
					return errors.New("sensitive-import-error")
				}
				return r, nil
			})
			if err == nil || versions(t, q) != 0 || out.Playable || out.MaterialID != "" || strings.Contains(out.Error, "sensitive") {
				t.Fatalf("%+v %v", out, err)
			}
			switch which {
			case "timeout":
				if out.State != "timed_out" || !errors.Is(err, context.DeadlineExceeded) {
					t.Fatal(out, err)
				}
			case "cancel_commit":
				if out.State != "canceled" || !errors.Is(err, context.Canceled) {
					t.Fatal(out, err)
				}
			default:
				if out.State != "failed" || out.Stage == "" {
					t.Fatal(out)
				}
			}
		})
	}
	if out := run(t, peer, start(t, q, "owner", 0), "same"); out.State != "succeeded" {
		t.Fatal(out)
	}
}

func TestDeletionRetiresRunningBoundAndUnboundAttempts(t *testing.T) {
	q, peer := pair(t)
	ctx := t.Context()
	original := run(t, q, start(t, q, "owner", 0), "digest")
	old := start(t, q, "owner", 0)
	unbound := start(t, q, "owner", 0)
	queued := start(t, q, "owner", 0)
	other := start(t, q, "other", 0)
	_, err := peer.Snapshot(ctx, queued, func(context.Context) (string, error) { return "digest", nil })
	ok(t, err)
	entered, release, done := make(chan struct{}), make(chan struct{}), make(chan error, 1)
	go func() {
		_, err := q.Run(ctx, old, func(work context.Context) (Result, error) {
			_, err := q.Bind(work, old, "digest")
			close(entered)
			<-release
			return version(old.Owner, "digest"), err
		})
		done <- err
	}()
	<-entered
	deleteTx := func(tx *sql.Tx) error {
		if _, err := tx.Exec("DELETE FROM versions WHERE id=?", original.MaterialID); err != nil {
			return err
		}
		return peer.ForgetTx(ctx, tx, original.Owner, original.MaterialID, "digest")
	}
	tx, err := peer.db.Begin()
	ok(t, err)
	ok(t, deleteTx(tx))
	ok(t, tx.Rollback())
	if _, err := peer.Get(ctx, old.Owner, old.ID); err != nil {
		t.Fatal(err)
	}
	ok(t, peer.write(ctx, deleteTx))
	for _, gone := range []Job{old, original, queued} {
		if _, err := peer.Get(ctx, gone.Owner, gone.ID); !errors.Is(err, ErrNotFound) {
			t.Fatal(err)
		}
		if _, err := peer.Retry(ctx, gone.Owner, gone.ID, 0); !errors.Is(err, ErrNotFound) {
			t.Fatal(err)
		}
	}
	fresh := run(t, peer, start(t, peer, "owner", 0), "digest")
	if fresh.MaterialID == original.MaterialID || fresh.Reused {
		t.Fatal(fresh)
	}
	close(release)
	if err := <-done; !errors.Is(err, ErrNotFound) {
		t.Fatal(err)
	}
	_, err = q.Run(ctx, unbound, func(work context.Context) (Result, error) {
		_, err := q.Bind(work, unbound, "digest")
		return version("owner", "digest"), err
	})
	if !errors.Is(err, ErrNotFound) {
		t.Fatal(err)
	}
	if _, err := q.Get(ctx, unbound.Owner, unbound.ID); !errors.Is(err, ErrNotFound) {
		t.Fatal(err)
	}
	if out := run(t, q, other, "digest"); out.State != "succeeded" || versions(t, q) != 2 {
		t.Fatal(out)
	}
}

func TestLimitsIsolateAccountsAndReleaseClaims(t *testing.T) {
	q, peer := pair(t)
	ctx := t.Context()
	for range MaxQueued {
		start(t, q, "full", 0)
	}
	if _, err := peer.Start(ctx, "full", "excess", 0); !errors.Is(err, ErrLimit) {
		t.Fatal(err)
	}
	var workers sync.WaitGroup
	release := make(chan struct{})
	defer func() { close(release); workers.Wait() }()
	ready := make(chan error, MaxRunning)
	for i := range MaxRunning {
		j := start(t, q, "active", 0)
		workers.Go(func() {
			_, err := q.Run(ctx, j, func(work context.Context) (Result, error) {
				key := fmt.Sprint(i)
				_, err := q.Bind(work, j, key)
				ready <- err
				<-release
				return version(j.Owner, key), err
			})
			if err != nil {
				t.Error(err)
			}
		})
	}
	for range MaxRunning {
		select {
		case err := <-ready:
			ok(t, err)
		case <-time.After(10 * time.Second):
			t.Fatal("other contents were serialized")
		}
	}
	extra := start(t, peer, "active", 0)
	if state, err := peer.Run(ctx, extra, func(context.Context) (Result, error) { panic("unexpected execution") }); !errors.Is(err, ErrLimit) || state.State != "queued" {
		t.Fatal(state, err)
	}
	if healthy := run(t, peer, start(t, peer, "healthy", 0), "0"); healthy.State != "succeeded" {
		t.Fatal(healthy)
	}
}

func TestQueuedSnapshotOwnsLease(t *testing.T) {
	q, peer := pair(t)
	ctx := t.Context()
	j := start(t, q, "owner", time.Nanosecond)
	pinned, err := q.Snapshot(ctx, j, func(work context.Context) (string, error) {
		active, err := peer.Get(ctx, j.Owner, j.ID)
		ok(t, err)
		if active.State != "running" || active.Stage != "pinning" || active.Attempt != j.Attempt || work.Err() != nil {
			t.Fatal(active, work.Err())
		}
		if _, err = peer.Run(ctx, j, func(context.Context) (Result, error) { panic("stole snapshot") }); !errors.Is(err, ErrInvalidState) {
			t.Fatal(err)
		}
		return "original", nil
	})
	ok(t, err)
	if pinned.State != "queued" || pinned.Timeout != time.Nanosecond || pinned.Key != "original" ||
		!slices.Equal(states(pinned), []string{"queued", "pinning", "queued"}) {
		t.Fatal(pinned)
	}
	out, err := peer.Run(ctx, pinned, func(context.Context) (Result, error) { panic("expired attempt ran") })
	if !errors.Is(err, context.DeadlineExceeded) || out.State != "timed_out" {
		t.Fatal(out, err)
	}
	j = start(t, q, "owner", 0)
	canceled, err := q.Snapshot(ctx, j, func(work context.Context) (string, error) {
		_, err := peer.Cancel(ctx, j.Owner, j.ID)
		ok(t, err)
		return "late", nil
	})
	if !errors.Is(err, context.Canceled) || canceled.Key != "" || canceled.State != "canceled" {
		t.Fatal(canceled, err)
	}
}
