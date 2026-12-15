// Package access owns local accounts and the private material directory.
// One SQLite database is one trust domain. The CLI owns that database and
// shares its transactions with jobs and the material store.
package access

import (
	"context"
	"crypto/pbkdf2"
	"crypto/rand"
	"crypto/sha256"
	"crypto/subtle"
	"database/sql"
	"encoding/base64"
	"encoding/hex"
	"errors"
	"strings"
	"unicode"
	"unicode/utf8"
)

var (
	// Absent, expired, deleted and inaccessible resources share a public error.
	ErrDenied   = errors.New("凭据无效或资源不可用")
	ErrTaken    = errors.New("账户名已被使用")
	ErrName     = errors.New("账户名应有 1 至 64 个字符，以字母或数字开头，可含字母、数字、点、下划线和连字符")
	ErrPassword = errors.New("口令至少 12 个字符，最多 1024 字节，不可含空字符或换行")
)

// Session is acquired with Authenticate. Only ID and Name are suitable for
// identifying the current account. Never obtain the actor from CLI flags.
type Session struct {
	id, name string
	digest   [sha256.Size]byte
	revision int64 // deletion sequence when the request began
}

func (s Session) ID() string   { return s.id }
func (s Session) Name() string { return s.name }

type Store struct{ db *sql.DB }

// New installs the access schema. The caller configures SQLite (including a
// busy timeout) and retains ownership of db.
func New(ctx context.Context, db *sql.DB) (*Store, error) {
	s := &Store{db}
	err := s.write(ctx, func(tx *sql.Tx) error {
		_, err := tx.ExecContext(ctx, `
CREATE TABLE IF NOT EXISTS access_accounts(
	id TEXT PRIMARY KEY,
	name TEXT NOT NULL UNIQUE,
	salt BLOB NOT NULL CHECK(length(salt)=16),
	verifier BLOB NOT NULL CHECK(length(verifier)=32),
	revision INTEGER NOT NULL DEFAULT 0
) STRICT;
CREATE TABLE IF NOT EXISTS access_sessions(
	digest BLOB PRIMARY KEY CHECK(length(digest)=32),
	actor TEXT NOT NULL REFERENCES access_accounts(id),
	expires INTEGER NOT NULL
) STRICT;
CREATE INDEX IF NOT EXISTS access_expiry ON access_sessions(expires);
`+materialSchema)
		return err
	})
	if err != nil {
		return nil, err
	}
	return s, nil
}

func (s *Store) write(ctx context.Context, fn func(*sql.Tx) error) error {
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err := fn(tx); err != nil {
		return err
	}
	return tx.Commit()
}

func randomBytes(n int) []byte {
	buf := make([]byte, n)
	rand.Read(buf)
	return buf
}

func validName(name string) bool {
	if name == "" || len(name) > 64*utf8.UTFMax || utf8.RuneCountInString(name) > 64 {
		return false
	}
	for i, r := range name {
		if !unicode.IsLetter(r) && !unicode.IsDigit(r) && (i == 0 || !strings.ContainsRune("._-", r)) {
			return false
		}
	}
	return true
}

func validPassword(password string) bool {
	return len(password) <= 1024 && utf8.ValidString(password) && utf8.RuneCountInString(password) >= 12 &&
		!strings.ContainsAny(password, "\x00\r\n")
}

// The V0.2 verifier format is PBKDF2-HMAC-SHA256 with a 128-bit salt.
// Changes to this format need a credential migration.
func derive(password string, salt []byte) ([]byte, error) {
	return pbkdf2.Key(sha256.New, password, salt, 600000, sha256.Size)
}

func (s *Store) Register(ctx context.Context, name, password string) error {
	if !validName(name) {
		return ErrName
	}
	if !validPassword(password) {
		return ErrPassword
	}
	salt := randomBytes(16)
	verifier, err := derive(password, salt)
	if err != nil {
		return err
	}
	result, err := s.db.ExecContext(ctx, `INSERT INTO access_accounts(id,name,salt,verifier)
		VALUES(?,?,?,?) ON CONFLICT(name) DO NOTHING`, "u_"+hex.EncodeToString(randomBytes(16)), name, salt, verifier)
	if err != nil {
		return err
	}
	if n, err := result.RowsAffected(); err != nil {
		return err
	} else if n == 0 {
		return ErrTaken
	}
	return nil
}

// Login returns the sole plaintext copy of a 24-hour bearer token. The
// database contains only its digest. Password hashing never holds a DB lock.
func (s *Store) Login(ctx context.Context, name, password string) (string, error) {
	if !validName(name) || !validPassword(password) {
		return "", ErrDenied
	}
	var id string
	var salt, verifier []byte
	err := s.db.QueryRowContext(ctx, "SELECT id,salt,verifier FROM access_accounts WHERE name=?", name).
		Scan(&id, &salt, &verifier)
	if errors.Is(err, sql.ErrNoRows) {
		// Perform the same expensive check for unknown accounts.
		salt, verifier = randomBytes(16), make([]byte, sha256.Size)
	} else if err != nil {
		return "", err
	}
	actual, err := derive(password, salt)
	if err != nil {
		return "", err
	}
	if subtle.ConstantTimeCompare(actual, verifier) != 1 || id == "" {
		return "", ErrDenied
	}
	token := base64.RawURLEncoding.EncodeToString(randomBytes(32))
	digest := sha256.Sum256([]byte(token))
	err = s.write(ctx, func(tx *sql.Tx) error {
		if _, err := tx.ExecContext(ctx, "DELETE FROM access_sessions WHERE expires<=unixepoch()"); err != nil {
			return err
		}
		_, err := tx.ExecContext(ctx, `INSERT INTO access_sessions(digest,actor,expires)
			VALUES(?,?,unixepoch()+86400)`, digest[:], id)
		return err
	})
	if err != nil {
		return "", err
	}
	return token, nil
}

func (s *Store) Logout(ctx context.Context, token string) error {
	if len(token) != base64.RawURLEncoding.EncodedLen(32) {
		return ErrDenied
	}
	digest := sha256.Sum256([]byte(token))
	return requireOne(s.db.ExecContext(ctx, "DELETE FROM access_sessions WHERE digest=?", digest[:]))
}

func (s *Store) Authenticate(ctx context.Context, token string) (Session, error) {
	if len(token) != base64.RawURLEncoding.EncodedLen(32) {
		return Session{}, ErrDenied
	}
	a := Session{digest: sha256.Sum256([]byte(token))}
	err := s.db.QueryRowContext(ctx, `SELECT a.id,a.name,a.revision
		FROM access_sessions s JOIN access_accounts a ON a.id=s.actor
		WHERE s.digest=? AND s.expires>unixepoch()`, a.digest[:]).Scan(&a.id, &a.name, &a.revision)
	if err != nil {
		return Session{}, lookupError(err)
	}
	return a, nil
}

func lookupError(err error) error {
	if errors.Is(err, sql.ErrNoRows) {
		return ErrDenied
	}
	return err
}

func requireOne(result sql.Result, err error) error {
	if err != nil {
		return err
	}
	n, err := result.RowsAffected()
	if err == nil && n != 1 {
		return ErrDenied
	}
	return err
}

// ValidateSessionTx serializes the final check with logout, revocation and
// deletion even on a deferred transaction. Hold the transaction through the
// short output or publication step. Do expensive work outside the lock.
func (s *Store) ValidateSessionTx(ctx context.Context, tx *sql.Tx, a Session) error {
	return requireOne(tx.ExecContext(ctx, `UPDATE access_sessions SET actor=actor
		WHERE digest=? AND actor=? AND expires>unixepoch()`, a.digest[:], a.id))
}
