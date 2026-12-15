package intake

import (
	"context"
	"encoding/json"
	"errors"
	"os"
	"path/filepath"
	"strconv"

	"github.com/YJM1024/aoe2-academy/internal/access"
	"github.com/YJM1024/aoe2-academy/internal/alignment"
	"github.com/YJM1024/aoe2-academy/internal/capability"
	"github.com/YJM1024/aoe2-academy/internal/ingest"
	"github.com/YJM1024/aoe2-academy/internal/sage"
)

type envelope struct {
	Root   string    `json:"root"`
	Report *material `json:"report"`
}

type stored struct {
	grant  access.Grant
	report *material
	source *sage.Source
}

type summary struct {
	ID     string `json:"id"`
	Kind   string `json:"kind"`
	Parser string `json:"parser"`
}

func (l *library) list(ctx context.Context, s access.Session) ([]summary, []access.Grant, error) {
	rows, err := l.db.QueryContext(ctx, "SELECT id,kind,parser FROM intake_materials WHERE owner=? ORDER BY rowid", s.ID())
	if err != nil {
		return nil, nil, err
	}
	defer rows.Close()
	items := []summary{}
	var grants []access.Grant
	for rows.Next() {
		var item summary
		if err := rows.Scan(&item.ID, &item.Kind, &item.Parser); err != nil {
			return nil, nil, err
		}
		g, e := l.acl.Resolve(ctx, s, item.ID)
		if e != nil {
			return nil, nil, e
		}
		items = append(items, item)
		grants = append(grants, g)
	}
	return items, grants, rows.Err()
}

func (l *library) read(ctx context.Context, s access.Session, ref string) (*stored, error) {
	g, err := l.acl.Resolve(ctx, s, ref)
	if err != nil {
		return nil, err
	}
	var slot, sum, manifest, kind string
	err = l.db.QueryRowContext(ctx, "SELECT slot,checksum,digest,kind FROM intake_materials WHERE id=? AND owner=? AND parser=?", g.ID(), g.Owner(), revision).Scan(&slot, &sum, &manifest, &kind)
	if err != nil {
		return nil, access.ErrDenied
	}
	if !filepath.IsLocal(slot) || filepath.Base(slot) != slot || len(slot) != 32 {
		return nil, errIntegrity
	}
	parent := l.dir(slot)
	path := filepath.Join(parent, "report.json")
	dir, err := os.Lstat(parent)
	if err != nil || !dir.IsDir() || dir.Mode().Perm()&0077 != 0 {
		return nil, errIntegrity
	}
	st, err := os.Lstat(path)
	if err != nil || !st.Mode().IsRegular() || st.Mode().Perm() != 0400 {
		return nil, errIntegrity
	}
	raw, err := os.ReadFile(path)
	if err != nil || digest(raw) != sum {
		return nil, errIntegrity
	}
	var env envelope
	if json.Unmarshal(raw, &env) != nil || env.Report == nil || env.Root == "." || !filepath.IsLocal(env.Root) || filepath.Base(env.Root) != env.Root {
		return nil, errIntegrity
	}
	m := env.Report
	if m.key() != g.Key() || m.Parser != revision || m.Manifest != manifest || m.Kind != kind || m.Support.Key.Source != kind ||
		(kind == "recording") != (m.Recording != nil) || (kind == "sage") != (m.Observation != nil) {
		return nil, errIntegrity
	}
	if _, err = capability.Match(m.Support, m.Support.Key); err != nil {
		return nil, err
	}
	src := &ingest.Source{Root: filepath.Join(parent, env.Root), Digest: m.Manifest, Format: m.Kind, Files: map[string]string{}, SHA256: m.Files, RecordingSHA256: m.RecordingSHA, TransportSHA256: m.Transport}
	for name := range m.Files {
		if filepath.Base(name) != name || !filepath.IsLocal(name) {
			return nil, errIntegrity
		}
		src.Files[name] = filepath.Join(src.Root, name)
	}
	if err = src.VerifyContext(ctx); err != nil {
		return nil, err
	}
	m.ID = g.ID()
	rows, err := l.db.QueryContext(ctx, "SELECT DISTINCT transport FROM intake_receipts WHERE material=? AND transport<>'' ORDER BY transport", g.ID())
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	for rows.Next() {
		var hash string
		if err = rows.Scan(&hash); err != nil {
			return nil, err
		}
		m.Transports = append(m.Transports, hash)
	}
	if err = rows.Err(); err != nil {
		return nil, err
	}
	return &stored{g, m, &sage.Source{Digest: src.Digest, Files: src.Files}}, nil
}

var errRow = errors.New("unavailable row")

func (m *stored) row(ctx context.Context, table, raw string) (any, error) {
	n, err := strconv.Atoi(raw)
	if err != nil || n < 1 {
		return nil, errUsage
	}
	if r := m.report.Recording; r != nil {
		if table != "commands" || n > len(r.Timeline) {
			return nil, errRow
		}
		return r.Timeline[n-1], nil
	}
	switch table {
	case "world", "players", "events", "commands", "entities", "map", "fow":
		r, e := m.source.Lookup(ctx, table, n)
		if e != nil {
			if ctx.Err() != nil {
				return nil, ctx.Err()
			}
			return nil, errRow
		}
		return r, nil
	default:
		return nil, errRow
	}
}

// The transcription and the independent read must both resolve to this
// export. Even a second authorized material cannot supply a different game.
func (m *stored) align(ctx context.Context, ref *stored) (alignment.Report, error) {
	if m.report.Observation == nil || ref.report.Observation == nil || ref.report.Manifest != m.report.Manifest {
		return alignment.Report{}, alignment.ErrIdentity
	}
	current, err := m.source.Observe(ctx, nil)
	if err != nil {
		return alignment.Report{}, err
	}
	return alignment.CheckObservation(ctx, ref.source, current.Facts, current.PlayerRows)
}
