package intake

import (
	"context"
	"crypto/sha256"
	"database/sql"
	"encoding/hex"
	"encoding/json"
	"errors"
	"os"
	"path/filepath"

	"github.com/YJM1024/aoe2-academy/internal/access"
	"github.com/YJM1024/aoe2-academy/internal/capability"
	"github.com/YJM1024/aoe2-academy/internal/ingest"
	"github.com/YJM1024/aoe2-academy/internal/jobs"
	"github.com/YJM1024/aoe2-academy/internal/observation"
	"github.com/YJM1024/aoe2-academy/internal/recording"
	"github.com/YJM1024/aoe2-academy/internal/sage"
)

// This revision has its own source selection, observation and capability rules.
// The old academy facts cache has neither these semantics nor a grant.
const revision = "intake/1"

type material struct {
	ID           string              `json:"id,omitempty"`
	Kind         string              `json:"kind"`
	Parser       string              `json:"parser"`
	Manifest     string              `json:"manifest_sha256"`
	RecordingSHA string              `json:"recording_sha256,omitempty"`
	Transport    string              `json:"transport_sha256,omitempty"`
	Transports   []string            `json:"transports,omitempty"`
	Files        map[string]string   `json:"files"`
	Support      capability.Report   `json:"support"`
	Recording    *recording.Report   `json:"recording,omitempty"`
	Observation  *observation.Report `json:"observation,omitempty"`
}

func (m material) key() string { return m.Parser + "/" + m.Kind + "/" + m.Manifest }

func digest(b []byte) string {
	sum := sha256.Sum256(b)
	return hex.EncodeToString(sum[:])
}

func (m *material) decode(ctx context.Context, src *ingest.Source, progress func(int64, int64)) error {
	var err error
	switch m.Kind {
	case "recording":
		_, m.Recording, err = src.DecodeContext(ctx, progress)
		if err != nil {
			return err
		}
		if m.Recording == nil || m.Recording.SourceSHA256 != m.RecordingSHA {
			return errIntegrity
		}
		m.Support = capability.FromRecording(*m.Recording)
	case "sage":
		m.Observation, err = (&sage.Source{Digest: src.Digest, Files: src.Files}).Observe(ctx, progress)
		if err != nil {
			return err
		}
		m.Support = capability.FromState(m.Observation)
	default:
		return ingest.ErrFormat
	}
	_, err = capability.Match(m.Support, m.Support.Key)
	return err
}

// Only an operator-supplied inbound path can reach ingest. In particular a
// guessed snapshot path is never a substitute for a share, even through an
// alias to the library directory.
func (l *library) inbound(path string) (string, error) {
	fi, err := os.Lstat(path)
	if err != nil || fi.Mode()&os.ModeSymlink != 0 {
		return "", ingest.ErrFormat
	}
	real, err := filepath.EvalSymlinks(path)
	if err != nil {
		return "", ingest.ErrFormat
	}
	root, err := os.Stat(l.home)
	if err != nil {
		return "", errHome
	}
	for p := real; ; p = filepath.Dir(p) {
		st, e := os.Stat(p)
		if e != nil || os.SameFile(root, st) {
			return "", ingest.ErrFormat
		}
		if p == filepath.Dir(p) {
			break
		}
	}
	return real, nil
}

func (l *library) snapshot(ctx context.Context, j jobs.Job, slot string, progress func(int64, int64)) (*ingest.Source, error) {
	path, err := l.inbound(j.Path)
	if err != nil {
		return nil, err
	}
	src, err := ingest.OpenIn(ctx, path, l.dir(slot), progress)
	if errors.Is(err, ingest.ErrLimit) {
		return nil, jobs.ErrLimit
	}
	return src, err
}

// Queuing pins content, not just a mutable pathname. The worker snapshots it
// again and Bind rejects a replacement before consulting any cached result.
func (l *library) pin(ctx context.Context, j jobs.Job) (jobs.Job, error) {
	return l.queue.Snapshot(ctx, j, func(run context.Context) (string, error) {
		slot, err := l.stage(run, j)
		if slot != "" {
			defer l.discard(context.WithoutCancel(run), slot)
		}
		if err != nil {
			return "", err
		}
		src, err := l.snapshot(run, j, slot, nil)
		if err != nil {
			return "", err
		}
		return src.Digest, nil
	})
}

func (l *library) run(ctx context.Context, s access.Session, j jobs.Job) (jobs.Job, error) {
	var slot string
	defer func() {
		if slot != "" {
			l.discard(context.WithoutCancel(ctx), slot)
		}
	}()
	return l.queue.Run(ctx, j, func(run context.Context) (jobs.Result, error) {
		var err error
		slot, err = l.stage(run, j)
		if err != nil {
			return jobs.Result{}, err
		}
		return l.prepare(run, s, j, slot)
	})
}

func (l *library) prepare(ctx context.Context, s access.Session, j jobs.Job, slot string) (jobs.Result, error) {
	publication := ctx
	ctx, cancel := context.WithCancelCause(ctx)
	defer cancel(nil)
	progress := func(stage string) func(int64, int64) {
		return func(done, total int64) {
			if e := l.queue.Progress(ctx, j, stage, done, total); e != nil {
				cancel(e)
			}
		}
	}
	src, err := l.snapshot(ctx, j, slot, progress("snapshot"))
	if cause := context.Cause(ctx); cause != nil {
		return jobs.Result{}, cause
	}
	if err != nil {
		return jobs.Result{}, err
	}
	if _, err = l.queue.Bind(ctx, j, src.Digest); err != nil {
		return jobs.Result{}, err
	}
	m := &material{Kind: src.Format, Parser: revision, Manifest: src.Digest, Files: src.SHA256,
		RecordingSHA: src.RecordingSHA256, Transport: src.TransportSHA256}
	var id, checksum string
	err = l.db.QueryRowContext(ctx, "SELECT id FROM intake_materials WHERE owner=? AND digest=? AND parser=?", s.ID(), src.Digest, revision).Scan(&id)
	switch {
	case err == nil:
		var old *stored
		old, err = l.read(ctx, s, id)
		if err != nil {
			return jobs.Result{}, err
		}
		if old.report.key() != m.key() {
			return jobs.Result{}, errIntegrity
		}
		m = old.report
	case errors.Is(err, sql.ErrNoRows):
		if err = m.decode(ctx, src, progress("parsing")); err != nil {
			return jobs.Result{}, err
		}
		if err = l.queue.Progress(ctx, j, "archiving", 0, 0); err != nil {
			return jobs.Result{}, err
		}
		// Source already resides in the private slot. Persist only the
		// checked summary and its relative location beside the original.
		b, e := json.Marshal(envelope{Root: filepath.Base(src.Root), Report: m})
		if e != nil {
			return jobs.Result{}, errIntegrity
		}
		checksum = digest(b)
		if err = os.WriteFile(filepath.Join(l.dir(slot), "report.json"), b, 0400); err != nil {
			return jobs.Result{}, err
		}
	default:
		return jobs.Result{}, err
	}
	if err = l.queue.Progress(ctx, j, "validating", 0, 0); err != nil {
		return jobs.Result{}, err
	}
	if err = src.VerifyContext(ctx); err != nil {
		return jobs.Result{}, err
	}
	playable := m.Recording != nil && len(m.Recording.Timeline) > 0
	track := "header"
	if playable {
		track = "commands"
	}
	if m.Observation != nil {
		playable = m.Observation.Tracks["world"].Samples > 0
		track = "observation"
	}
	return jobs.Result{Track: track, Playable: playable, PendingAnalysis: playable, Reused: id != "",
		Commit: func(tx *sql.Tx, r *jobs.Result) error {
			ctx := publication
			g, e := l.acl.EnsureTx(ctx, tx, s, m.key())
			if e != nil {
				return e
			}
			r.MaterialID = g.ID()
			if r.Reused {
				if g.ID() != id {
					return access.ErrDenied
				}
			} else {
				res, e := tx.ExecContext(ctx, "DELETE FROM intake_pending WHERE slot=? AND owner=? AND job=? AND attempt=?", slot, s.ID(), j.ID, j.Attempt)
				if e != nil {
					return e
				}
				if n, e := res.RowsAffected(); e != nil || n != 1 {
					return errIntegrity
				}
				if _, e = tx.ExecContext(ctx, "INSERT INTO intake_materials VALUES(?,?,?,?,?,?,?)", g.ID(), s.ID(), m.Manifest, m.Parser, m.Kind, slot, checksum); e != nil {
					return e
				}
			}
			_, e = tx.ExecContext(ctx, "INSERT INTO intake_receipts VALUES(?,?,?)", j.ID, g.ID(), src.TransportSHA256)
			return e
		}}, nil
}
