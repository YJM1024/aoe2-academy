package access

import (
	"context"
	"crypto/sha256"
	"database/sql"
	"encoding/hex"
	"strings"
)

const materialSchema = `
CREATE TABLE IF NOT EXISTS access_materials(
	id TEXT PRIMARY KEY,
	owner TEXT NOT NULL REFERENCES access_accounts(id),
	material_key TEXT NOT NULL,
	UNIQUE(owner,material_key)
) STRICT;
CREATE TABLE IF NOT EXISTS access_shares(
	material TEXT NOT NULL REFERENCES access_materials(id),
	recipient TEXT NOT NULL REFERENCES access_accounts(id),
	link TEXT NOT NULL UNIQUE,
	PRIMARY KEY(material,recipient)
) STRICT;
CREATE TABLE IF NOT EXISTS access_deletions(
	owner TEXT NOT NULL REFERENCES access_accounts(id),
	fingerprint BLOB NOT NULL,
	revision INTEGER NOT NULL,
	PRIMARY KEY(owner,fingerprint)
) STRICT;
` + viewSchema

// Grant identifies a read of one material in one session. A share's random
// link is also its generation. A revoked link is never issued again, even
// when the same recipient regains access. Only the owner sees a direct ID as
// a usable reference. Always validate this snapshot again before delivery.
type Grant struct {
	id, key, owner string
	viewer, ref    string
	session        [sha256.Size]byte
}

func (g Grant) ID() string    { return g.id }
func (g Grant) Key() string   { return g.key }
func (g Grant) Owner() string { return g.owner }
func (g Grant) Owned() bool   { return g.owner != "" && g.viewer == g.owner }

type reader interface {
	QueryRowContext(context.Context, string, ...any) *sql.Row
}

func resolve(ctx context.Context, db reader, a Session, ref string) (Grant, error) {
	var row *sql.Row
	switch {
	case len(ref) == 34 && strings.HasPrefix(ref, "m_"):
		row = db.QueryRowContext(ctx, `SELECT m.id,m.material_key,m.owner FROM access_materials m
			JOIN access_sessions s ON s.actor=m.owner
			WHERE m.id=? AND s.actor=? AND s.digest=? AND s.expires>unixepoch()`, ref, a.id, a.digest[:])
	case len(ref) == 66 && strings.HasPrefix(ref, "s_"):
		row = db.QueryRowContext(ctx, `SELECT m.id,m.material_key,m.owner FROM access_shares r
			JOIN access_materials m ON m.id=r.material
			JOIN access_sessions s ON s.actor=r.recipient
			WHERE r.link=? AND s.actor=? AND s.digest=? AND s.expires>unixepoch()`, ref, a.id, a.digest[:])
	default:
		return Grant{}, ErrDenied
	}
	g := Grant{viewer: a.id, ref: ref, session: a.digest}
	if err := row.Scan(&g.id, &g.key, &g.owner); err != nil {
		return Grant{}, lookupError(err)
	}
	return g, nil
}

func (s *Store) Resolve(ctx context.Context, a Session, ref string) (Grant, error) {
	return resolve(ctx, s.db, a, ref)
}

// ValidateTx obtains a write lock and rechecks the exact link, material,
// account and session. A cached result and a newly computed result have the
// same delivery requirements.
func (s *Store) ValidateTx(ctx context.Context, tx *sql.Tx, a Session, g Grant) error {
	if err := s.ValidateSessionTx(ctx, tx, a); err != nil {
		return err
	}
	current, err := resolve(ctx, tx, a, g.ref)
	if err != nil {
		return err
	}
	if current != g {
		return ErrDenied
	}
	return nil
}

// WithGrant runs a short delivery under the same lock as the final check.
// fn must not wait on a second database operation.
func (s *Store) WithGrant(ctx context.Context, a Session, g Grant, fn func() error) error {
	if err := ctx.Err(); err != nil {
		return err
	}
	// database/sql would otherwise release the lock asynchronously on
	// cancellation, potentially halfway through this one delivery.
	return s.write(context.WithoutCancel(ctx), func(tx *sql.Tx) error {
		if err := s.ValidateTx(ctx, tx, a, g); err != nil {
			return err
		}
		if err := ctx.Err(); err != nil {
			return err
		}
		return fn()
	})
}

func (s *Store) Ensure(ctx context.Context, a Session, key string) (Grant, error) {
	var g Grant
	err := s.write(ctx, func(tx *sql.Tx) error {
		var err error
		g, err = s.EnsureTx(ctx, tx, a, key)
		return err
	})
	if err != nil {
		return Grant{}, err
	}
	return g, nil
}

// EnsureTx publishes only into the authenticated owner's namespace. A caller
// carries the same Session from the beginning of parsing to this transaction.
// A deleted key requires a fresh request even after somebody reimports it.
func (s *Store) EnsureTx(ctx context.Context, tx *sql.Tx, a Session, key string) (Grant, error) {
	if key == "" {
		return Grant{}, ErrDenied
	}
	if err := s.ValidateSessionTx(ctx, tx, a); err != nil {
		return Grant{}, err
	}
	fp := sha256.Sum256([]byte(a.id + key))
	var deleted bool
	if err := tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM access_deletions
		WHERE owner=? AND fingerprint=? AND revision>?)`, a.id, fp[:], a.revision).Scan(&deleted); err != nil {
		return Grant{}, err
	}
	if deleted {
		return Grant{}, ErrDenied
	}
	_, err := tx.ExecContext(ctx, `INSERT INTO access_materials(id,owner,material_key)
		VALUES(?,?,?) ON CONFLICT(owner,material_key) DO NOTHING`, "m_"+hex.EncodeToString(randomBytes(16)), a.id, key)
	if err != nil {
		return Grant{}, err
	}
	var id string
	if err := tx.QueryRowContext(ctx, "SELECT id FROM access_materials WHERE owner=? AND material_key=?", a.id, key).
		Scan(&id); err != nil {
		return Grant{}, lookupError(err)
	}
	return resolve(ctx, tx, a, id)
}

// Share grants read-only access to a named, existing account. The link is an
// opaque locator. Guessing, copying or forwarding it grants no authority.
func (s *Store) Share(ctx context.Context, a Session, ref, recipient string) (string, error) {
	var link string
	err := s.write(ctx, func(tx *sql.Tx) error {
		if err := s.ValidateSessionTx(ctx, tx, a); err != nil {
			return err
		}
		// Require ownership even on the conflict path. Otherwise a caller
		// could retrieve an existing recipient's link by guessing the ID.
		if err := requireOwner(ctx, tx, a, ref); err != nil {
			return err
		}
		_, err := tx.ExecContext(ctx, `INSERT INTO access_shares(material,recipient,link)
			SELECT ?,id,? FROM access_accounts WHERE name=? AND id<>?
			ON CONFLICT(material,recipient) DO NOTHING`, ref, "s_"+hex.EncodeToString(randomBytes(32)), recipient, a.id)
		if err != nil {
			return err
		}
		return lookupError(tx.QueryRowContext(ctx, `SELECT r.link FROM access_shares r
			JOIN access_accounts a ON a.id=r.recipient WHERE r.material=? AND a.name=?`, ref, recipient).Scan(&link))
	})
	if err != nil {
		return "", err
	}
	return link, nil
}

func requireOwner(ctx context.Context, tx *sql.Tx, a Session, ref string) error {
	var id string
	return lookupError(tx.QueryRowContext(ctx, "SELECT id FROM access_materials WHERE id=? AND owner=?", ref, a.id).Scan(&id))
}

// ValidateShareTx guards the owner's delivery of a newly issued link. A
// concurrent revoke, deletion or regrant must also stop that late response.
// Only Resolve can authorize a recipient to read the referenced material.
func (s *Store) ValidateShareTx(ctx context.Context, tx *sql.Tx, a Session, link string) error {
	if err := s.ValidateSessionTx(ctx, tx, a); err != nil {
		return err
	}
	var id string
	return lookupError(tx.QueryRowContext(ctx, `SELECT m.id FROM access_shares r
		JOIN access_materials m ON m.id=r.material WHERE r.link=? AND m.owner=?`, link, a.id).Scan(&id))
}

// Revoke leaves the owner and every other recipient unaffected.
func (s *Store) Revoke(ctx context.Context, a Session, ref, recipient string) error {
	return s.write(ctx, func(tx *sql.Tx) error {
		if err := s.ValidateSessionTx(ctx, tx, a); err != nil {
			return err
		}
		if err := requireOwner(ctx, tx, a, ref); err != nil {
			return err
		}
		return requireOne(tx.ExecContext(ctx, `DELETE FROM access_shares
			WHERE material=? AND recipient=(SELECT id FROM access_accounts WHERE name=?)`, ref, recipient))
	})
}

func (s *Store) Delete(ctx context.Context, a Session, ref string) error {
	return s.write(ctx, func(tx *sql.Tx) error { return s.DeleteTx(ctx, tx, a, ref) })
}

// DeleteTx removes every link and the material's directory entry. Callers
// remove their payloads, derived data and jobs in this same transaction.
// Only an account-scoped fingerprint and the latest delete sequence remain
// to stop late publication, including requests without a known initial key.
func (s *Store) DeleteTx(ctx context.Context, tx *sql.Tx, a Session, ref string) error {
	if err := s.ValidateSessionTx(ctx, tx, a); err != nil {
		return err
	}
	g, err := resolve(ctx, tx, a, ref)
	if err != nil {
		return err
	}
	if !g.Owned() {
		return ErrDenied
	}
	fp := sha256.Sum256([]byte(a.id + g.key))
	if _, err := tx.ExecContext(ctx, "UPDATE access_accounts SET revision=revision+1 WHERE id=?", a.id); err != nil {
		return err
	}
	if _, err := tx.ExecContext(ctx, `INSERT INTO access_deletions(owner,fingerprint,revision)
		SELECT id,?,revision FROM access_accounts WHERE id=?
		ON CONFLICT(owner,fingerprint) DO UPDATE SET revision=excluded.revision`, fp[:], a.id); err != nil {
		return err
	}
	if _, err := tx.ExecContext(ctx, "DELETE FROM access_shares WHERE material=?", ref); err != nil {
		return err
	}
	return requireOne(tx.ExecContext(ctx, "DELETE FROM access_materials WHERE id=? AND owner=?", ref, a.id))
}
