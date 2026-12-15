// Package jobs coordinates local imports across processes using the application's
// SQLite database. The authenticated caller supplies the owner. No path, owner,
// content fingerprint or worker credential belongs in a progress response.
package jobs

import (
	"context"
	"crypto/rand"
	"crypto/sha256"
	"database/sql"
	"encoding/hex"
	"errors"
	"path/filepath"
	"strings"
	"time"
)

const (
	DefaultTimeout = 120 * time.Second
	MaxQueued      = 128 // per owner
	MaxRunning     = 8   // per owner, including workers waiting for identical content
)

var (
	ErrNotFound     = errors.New("job unavailable")
	ErrInvalidState = errors.New("invalid job state")
	ErrLimit        = errors.New("job limit reached")
	ErrInterrupted  = errors.New("job interrupted")
	ErrInputChanged = errors.New("job input changed")
	ErrWorker       = errors.New("import worker failed")
)

type Job struct {
	ID              string        `json:"id"`
	Owner           string        `json:"-"`
	Path            string        `json:"-"`
	Key             string        `json:"-"`
	Attempt         int           `json:"attempt"`
	State           string        `json:"state"`
	Stage           string        `json:"stage"`
	Done            int64         `json:"done"`
	Total           int64         `json:"total"`
	Timeout         time.Duration `json:"timeout_ns"`
	CreatedAt       time.Time     `json:"created_at"`
	UpdatedAt       time.Time     `json:"updated_at"`
	MaterialID      string        `json:"material_id,omitempty"`
	Track           string        `json:"track,omitempty"`
	Playable        bool          `json:"playable"`
	PendingAnalysis bool          `json:"pending_analysis"`
	Reused          bool          `json:"reused"`
	Error           string        `json:"error,omitempty"`
	Events          []Event       `json:"events"`
}

type Event struct {
	Attempt int       `json:"attempt"`
	State   string    `json:"state"`
	Stage   string    `json:"stage"`
	At      time.Time `json:"at"`
	Error   string    `json:"error,omitempty"`
}

type Queue struct{ db *sql.DB }

// New shares the material and ACL database. Connections should use a busy
// timeout. Decoding, filesystem work and waiting for a peer never hold a tx.
func New(db *sql.DB) (*Queue, error) {
	_, err := db.Exec(`
	CREATE TABLE IF NOT EXISTS intake_jobs (
		seq INTEGER PRIMARY KEY AUTOINCREMENT, id TEXT NOT NULL UNIQUE,
		owner TEXT NOT NULL, path TEXT NOT NULL, content TEXT NOT NULL DEFAULT '',
		attempt INTEGER NOT NULL DEFAULT 1, state TEXT NOT NULL DEFAULT 'queued',
		stage TEXT NOT NULL DEFAULT 'queued', done INTEGER NOT NULL DEFAULT 0,
		total INTEGER NOT NULL DEFAULT 0, timeout INTEGER NOT NULL,
		created INTEGER NOT NULL, updated INTEGER NOT NULL,
		worker INTEGER NOT NULL DEFAULT 0, token TEXT NOT NULL DEFAULT '',
		deadline INTEGER NOT NULL DEFAULT 0, held INTEGER NOT NULL DEFAULT 0,
		material TEXT NOT NULL DEFAULT '', track TEXT NOT NULL DEFAULT '',
		playable INTEGER NOT NULL DEFAULT 0, pending INTEGER NOT NULL DEFAULT 0,
		reused INTEGER NOT NULL DEFAULT 0, error TEXT NOT NULL DEFAULT ''
	);
	CREATE INDEX IF NOT EXISTS intake_owner_state ON intake_jobs(owner,state);
	CREATE UNIQUE INDEX IF NOT EXISTS intake_claim ON intake_jobs(owner,content) WHERE held=1;
	CREATE TABLE IF NOT EXISTS intake_events (
		seq INTEGER PRIMARY KEY, job TEXT NOT NULL REFERENCES intake_jobs(id) ON DELETE CASCADE,
		attempt INTEGER NOT NULL, state TEXT NOT NULL, stage TEXT NOT NULL,
		at INTEGER NOT NULL, error TEXT NOT NULL
	);
	CREATE INDEX IF NOT EXISTS intake_history ON intake_events(job,seq);
	CREATE TABLE IF NOT EXISTS intake_deletions (fingerprint BLOB PRIMARY KEY, cutoff INTEGER NOT NULL);
	`)
	if err != nil {
		return nil, err
	}
	return &Queue{db: db}, nil
}

func randomID() string {
	var b [16]byte
	rand.Read(b[:])
	return hex.EncodeToString(b[:])
}

// The serial is assigned once, even if an attempt fails before it can hash the
// source. It orders an unbound import relative to a deletion across restarts.
type row struct {
	Job
	serial, deadline int64
	pid              int
	token            string
	held             bool
}

func load(tx *sql.Tx, owner, id string) (*row, error) {
	r := &row{}
	var created, updated int64
	err := tx.QueryRow(`SELECT seq,id,owner,path,content,attempt,state,stage,done,total,
		timeout,created,updated,worker,token,deadline,held,material,track,playable,pending,reused,error
		FROM intake_jobs WHERE owner=? AND id=?`, owner, id).Scan(
		&r.serial, &r.ID, &r.Owner, &r.Path, &r.Key, &r.Attempt, &r.State, &r.Stage, &r.Done, &r.Total,
		&r.Timeout, &created, &updated, &r.pid, &r.token, &r.deadline, &r.held,
		&r.MaterialID, &r.Track, &r.Playable, &r.PendingAnalysis, &r.Reused, &r.Error)
	if errors.Is(err, sql.ErrNoRows) {
		return nil, ErrNotFound
	}
	if err != nil {
		return nil, err
	}
	r.CreatedAt, r.UpdatedAt = time.Unix(0, created).UTC(), time.Unix(0, updated).UTC()
	return r, nil
}

func (r *row) history(tx *sql.Tx) error {
	rs, err := tx.Query(`SELECT attempt,state,stage,at,error FROM intake_events WHERE job=? ORDER BY seq`, r.ID)
	if err != nil {
		return err
	}
	defer rs.Close()
	for rs.Next() {
		var ev Event
		var at int64
		if err := rs.Scan(&ev.Attempt, &ev.State, &ev.Stage, &at, &ev.Error); err != nil {
			return err
		}
		ev.At = time.Unix(0, at).UTC()
		r.Events = append(r.Events, ev)
	}
	return rs.Err()
}

func (r *row) save(tx *sql.Tx, events ...string) error {
	r.UpdatedAt = time.Now().UTC()
	_, err := tx.Exec(`UPDATE intake_jobs SET content=?,attempt=?,state=?,stage=?,done=?,total=?,
		timeout=?,updated=?,worker=?,token=?,deadline=?,held=?,material=?,track=?,playable=?,pending=?,reused=?,error=?
		WHERE owner=? AND id=?`,
		r.Key, r.Attempt, r.State, r.Stage, r.Done, r.Total,
		r.Timeout, r.UpdatedAt.UnixNano(), r.pid, r.token, r.deadline, r.held,
		r.MaterialID, r.Track, r.Playable, r.PendingAnalysis, r.Reused, r.Error, r.Owner, r.ID)
	if err != nil {
		return err
	}
	for _, event := range events {
		if _, err = tx.Exec(`INSERT INTO intake_events(job,attempt,state,stage,at,error) VALUES(?,?,?,?,?,?)`,
			r.ID, r.Attempt, event, r.Stage, r.UpdatedAt.UnixNano(), r.Error); err != nil {
			return err
		}
	}
	return nil
}

func (r *row) stop(tx *sql.Tx, state, code string) error {
	r.stateDone(state, code)
	return r.save(tx, state)
}

func (r *row) stateDone(state, code string) {
	r.State, r.Error = state, code
	r.token, r.pid, r.deadline, r.held = "", 0, 0, false
}

func (q *Queue) write(ctx context.Context, f func(*sql.Tx) error) error {
	tx, err := q.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	// Also reserve the writer before reading on SQLite connections that use
	// deferred BEGIN. A read snapshot cannot safely be upgraded after a peer commits.
	if _, err = tx.Exec(`UPDATE intake_jobs SET held=0 WHERE 0`); err != nil {
		return err
	}
	if err = f(tx); err != nil {
		return err
	}
	return tx.Commit()
}

// Reap only this owner's running workers. A dead local process loses its claim
// immediately. The absolute deadline also covers suspended workers and PID reuse.
func reap(tx *sql.Tx, owner string) error {
	rs, err := tx.Query(`SELECT id,worker,deadline FROM intake_jobs WHERE owner=? AND state='running'`, owner)
	if err != nil {
		return err
	}
	defer rs.Close()
	var expired, dead []string
	now := time.Now().UnixNano()
	for rs.Next() {
		var id string
		var pid int
		var deadline int64
		if err := rs.Scan(&id, &pid, &deadline); err != nil {
			return err
		}
		switch {
		case now >= deadline:
			expired = append(expired, id)
		case !processAlive(pid):
			dead = append(dead, id)
		}
	}
	if err := rs.Err(); err != nil {
		return err
	}
	for _, group := range []struct {
		ids   []string
		state string
	}{{expired, "timed_out"}, {dead, "interrupted"}} {
		for _, id := range group.ids {
			r, err := load(tx, owner, id)
			if err != nil {
				return err
			}
			if err = r.stop(tx, group.state, group.state); err != nil {
				return err
			}
		}
	}
	return nil
}

func capacity(tx *sql.Tx, owner, state string, limit int) error {
	var n int
	// Explicit queueing reserves its place while hashing an input.
	if err := tx.QueryRow(`SELECT count(*) FROM intake_jobs WHERE owner=? AND
		(state=? OR (?='queued' AND state='running' AND stage='pinning'))`, owner, state, state).Scan(&n); err != nil {
		return err
	}
	if n >= limit {
		return ErrLimit
	}
	return nil
}

func validTimeout(timeout time.Duration) (time.Duration, error) {
	if timeout == 0 {
		return DefaultTimeout, nil
	}
	if timeout < 0 || time.Now().Add(timeout).UnixNano() <= 0 {
		return 0, ErrInvalidState
	}
	return timeout, nil
}

func (q *Queue) Start(ctx context.Context, owner, path string, timeout time.Duration) (Job, error) {
	if owner == "" || path == "" || strings.ContainsRune(path, 0) {
		return Job{}, ErrInvalidState
	}
	path, err := filepath.Abs(path)
	if err != nil {
		return Job{}, err
	}
	timeout, err = validTimeout(timeout)
	if err != nil {
		return Job{}, err
	}
	r := &row{Job: Job{ID: randomID(), Owner: owner, Path: path, Timeout: timeout, Attempt: 1, State: "queued", Stage: "queued"}}
	err = q.write(ctx, func(tx *sql.Tx) error {
		if err := reap(tx, owner); err != nil {
			return err
		}
		if err := capacity(tx, owner, "queued", MaxQueued); err != nil {
			return err
		}
		r.CreatedAt = time.Now().UTC()
		if _, err := tx.Exec(`INSERT INTO intake_jobs(id,owner,path,timeout,created,updated) VALUES(?,?,?,?,?,?)`,
			r.ID, owner, path, timeout, r.CreatedAt.UnixNano(), r.CreatedAt.UnixNano()); err != nil {
			return err
		}
		if err := r.save(tx, "queued"); err != nil {
			return err
		}
		return r.history(tx)
	})
	if err != nil {
		return Job{}, err
	}
	return r.Job, nil
}

func (q *Queue) command(ctx context.Context, owner, id string, f func(*sql.Tx, *row) error) (Job, error) {
	var out Job
	var opErr error
	err := q.write(ctx, func(tx *sql.Tx) error {
		if err := reap(tx, owner); err != nil {
			return err
		}
		r, err := load(tx, owner, id)
		if err != nil {
			return err
		}
		if f != nil {
			opErr = f(tx, r)
			// A rejected command must not undo recovery of a dead peer.
			if opErr != nil && opErr != ErrInvalidState && opErr != ErrLimit {
				return opErr
			}
		}
		if err = r.history(tx); err != nil {
			return err
		}
		out = r.Job
		return nil
	})
	if err != nil {
		return Job{}, err
	}
	return out, opErr
}

func (q *Queue) Get(ctx context.Context, owner, id string) (Job, error) {
	return q.command(ctx, owner, id, nil)
}

func (q *Queue) Cancel(ctx context.Context, owner, id string) (Job, error) {
	return q.command(ctx, owner, id, func(tx *sql.Tx, r *row) error {
		if r.State != "queued" && r.State != "running" {
			return nil
		}
		return r.stop(tx, "canceled", "canceled")
	})
}

func (q *Queue) Retry(ctx context.Context, owner, id string, timeout time.Duration) (Job, error) {
	timeout, err := validTimeout(timeout)
	if err != nil {
		return Job{}, err
	}
	return q.command(ctx, owner, id, func(tx *sql.Tx, r *row) error {
		switch r.State {
		case "failed", "interrupted", "canceled", "timed_out":
		default:
			return ErrInvalidState
		}
		if err := capacity(tx, owner, "queued", MaxQueued); err != nil {
			return err
		}
		r.Attempt++
		// Preserve the original source binding and serial. Replacing a file
		// after a crash requires a fresh import, never a silent retry.
		r.State, r.Stage, r.Error = "queued", "queued", ""
		r.Timeout, r.Done, r.Total = timeout, 0, 0
		return r.save(tx, "queued")
	})
}

func fingerprint(owner, key string) []byte {
	h := sha256.Sum256([]byte(owner + "\x00" + key))
	return h[:]
}

func (r *row) pin(tx *sql.Tx, key string) (bool, error) {
	if r.Key != "" && r.Key != key {
		return false, ErrInputChanged
	}
	var deleted bool
	if err := tx.QueryRow(`SELECT EXISTS(SELECT 1 FROM intake_deletions WHERE fingerprint=? AND cutoff>=?)`,
		fingerprint(r.Owner, key), r.serial).Scan(&deleted); err != nil {
		return false, err
	}
	if deleted {
		if _, err := tx.Exec(`DELETE FROM intake_events WHERE job=?`, r.ID); err != nil {
			return false, err
		}
		_, err := tx.Exec(`DELETE FROM intake_jobs WHERE owner=? AND id=?`, r.Owner, r.ID)
		return true, err
	}
	r.Key = key
	return false, nil
}

// ForgetTx runs inside the application's authorized deletion transaction.
// Purge every bound attempt and its progress, and fence earlier unbound work.
// A later explicit import is assigned a strictly larger serial.
func (q *Queue) ForgetTx(ctx context.Context, tx *sql.Tx, owner, materialID, key string) error {
	if owner == "" || key == "" || materialID == "" {
		return ErrInvalidState
	}
	_, err := tx.ExecContext(ctx, `INSERT INTO intake_deletions(fingerprint,cutoff)
		VALUES(?,(SELECT coalesce(max(seq),0) FROM intake_jobs))
		ON CONFLICT(fingerprint) DO UPDATE SET cutoff=max(cutoff,excluded.cutoff)`, fingerprint(owner, key))
	if err != nil {
		return err
	}
	// Delete children explicitly even when a standalone caller did not enable
	// SQLite's connection-local foreign key enforcement.
	if _, err = tx.ExecContext(ctx, `DELETE FROM intake_events WHERE job IN
		(SELECT id FROM intake_jobs WHERE owner=? AND (content=? OR material=?))`, owner, key, materialID); err != nil {
		return err
	}
	_, err = tx.ExecContext(ctx, `DELETE FROM intake_jobs WHERE owner=? AND (content=? OR material=?)`, owner, key, materialID)
	return err
}
