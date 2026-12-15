// Package intake assembles the local intake service. A trusted operator owns
// the private library. Application identities are minted exclusively by access.
package intake

import (
	"context"
	"crypto/rand"
	"database/sql"
	"encoding/hex"
	"errors"
	"net/url"
	"os"
	"path/filepath"

	"github.com/YJM1024/aoe2-academy/internal/access"
	"github.com/YJM1024/aoe2-academy/internal/jobs"
	_ "modernc.org/sqlite"
)

type library struct {
	home  string
	db    *sql.DB
	acl   *access.Store
	queue *jobs.Queue
}

const schema = `
CREATE TABLE IF NOT EXISTS intake_materials (
    id TEXT PRIMARY KEY,
    owner TEXT NOT NULL,
    digest TEXT NOT NULL,
    parser TEXT NOT NULL,
    kind TEXT NOT NULL,
    slot TEXT NOT NULL UNIQUE,
    checksum TEXT NOT NULL,
    UNIQUE (owner,digest,parser)
);
CREATE TABLE IF NOT EXISTS intake_exports (
    name TEXT PRIMARY KEY
) STRICT;
CREATE TABLE IF NOT EXISTS intake_archives (
    material TEXT PRIMARY KEY REFERENCES intake_materials(id) ON DELETE CASCADE,
    source TEXT NOT NULL,
    root TEXT NOT NULL
) STRICT;
CREATE TABLE IF NOT EXISTS intake_receipts (
    job TEXT PRIMARY KEY,
    material TEXT NOT NULL REFERENCES intake_materials(id) ON DELETE CASCADE,
    transport TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS intake_material_receipts ON intake_receipts(material,transport);
CREATE TABLE IF NOT EXISTS intake_pending (
    slot TEXT PRIMARY KEY,
    owner TEXT NOT NULL,
    job TEXT NOT NULL,
    attempt INTEGER NOT NULL
);`

var (
	errHome      = errors.New("unsafe library")
	errIntegrity = errors.New("material integrity")
	errCleanup   = errors.New("cleanup pending")
)

func openLibrary(ctx context.Context, home string) (*library, error) {
	abs, err := filepath.Abs(home)
	if err != nil || home == "" || os.MkdirAll(abs, 0700) != nil {
		return nil, errHome
	}
	st, err := os.Lstat(abs)
	if err != nil || !st.IsDir() || st.Mode().Perm()&0077 != 0 {
		return nil, errHome
	}
	abs, err = filepath.EvalSymlinks(abs)
	if err != nil {
		return nil, errHome
	}
	path := filepath.Join(abs, "intake.sqlite")
	for _, ext := range []string{"", "-wal", "-shm", "-journal"} {
		if fi, err := os.Lstat(path + ext); !errors.Is(err, os.ErrNotExist) &&
			(err != nil || !fi.Mode().IsRegular() || fi.Mode().Perm()&0077 != 0) {
			return nil, errHome
		}
	}
	f, err := os.OpenFile(path, os.O_CREATE|os.O_RDWR, 0600)
	if err != nil {
		return nil, errHome
	}
	if err = f.Close(); err != nil {
		return nil, err
	}
	u := url.URL{Scheme: "file", Path: filepath.ToSlash(path),
		RawQuery: "_pragma=busy_timeout(10000)&_pragma=foreign_keys(1)&_pragma=secure_delete(1)&_txlock=immediate"}
	db, err := sql.Open("sqlite", u.String())
	if err != nil {
		return nil, err
	}
	db.SetMaxOpenConns(8)
	ok := false
	defer func() {
		if !ok {
			db.Close()
		}
	}()
	var mode string
	if err = db.QueryRowContext(ctx, "PRAGMA journal_mode=WAL").Scan(&mode); err != nil {
		return nil, err
	}
	if mode != "wal" {
		return nil, errHome
	}
	if _, err = db.ExecContext(ctx, schema); err != nil {
		return nil, err
	}
	acl, err := access.New(ctx, db)
	if err != nil {
		return nil, err
	}
	q, err := jobs.New(db)
	if err != nil {
		return nil, err
	}
	lib := &library{abs, db, acl, q}
	// A crash may have left private staging files. Authorization never
	// resolves a pending slot, even when cleanup has to be retried.
	if err = lib.sweepExports(ctx); err != nil {
		return nil, err
	}
	if err = lib.sweep(ctx); err != nil {
		return nil, err
	}
	ok = true
	return lib, nil
}

func (l *library) update(ctx context.Context, change func(*sql.Tx) error) error {
	tx, err := l.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = change(tx); err != nil {
		return err
	}
	return tx.Commit()
}

// The slot is journaled before any input bytes are written. A successful
// publish transfers ownership to the catalog in the same transaction as the
// job fence. Removal only touches unowned slots from this journal.
func (l *library) stage(ctx context.Context, j jobs.Job) (string, error) {
	var b [16]byte
	if _, err := rand.Read(b[:]); err != nil {
		return "", err
	}
	slot := hex.EncodeToString(b[:])
	if _, err := l.db.ExecContext(ctx, "INSERT INTO intake_pending VALUES (?,?,?,?)", slot, j.Owner, j.ID, j.Attempt); err != nil {
		return "", err
	}
	return slot, os.Mkdir(l.dir(slot), 0700)
}

func (l *library) dir(slot string) string {
	return filepath.Join(l.home, "snapshot-"+slot)
}

func (l *library) discard(ctx context.Context, slot string) error {
	if len(slot) != 32 {
		return errIntegrity
	}
	if _, err := hex.DecodeString(slot); err != nil {
		return errIntegrity
	}
	return l.update(ctx, func(tx *sql.Tx) error {
		res, err := tx.ExecContext(ctx, "DELETE FROM intake_pending WHERE slot=?", slot)
		if err != nil {
			return err
		}
		n, err := res.RowsAffected()
		if err != nil || n == 0 {
			return err
		}
		if os.RemoveAll(l.dir(slot)) != nil {
			return errCleanup
		}
		return nil
	})
}

func (l *library) sweep(ctx context.Context) error {
	rows, err := l.db.QueryContext(ctx, "SELECT slot,owner,job,attempt FROM intake_pending")
	if err != nil {
		return err
	}
	defer rows.Close()
	for rows.Next() {
		var slot, owner, id string
		var attempt int
		if err := rows.Scan(&slot, &owner, &id, &attempt); err != nil {
			return err
		}
		if id != "" {
			j, e := l.queue.Get(ctx, owner, id)
			if e != nil && !errors.Is(e, jobs.ErrNotFound) {
				return e
			}
			if e == nil && j.State == "running" && j.Attempt == attempt {
				continue
			}
		}
		// A failed unlink remains journaled. Other materials stay usable.
		if err := l.discard(ctx, slot); err != nil && !errors.Is(err, errCleanup) {
			return err
		}
	}
	return rows.Err()
}

func (l *library) remove(ctx context.Context, s access.Session, ref string) error {
	g, err := l.acl.Resolve(ctx, s, ref)
	if err != nil || !g.Owned() {
		return access.ErrDenied
	}
	var slot string
	err = l.update(ctx, func(tx *sql.Tx) error {
		if e := l.acl.ValidateTx(ctx, tx, s, g); e != nil {
			return e
		}
		var digest string
		if e := tx.QueryRowContext(ctx, "SELECT slot,digest FROM intake_materials WHERE owner=? AND id=?", s.ID(), g.ID()).Scan(&slot, &digest); e != nil {
			return e
		}
		if e := l.acl.DeleteTx(ctx, tx, s, ref); e != nil {
			return e
		}
		if e := l.queue.ForgetTx(ctx, tx, s.ID(), g.ID(), digest); e != nil {
			return e
		}
		if _, e := tx.ExecContext(ctx, "DELETE FROM intake_materials WHERE id=?", g.ID()); e != nil {
			return e
		}
		_, e := tx.ExecContext(ctx, "INSERT INTO intake_pending VALUES (?,'','',0)", slot)
		return e
	})
	if err != nil {
		return err
	}
	return l.discard(ctx, slot)
}
