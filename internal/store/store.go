// Package store owns versioned single-match data. Projections and interpretations are disposable.
package store

import (
	"bytes"
	"compress/gzip"
	"database/sql"
	"encoding/json"
	"errors"
	"io"
	"os"
	"path/filepath"
	"time"

	_ "modernc.org/sqlite"
)

var ErrMissing = sql.ErrNoRows

type DB struct {
	conn *sql.DB
}

func Open(root string) (*DB, error) {
	if root == "" {
		return nil, errors.New("missing store directory")
	}
	if err := os.MkdirAll(root, 0700); err != nil {
		return nil, err
	}
	db, err := sql.Open("sqlite", filepath.Join(root, "academy.sqlite"))
	if err != nil {
		return nil, err
	}
	db.SetMaxOpenConns(1)
	_, err = db.Exec(`PRAGMA foreign_keys=ON;
 PRAGMA busy_timeout=30000;
 CREATE TABLE IF NOT EXISTS parts(
 id TEXT, scope TEXT, version TEXT, digest TEXT, payload BLOB NOT NULL,
 PRIMARY KEY(id,scope,version,digest));
 CREATE TABLE IF NOT EXISTS facts(
 id TEXT, parser TEXT, source TEXT NOT NULL, payload BLOB NOT NULL, recording BLOB,
 PRIMARY KEY(id,parser));
 CREATE TABLE IF NOT EXISTS reports(
 id TEXT, parser TEXT, rules TEXT, payload BLOB NOT NULL,
 PRIMARY KEY(id,parser,rules), FOREIGN KEY(id,parser) REFERENCES facts(id,parser));
 CREATE TABLE IF NOT EXISTS explanations(
 id TEXT, parser TEXT, rules TEXT, cache_key TEXT PRIMARY KEY, mode TEXT, point TEXT,
 card BLOB NOT NULL, result BLOB NOT NULL, created INTEGER NOT NULL,
 FOREIGN KEY(id,parser,rules) REFERENCES reports(id,parser,rules));
 CREATE INDEX IF NOT EXISTS explanation_lookup ON explanations(id,point);`)
	if err != nil {
		db.Close()
		return nil, err
	}
	return &DB{db}, nil
}
func encode(x any) ([]byte, error) {
	var b bytes.Buffer
	w, _ := gzip.NewWriterLevel(&b, gzip.BestSpeed)
	if err := json.NewEncoder(w).Encode(x); err != nil {
		return nil, err
	}
	if err := w.Close(); err != nil {
		return nil, err
	}
	return b.Bytes(), nil
}
func decode(b []byte, x any) error {
	z, e := gzip.NewReader(bytes.NewReader(b))
	if e != nil {
		return e
	}
	defer z.Close()
	data, e := io.ReadAll(z)
	if e != nil {
		return e
	}
	return json.Unmarshal(data, x)
}

func (d *DB) Close() error { return d.conn.Close() }

func (d *DB) Part(id, scope, version, digest string, dst any) error {
	return d.load("SELECT payload FROM parts WHERE id=? AND scope=? AND version=? AND digest=?", dst, id, scope, version, digest)
}
func (d *DB) PutPart(id, scope, version, digest string, part any) error {
	payload, err := encode(part)
	if err != nil {
		return err
	}
	_, err = d.conn.Exec("INSERT INTO parts(id,scope,version,digest,payload) VALUES(?,?,?,?,?) ON CONFLICT DO NOTHING", id, scope, version, digest, payload)
	return err
}

type Key struct{ ID, Parser, Rules string }

func (d *DB) Facts(k Key, out any) error {
	return d.load("SELECT payload FROM facts WHERE id=? AND parser=?", out, k.ID, k.Parser)
}
func (d *DB) Recording(k Key, out any) error {
	return d.load("SELECT recording FROM facts WHERE id=? AND parser=? AND recording IS NOT NULL", out, k.ID, k.Parser)
}
func (d *DB) Report(k Key, out any) error {
	return d.load("SELECT payload FROM reports WHERE id=? AND parser=? AND rules=?", out, k.ID, k.Parser, k.Rules)
}
func (d *DB) load(query string, out any, args ...any) error {
	var payload []byte
	if err := d.conn.QueryRow(query, args...).Scan(&payload); err != nil {
		return err
	}
	return decode(payload, out)
}

// Commit makes a new projection and report visible together. Compression and
// expensive analysis finish before SQLite takes a write lock.
func (d *DB) Commit(k Key, source string, facts, recording, report any) error {
	var data, raw []byte
	var err error
	if facts != nil {
		if data, err = encode(facts); err != nil {
			return err
		}
	}
	if recording != nil {
		if raw, err = encode(recording); err != nil {
			return err
		}
	}
	result, err := encode(report)
	if err != nil {
		return err
	}
	tx, err := d.conn.Begin()
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if facts != nil {
		if _, err = tx.Exec("INSERT INTO facts(id,parser,source,payload,recording) VALUES(?,?,?,?,?) ON CONFLICT(id,parser) DO NOTHING", k.ID, k.Parser, source, data, raw); err != nil {
			return err
		}
	}
	if _, err = tx.Exec("INSERT INTO reports(id,parser,rules,payload) VALUES(?,?,?,?) ON CONFLICT(id,parser,rules) DO UPDATE SET payload=excluded.payload", k.ID, k.Parser, k.Rules, result); err != nil {
		return err
	}
	return tx.Commit()
}

func (d *DB) Cached(key string) ([]byte, error) {
	var result []byte
	err := d.conn.QueryRow("SELECT result FROM explanations WHERE cache_key=?", key).Scan(&result)
	return result, err
}
func (d *DB) SaveAnswer(k Key, key, mode, point string, data, result []byte) error {
	_, err := d.conn.Exec("INSERT INTO explanations VALUES (?,?,?,?,?,?,?,?,?) ON CONFLICT(cache_key) DO NOTHING", k.ID, k.Parser, k.Rules, key, mode, point, data, result, time.Now().Unix())
	return err
}

type Match struct {
	ID, Source   string
	Explanations int
}

// PreferredParser resolves one match without loading its compressed facts.
// A new match defaults to the current parser.
func (d *DB) PreferredParser(id, current, legacy string) (string, error) {
	var parser string
	err := d.conn.QueryRow(`SELECT parser FROM facts WHERE id=? AND parser IN (?,?)
        ORDER BY parser=? DESC LIMIT 1`, id, current, legacy, current).Scan(&parser)
	if errors.Is(err, ErrMissing) {
		return current, nil
	}
	return parser, err
}

func (d *DB) List(parser string) ([]Match, error) {
	return d.ListPreferred(parser, parser)
}

func (d *DB) ListPreferred(current, legacy string) ([]Match, error) {
	rows, e := d.conn.Query(`SELECT f.id,f.source,
        (SELECT count(*) FROM explanations e WHERE e.id=f.id AND e.parser=f.parser)
        FROM facts f WHERE f.parser=? OR (f.parser=? AND NOT EXISTS
        (SELECT 1 FROM facts n WHERE n.id=f.id AND n.parser=?))
        ORDER BY f.id`, current, legacy, current)
	if e != nil {
		return nil, e
	}
	defer rows.Close()
	out := []Match{}
	for rows.Next() {
		var m Match
		if e = rows.Scan(&m.ID, &m.Source, &m.Explanations); e != nil {
			return nil, e
		}
		out = append(out, m)
	}

	return out, rows.Err()
}
