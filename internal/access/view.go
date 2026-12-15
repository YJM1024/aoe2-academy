package access

import (
	"context"
	"database/sql"
	"encoding/hex"
	"strings"
)

// Keep player references in a disjoint namespace. The triggers are also
// enforced when an older binary opens this database. RAISE(IGNORE) makes
// the following exact lookup fail identically to an absent recipient.
const viewSchema = `
CREATE TABLE IF NOT EXISTS access_views(
 material TEXT NOT NULL REFERENCES access_materials(id) ON DELETE CASCADE,
 recipient TEXT NOT NULL REFERENCES access_accounts(id),
 link TEXT NOT NULL UNIQUE,
 seat INTEGER NOT NULL CHECK(seat IN (1,2)),
 until_ms INTEGER NOT NULL CHECK(until_ms>=0),
 PRIMARY KEY(material,recipient)
) STRICT;
CREATE TRIGGER IF NOT EXISTS access_no_upgrade BEFORE INSERT ON access_shares
WHEN EXISTS (SELECT 1 FROM access_views WHERE material=NEW.material AND recipient=NEW.recipient)
BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS access_no_overlap BEFORE INSERT ON access_views
WHEN EXISTS (SELECT 1 FROM access_shares WHERE material=NEW.material AND recipient=NEW.recipient)
BEGIN SELECT RAISE(IGNORE); END;
`

// ViewGrant is deliberately not convertible to a full read grant.
type ViewGrant struct {
	grant Grant
	seat  int
	until int64
}

func (v ViewGrant) ID() string   { return v.grant.id }
func (v ViewGrant) Seat() int    { return v.seat }
func (v ViewGrant) Until() int64 { return v.until }
func (v ViewGrant) Key() string  { return v.grant.key }

func (s *Store) ShareView(ctx context.Context, a Session, id, name string, seat int, until int64) (string, error) {
	if (seat != 1 && seat != 2) || until < 0 {
		return "", ErrDenied
	}
	var link string
	err := s.write(ctx, func(tx *sql.Tx) error {
		if err := s.ValidateSessionTx(ctx, tx, a); err != nil {
			return err
		}
		if err := requireOwner(ctx, tx, a, id); err != nil {
			return err
		}
		_, err := tx.ExecContext(ctx, `INSERT INTO access_views(material,recipient,link,seat,until_ms)
    SELECT ?,id,?,?,? FROM access_accounts WHERE name=? AND id<>?
    ON CONFLICT(material,recipient) DO NOTHING`, id, "v_"+hex.EncodeToString(randomBytes(32)), seat, until, name, a.id)
		if err != nil {
			return err
		}
		return lookupError(tx.QueryRowContext(ctx, `SELECT v.link FROM access_views v JOIN access_accounts a ON a.id=v.recipient
    WHERE material=? AND a.name=? AND seat=? AND until_ms=?`, id, name, seat, until).Scan(&link))
	})
	if err != nil {
		return "", err
	}
	return link, nil
}

func (s *Store) RevokeView(ctx context.Context, a Session, id, name string) error {
	return s.write(ctx, func(tx *sql.Tx) error {
		if err := s.ValidateSessionTx(ctx, tx, a); err != nil {
			return err
		}
		if err := requireOwner(ctx, tx, a, id); err != nil {
			return err
		}
		return requireOne(tx.ExecContext(ctx, `DELETE FROM access_views WHERE material=? AND recipient=(SELECT id FROM access_accounts WHERE name=?)`, id, name))
	})
}

func readView(ctx context.Context, r reader, a Session, link string) (ViewGrant, error) {
	if len(link) != 66 || !strings.HasPrefix(link, "v_") {
		return ViewGrant{}, ErrDenied
	}
	v := ViewGrant{grant: Grant{viewer: a.id, session: a.digest, ref: link}}
	err := r.QueryRowContext(ctx, `SELECT m.id,m.owner,m.material_key,v.seat,v.until_ms FROM access_views v
  JOIN access_materials m ON m.id=v.material JOIN access_sessions s ON s.actor=v.recipient
  WHERE s.actor=? AND s.digest=? AND s.expires>unixepoch() AND v.link=?`, a.id, a.digest[:], link).
		Scan(&v.grant.id, &v.grant.owner, &v.grant.key, &v.seat, &v.until)
	if err != nil {
		return ViewGrant{}, lookupError(err)
	}
	return v, nil
}

func (s *Store) ResolveView(ctx context.Context, a Session, link string) (ViewGrant, error) {
	return readView(ctx, s.db, a, link)
}

func (s *Store) ValidateViewTx(ctx context.Context, tx *sql.Tx, a Session, v ViewGrant) error {
	if err := s.ValidateSessionTx(ctx, tx, a); err != nil {
		return err
	}
	current, err := readView(ctx, tx, a, v.grant.ref)
	if err != nil {
		return err
	}
	if current != v {
		return ErrDenied
	}
	return nil
}

func (s *Store) ValidateViewLinkTx(ctx context.Context, tx *sql.Tx, a Session, link string) error {
	if err := s.ValidateSessionTx(ctx, tx, a); err != nil {
		return err
	}
	var id string
	return lookupError(tx.QueryRowContext(ctx, `SELECT m.id FROM access_views v JOIN access_materials m ON m.id=v.material
    WHERE v.link=? AND m.owner=?`, link, a.id).Scan(&id))
}
