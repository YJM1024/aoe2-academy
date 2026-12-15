package jobs

import (
	"context"
	"database/sql"
	"errors"
	"os"
	"sync"
	"time"
)

// Result is prepared outside the database. Commit performs the short
// authorization check and unique material insert/lookup in the supplied tx.
// It must set MaterialID to the authorized row and Reused on a cache hit.
// It must not commit the tx itself or publish any non-transactional effects.
type Result struct {
	MaterialID      string
	Track           string
	Playable        bool
	PendingAnalysis bool
	Reused          bool
	Commit          func(*sql.Tx, *Result) error
}

const pollInterval = 50 * time.Millisecond

type claimKey struct{}

type claim struct {
	queue            *Queue
	owner, id, token string
	attempt          int
	mu               sync.Mutex
	lastStage        string
	lastUpdate       time.Time
}

func (q *Queue) worker(ctx context.Context, j Job) (*claim, error) {
	if err := ctx.Err(); err != nil {
		return nil, err
	}
	c, _ := ctx.Value(claimKey{}).(*claim)
	if c == nil || c.queue != q || c.owner != j.Owner || c.id != j.ID || c.attempt != j.Attempt {
		return nil, ErrInvalidState
	}
	return c, nil
}

func (c *claim) check(tx *sql.Tx) (*row, error) {
	r, err := load(tx, c.owner, c.id)
	if err != nil {
		return nil, err
	}
	if r.Attempt != c.attempt {
		return nil, ErrInterrupted
	}
	if r.State == "canceled" {
		return nil, context.Canceled
	}
	if r.State == "timed_out" {
		return nil, context.DeadlineExceeded
	}
	if r.State != "running" || r.token != c.token {
		return nil, ErrInterrupted
	}
	if time.Now().UnixNano() >= r.deadline {
		return nil, context.DeadlineExceeded
	}
	return r, nil
}

// Check the wall deadline again after the application callback. A timer may
// not have delivered ctx.Done yet when the last SQL statement completes.
func beforeCommit(ctx context.Context, deadline int64) error {
	if time.Now().UnixNano() >= deadline {
		return context.DeadlineExceeded
	}
	return ctx.Err()
}

// A cancellation from another CLI transaction is visible to CPU/file work
// through ctx. This polling is only for responsiveness, never the commit gate.
func (c *claim) watch(ctx context.Context, cancel context.CancelCauseFunc) {
	t := time.NewTicker(pollInterval)
	defer t.Stop()
	for {
		select {
		case <-ctx.Done():
			return
		case <-t.C:
			var alive int
			err := c.queue.db.QueryRowContext(ctx, `SELECT 1 FROM intake_jobs WHERE owner=? AND id=?
				AND attempt=? AND token=? AND state='running'`, c.owner, c.id, c.attempt, c.token).Scan(&alive)
			if err != nil {
				cancel(ErrInterrupted)
				return
			}
		}
	}
}

func (q *Queue) Run(ctx context.Context, j Job, work func(context.Context) (Result, error)) (Job, error) {
	if work == nil {
		return Job{}, ErrInvalidState
	}
	return q.run(ctx, j, false, func(ctx context.Context, c *claim) (Job, error) {
		res, err := work(ctx)
		if err != nil {
			return Job{}, err
		}
		return c.publish(ctx, res)
	})
}

// Snapshot owns the temporary slot during explicit queueing. It gets an
// independent lease so a crash while reading the input is recoverable.
// On success the job returns to queued, pinned to the exact content read.
func (q *Queue) Snapshot(ctx context.Context, j Job, work func(context.Context) (string, error)) (Job, error) {
	if work == nil {
		return Job{}, ErrInvalidState
	}
	return q.run(ctx, j, true, func(ctx context.Context, c *claim) (Job, error) {
		key, err := work(ctx)
		if err != nil {
			return Job{}, err
		}
		if key == "" {
			return Job{}, ErrInvalidState
		}
		var out Job
		err = q.write(ctx, func(tx *sql.Tx) error {
			r, err := c.check(tx)
			if err != nil {
				return err
			}
			removed, err := r.pin(tx, key)
			if err != nil || removed {
				return err
			}
			deadline := r.deadline
			r.stateDone("queued", "")
			r.Stage, r.Done, r.Total = "queued", 0, 0
			if err = r.save(tx, "queued"); err != nil {
				return err
			}
			if err = r.history(tx); err != nil {
				return err
			}
			out = r.Job
			return beforeCommit(ctx, deadline)
		})
		if err == nil && out.ID == "" {
			err = ErrNotFound
		}
		return out, err
	})
}

func (q *Queue) run(ctx context.Context, j Job, pin bool, work func(context.Context, *claim) (Job, error)) (Job, error) {
	c := &claim{queue: q, owner: j.Owner, id: j.ID, attempt: j.Attempt, token: randomID()}
	var deadline time.Time
	current, err := q.command(ctx, j.Owner, j.ID, func(tx *sql.Tx, r *row) error {
		if r.State != "queued" || r.Attempt != j.Attempt || r.Path != j.Path {
			return ErrInvalidState
		}
		if err := capacity(tx, r.Owner, "running", MaxRunning); err != nil {
			return err
		}
		timeout := r.Timeout
		r.Stage = "snapshot"
		if pin {
			timeout, r.Stage = DefaultTimeout, "pinning"
		}
		deadline = time.Now().Add(timeout)
		r.State, r.pid, r.token, r.deadline = "running", os.Getpid(), c.token, deadline.UnixNano()
		return r.save(tx, r.Stage)
	})
	if err != nil {
		return current, err
	}
	deadlineCtx, stop := context.WithDeadline(ctx, deadline)
	defer stop()
	run, cancel := context.WithCancelCause(context.WithValue(deadlineCtx, claimKey{}, c))
	defer cancel(nil)
	stopped := make(chan struct{})
	go func() {
		defer close(stopped)
		c.watch(run, cancel)
	}()
	result, err := c.execute(run, work)
	if err != nil && run.Err() != nil {
		err = context.Cause(run)
	}
	cancel(nil)
	<-stopped
	if err == nil {
		return result, nil
	}
	// A caller cancellation must not abort its own durable failure record.
	cleanup, release := context.WithTimeout(context.WithoutCancel(ctx), 15*time.Second)
	defer release()
	return c.fail(cleanup, current, err)
}

func (c *claim) execute(ctx context.Context, work func(context.Context, *claim) (Job, error)) (out Job, err error) {
	// Keep malformed input and a panicking worker isolated. A panic in Commit
	// first unwinds the transaction and never exposes a partially written row.
	defer func() {
		if recover() != nil {
			out, err = Job{}, ErrWorker
		}
	}()
	if err = ctx.Err(); err != nil {
		return Job{}, err
	}
	return work(ctx, c)
}

func (c *claim) publish(ctx context.Context, res Result) (Job, error) {
	if res.Commit == nil {
		return Job{}, ErrInvalidState
	}
	var out Job
	err := c.queue.write(ctx, func(tx *sql.Tx) error {
		r, err := c.check(tx)
		if err != nil {
			return err
		}
		if !r.held || r.Key == "" {
			return ErrInvalidState
		}
		r.Stage, r.Done, r.Total = "publishing", 0, 0
		return r.save(tx, r.Stage)
	})
	if err != nil {
		return Job{}, err
	}
	err = c.queue.write(ctx, func(tx *sql.Tx) error {
		r, err := c.check(tx)
		if err != nil {
			return err
		}
		if !r.held || r.Key == "" {
			return ErrInvalidState
		}
		if err = res.Commit(tx, &res); err != nil {
			return err
		}
		if res.MaterialID == "" {
			return ErrInvalidState
		}
		r.MaterialID, r.Track, r.Playable, r.PendingAnalysis, r.Reused = res.MaterialID, res.Track, res.Playable, res.PendingAnalysis, res.Reused
		var events []string
		if r.Playable {
			events = append(events, "playable")
		}
		if r.PendingAnalysis {
			events = append(events, "waiting_analysis")
		}
		deadline := r.deadline
		r.stateDone("succeeded", "")
		r.Stage = "succeeded"
		if err = r.save(tx, append(events, r.State)...); err != nil {
			return err
		}
		if err = r.history(tx); err != nil {
			return err
		}
		out = r.Job
		return beforeCommit(ctx, deadline)
	})
	return out, err
}

func (c *claim) fail(ctx context.Context, started Job, cause error) (Job, error) {
	j, err := c.queue.command(ctx, c.owner, c.id, func(tx *sql.Tx, r *row) error {
		if r.Attempt != c.attempt || r.token != c.token || r.State != "running" {
			return nil
		}
		switch {
		case errors.Is(cause, context.DeadlineExceeded):
			return r.stop(tx, "timed_out", "timed_out")
		case errors.Is(cause, context.Canceled):
			return r.stop(tx, "canceled", "canceled")
		case errors.Is(cause, ErrInterrupted):
			return r.stop(tx, "interrupted", "interrupted")
		case errors.Is(cause, ErrInputChanged):
			return r.stop(tx, "failed", "input_changed")
		case errors.Is(cause, ErrLimit):
			return r.stop(tx, "failed", "limit_exceeded")
		case errors.Is(cause, ErrWorker):
			return r.stop(tx, "failed", "worker_failed")
		default:
			return r.stop(tx, "failed", "import_failed")
		}
	})
	if err != nil {
		return Job{}, err
	}
	if j.Attempt != c.attempt {
		// Another CLI may already have retried successfully. A late response
		// belongs to the old attempt only, including its terminal event.
		for i, event := range j.Events {
			if event.Attempt > c.attempt {
				break
			}
			started.Events = j.Events[:i+1]
			started.State, started.Stage, started.Error = event.State, event.Stage, event.Error
			started.UpdatedAt = event.At
		}
		return started, ErrInterrupted
	}
	switch j.State {
	case "canceled":
		return j, context.Canceled
	case "timed_out":
		return j, context.DeadlineExceeded
	case "interrupted":
		return j, ErrInterrupted
	}
	return j, cause
}

// Bind pins a snapshot and serializes only equal content under one account.
// After acquiring it, the application must check for an authorized existing
// version. This queue never treats an old success as current authorization.
func (q *Queue) Bind(ctx context.Context, j Job, key string) (Job, error) {
	c, err := q.worker(ctx, j)
	if err != nil {
		return Job{}, err
	}
	if key == "" {
		return Job{}, ErrInvalidState
	}
	for {
		var current Job
		var held, removed bool
		err = q.write(ctx, func(tx *sql.Tx) error {
			if err := reap(tx, j.Owner); err != nil {
				return err
			}
			r, err := c.check(tx)
			if err != nil {
				return err
			}
			removed, err = r.pin(tx, key)
			if err != nil || removed {
				return err
			}
			var busy bool
			if err = tx.QueryRow(`SELECT EXISTS(SELECT 1 FROM intake_jobs WHERE owner=? AND content=? AND held=1 AND id<>?)`,
				r.Owner, key, r.ID).Scan(&busy); err != nil {
				return err
			}
			r.held = !busy
			if !busy || r.Stage != "waiting_duplicate" {
				r.Stage, r.Done, r.Total = "parsing", 0, 0
				if busy {
					r.Stage = "waiting_duplicate"
				}
				if err = r.save(tx, r.Stage); err != nil {
					return err
				}
			}
			current, held = r.Job, r.held
			return nil
		})
		if err != nil {
			return Job{}, err
		}
		if removed {
			return Job{}, ErrNotFound
		}
		if held {
			return current, nil
		}
		select {
		case <-ctx.Done():
			return Job{}, ctx.Err()
		case <-time.After(pollInterval):
		}
	}
}

// Progress records exact stage transitions and coalesces high-frequency byte
// or row counters. Total=0 indicates unknown size, not zero work remaining.
func (q *Queue) Progress(ctx context.Context, j Job, stage string, done, total int64) error {
	c, err := q.worker(ctx, j)
	if err != nil {
		return err
	}
	switch stage {
	case "snapshot", "parsing", "validating", "archiving":
	default:
		return ErrInvalidState
	}
	if done < 0 || total < 0 || total > 0 && done > total {
		return ErrInvalidState
	}
	c.mu.Lock()
	defer c.mu.Unlock()
	if c.lastStage == stage && time.Since(c.lastUpdate) < 100*time.Millisecond && (total == 0 || done < total) {
		return nil
	}
	err = q.write(ctx, func(tx *sql.Tx) error {
		r, err := c.check(tx)
		if err != nil {
			return err
		}
		if stage != "snapshot" && !r.held {
			return ErrInvalidState
		}
		var events []string
		if r.Stage != stage {
			events = []string{stage}
		}
		r.Stage, r.Done, r.Total = stage, done, total
		return r.save(tx, events...)
	})
	if err == nil {
		c.lastStage, c.lastUpdate = stage, time.Now()
	}
	return err
}
