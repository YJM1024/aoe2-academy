package intake

import (
	"context"
	"database/sql"
	"errors"
	"io"
	"os"
	"path/filepath"
	"strconv"
	"strings"

	"github.com/YJM1024/aoe2-academy/internal/access"
	"github.com/YJM1024/aoe2-academy/internal/alignment"
	"github.com/YJM1024/aoe2-academy/internal/compat"
	"github.com/YJM1024/aoe2-academy/internal/projection"
	"github.com/YJM1024/aoe2-academy/internal/replaypack"
	"github.com/YJM1024/aoe2-academy/internal/replayport"
	"github.com/YJM1024/aoe2-academy/internal/statefeed"
	"github.com/YJM1024/aoe2-academy/internal/synctime"
)

const maxResponse = 64 << 20

var errOutput = errors.New("response limit")
var errUnpacked = errors.New("pack required")
var errMissingTrack = errors.New("event track unavailable")

type extension struct {
	Missing   []string             `json:"missing_tracks,omitempty"`
	History   any                  `json:"history,omitempty"`
	Sync      *synctime.Report     `json:"sync,omitempty"`
	Pack      *replaypack.Manifest `json:"pack,omitempty"`
	Verify    *replaypack.Manifest `json:"verify,omitempty"`
	Seek      *statefeed.Frame     `json:"seek,omitempty"`
	Requested *int64               `json:"requested_ms,omitempty"`
	Events    *[]statefeed.Event   `json:"events,omitempty"`
	View      *playerFrame         `json:"view,omitempty"`
	Play      any                  `json:"play,omitempty"`
	Export    *replaypack.Manifest `json:"export,omitempty"`
	Offline   *offlineResult       `json:"offline,omitempty"`
	Migrate   *replaypack.Manifest `json:"migrate,omitempty"`
	Block     *blockFailure        `json:"block,omitempty"`
}

type offlineResult struct {
	Header   *statefeed.Header   `json:"header,omitempty"`
	Protocol string              `json:"protocol"`
	Manifest replaypack.Manifest `json:"manifest"`
	Frame    *statefeed.Frame    `json:"frame,omitempty"`
	Events   *[]statefeed.Event  `json:"events,omitempty"`
}
type blockFailure struct {
	Reason  string `json:"reason"`
	ID      int    `json:"id"`
	FirstMS int64  `json:"first_ms"`
	LastMS  int64  `json:"last_ms"`
}

func badBlock(err error) *blockFailure {
	var b *replaypack.BlockError
	if errors.As(err, &b) {
		return &blockFailure{b.Reason, b.ID, b.FirstMS, b.LastMS}
	}
	return nil
}
func isNew(name string) bool {
	switch name {
	case "history", "sync", "pack", "verify", "events", "seek", "play", "view", "export", "share-view", "offline", "migrate":
		return true
	}
	return false
}

func millis(s string) (int64, error) {
	v, err := strconv.ParseUint(s, 10, 63)
	if err != nil {
		return 0, errUsage
	}
	return int64(v), nil
}
func readEvents(ctx context.Context, r *replaypack.Reader, args []string) (*[]statefeed.Event, error) {
	from, e := millis(args[0])
	if e != nil {
		return nil, e
	}
	end, e := millis(args[1])
	if e != nil || end < from {
		return nil, errUsage
	}
	events := []statefeed.Event{}
	if end > from {
		e = r.Events(ctx, from, end-1, func(v statefeed.Event) error {
			if len(events) >= 65536 {
				return errOutput
			}
			events = append(events, v)
			return nil
		})
	}
	return &events, e
}

func (l *library) archiveCommand(ctx context.Context, c request, out response, t Terminal) (response, error) {
	a := c.args
	s := out.session
	if c.name == "history" || c.name == "sync" {
		return l.compare(ctx, c, out)
	}
	if c.name == "view" || (c.name == "play" && strings.HasPrefix(a[0], "v_")) {
		g, err := l.acl.ResolveView(ctx, s, a[0])
		if err != nil {
			return out, err
		}
		out.viewGrant = &g
	} else {
		g, err := l.acl.Resolve(ctx, s, a[0])
		if err != nil {
			return out, err
		}
		out.grants = []access.Grant{g}
		if !g.Owned() && (c.name == "pack" || c.name == "export" || c.name == "share-view") {
			return out, access.ErrDenied
		}
		if c.name == "pack" {
			m, err := l.read(ctx, s, a[0])
			if err != nil {
				return out, err
			}
			if m.grant != g || m.report.Observation == nil {
				return out, errIntegrity
			}
			out.Pack, err = l.build(ctx, s, m)
			return out, err
		}
	}
	ar, err := l.controlled(ctx, out)
	if err != nil {
		return out, err
	}
	defer ar.close()
	r := ar.reader
	manifest := r.Manifest()
	switch c.name {
	case "share-view":
		if c.until < manifest.FirstMS || c.until > manifest.LastMS {
			return out, access.ErrDenied
		}
		p, e := projection.Restrict(r, c.seat, c.until)
		if e != nil {
			return out, access.ErrDenied
		}
		if _, e = p.Seek(ctx, c.until); e != nil {
			return out, access.ErrDenied
		}
		out.Link, err = l.acl.ShareView(ctx, s, a[0], a[1], c.seat, c.until)
	case "view":
		ms, e := millis(a[1])
		if e != nil {
			return out, e
		}
		g := out.viewGrant
		if ms > g.Until() {
			return out, access.ErrDenied
		}
		p, e := projection.Restrict(r, g.Seat(), g.Until())
		if e != nil {
			return out, e
		}
		f, e := p.Seek(ctx, ms)
		if e != nil {
			return out, e
		}
		out.View = visible(f)
	case "play":
		return l.play(ctx, c, t, out, r, a[1], nil)
	case "verify":
		err = r.Verify(ctx)
		out.Verify = &manifest
	case "events":
		out.Events, err = readEvents(ctx, r, a[1:])
	case "seek":
		ms, e := millis(a[1])
		if e != nil {
			return out, e
		}
		f, e := r.Seek(ctx, ms)
		if e != nil {
			return out, e
		}
		out.Requested = &ms
		out.Seek = &f
	case "export":
		err = l.export(ctx, s, out.grants[0], ar, a[1])
		out.Export = &manifest
	default:
		return out, errUsage
	}
	return out, err
}

// A reference never bypasses the material checks, including when the same
// snapshot is accessible under a second full grant.
func (l *library) compare(ctx context.Context, c request, out response) (response, error) {
	m, e := l.read(ctx, out.session, c.args[0])
	if e != nil {
		return out, e
	}
	out.grants = []access.Grant{m.grant}
	ref := m
	if len(c.args) > 1 {
		ref, e = l.read(ctx, out.session, c.args[1])
		if e != nil {
			return out, e
		}
		out.grants = append(out.grants, ref.grant)
		if m.report.Manifest != ref.report.Manifest || m.report.Kind != ref.report.Kind {
			return out, compat.ErrIdentity
		}
	}
	if c.name == "sync" {
		if m.report.Observation == nil {
			return out, synctime.ErrIdentity
		}
		report, e := synctime.Check(ctx, m.source, ref.source)
		out.Sync = &report
		return out, e
	}
	support, e := c.match(m.report.Support)
	if e != nil {
		return out, e
	}
	out.Support = &support
	if rec := m.report.Recording; rec != nil {
		previous, e := compat.Inspect(*rec, support.Key)
		if e != nil {
			return out, e
		}
		raw, e := os.Open(ref.source.Files["match.aoe2record"])
		if e != nil {
			return out, errIntegrity
		}
		defer raw.Close()
		current, e := compat.Reparse(ctx, raw, support.Key)
		if e != nil {
			return out, e
		}
		result, e := compat.Compare(previous, current)
		if e != nil {
			return out, e
		}
		out.History = result
		if result.Status == "different" {
			out.Support = nil
		}
		decision, e := replayport.CheckRecording(ctx, rec)
		out.Replay = &decision
		return out, e
	}
	check, e := m.align(ctx, ref)
	if e != nil {
		return out, e
	}
	out.Alignment = &check
	ar, e := l.controlled(ctx, out)
	if errors.Is(e, errUnpacked) {
		out.observationHistory(check, nil, false)
		return out, nil
	}
	if e != nil {
		return out, e
	}
	defer ar.close()
	diff, e := ar.reader.Compare(ctx, ref.source)
	if e != nil {
		return out, e
	}
	out.observationHistory(check, diff, true)
	return out, nil
}

// The independent read and the archive comparison have different coverage.
// Keep both pieces of evidence, including when the other is unavailable.
func (out *response) observationHistory(check alignment.Report, diff *replaypack.Difference, packed bool) {
	status := "equal"
	var first any
	h := map[string]any{"source": "sage", "independent_engine": false, "packed": packed}
	if !packed {
		status = "unverified"
		h["reason"] = "请先用 pack 生成同源归档。"
	}
	if check.Status != "matched" {
		status = "unverified"
		h["alignment_reason"] = check.Reason
	}
	if d := check.First; d != nil {
		status = "different"
		first = map[string]any{"track": d.Track, "at_ms": d.AtMS, "last_match_ms": d.LastMatchMS, "window": d.Window, "row": d.Row, "field": d.Field, "expected": d.Expected, "actual": d.Actual, "entity": d.Entity, "tolerance": d.Tolerance}
	}
	if diff != nil {
		status = "different"
		h["archive_difference"] = diff
		if check.First == nil || diff.AtMS < check.First.AtMS {
			first = diff
		}
	}
	if status != "equal" {
		out.Support = nil
	}
	h["status"], h["first"] = status, first
	out.History = h
}

// The prefix prevents an operator-supplied offline path from accepting the
// protected representation, even when -home points at another library.
const privateMagic = "INTAKE-PRIVATE-1\n"

type archive struct {
	file   *os.File
	bytes  *io.SectionReader
	reader *replaypack.Reader
}

func (a *archive) close() { a.reader.Invalidate(); a.file.Close() }

func (l *library) slot(ctx context.Context, id, key string) (string, string, error) {
	var slot, sum string
	err := l.db.QueryRowContext(ctx, "SELECT slot,digest FROM intake_materials WHERE id=? AND kind='sage' AND parser=?", id, revision).Scan(&slot, &sum)
	if err != nil || key != revision+"/sage/"+sum || !filepath.IsLocal(slot) || filepath.Base(slot) != slot || len(slot) != 32 {
		return "", "", access.ErrDenied
	}
	dir := l.dir(slot)
	st, e := os.Lstat(dir)
	if e != nil || !st.IsDir() || st.Mode().Perm()&0077 != 0 {
		return "", "", errIntegrity
	}
	return dir, sum, nil
}
func (l *library) controlled(ctx context.Context, out response) (*archive, error) {
	var id, key string
	if g := out.viewGrant; g != nil {
		id, key = g.ID(), g.Key()
	} else {
		id, key = out.grants[0].ID(), out.grants[0].Key()
	}
	dir, sum, e := l.slot(ctx, id, key)
	if e != nil {
		return nil, e
	}
	var root string
	e = l.db.QueryRowContext(ctx, "SELECT root FROM intake_archives WHERE material=? AND source=?", id, sum).Scan(&root)
	if errors.Is(e, sql.ErrNoRows) {
		return nil, errUnpacked
	}
	if e != nil {
		return nil, e
	}
	f, st, e := regular(filepath.Join(dir, "archive.pack"))
	if e != nil {
		return nil, e
	}
	ok := false
	defer func() {
		if !ok {
			f.Close()
		}
	}()
	b := make([]byte, len(privateMagic))
	if _, e = io.ReadFull(f, b); e != nil || string(b) != privateMagic || st.Mode().Perm() != 0400 {
		return nil, errIntegrity
	}
	section := io.NewSectionReader(f, int64(len(b)), st.Size()-int64(len(b)))
	r, e := replaypack.Open(ctx, section, section.Size())
	if e != nil {
		return nil, e
	}
	if r.Manifest().SourceSHA256 != sum || r.Manifest().RootSHA256 != root {
		return nil, errIntegrity
	}
	ok = true
	return &archive{f, section, r}, nil
}
