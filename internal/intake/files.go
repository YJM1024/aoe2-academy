package intake

import (
	"context"
	"crypto/rand"
	"crypto/sha256"
	"database/sql"
	"encoding/hex"
	"errors"
	"io"
	"os"
	"path/filepath"
	"strings"

	"github.com/YJM1024/aoe2-academy/internal/access"
	"github.com/YJM1024/aoe2-academy/internal/replaypack"
)

func regular(path string) (*os.File, os.FileInfo, error) {
	before, e := os.Lstat(path)
	if e != nil || !before.Mode().IsRegular() {
		return nil, nil, errIntegrity
	}
	f, e := os.Open(path)
	if e != nil {
		return nil, nil, errIntegrity
	}
	st, e := f.Stat()
	if e != nil || !os.SameFile(before, st) || !st.Mode().IsRegular() {
		f.Close()
		return nil, nil, errIntegrity
	}
	return f, st, nil
}

func unchanged(path string, st os.FileInfo) bool {
	v, e := os.Lstat(path)
	return e == nil && os.SameFile(st, v) && st.Size() == v.Size() && st.ModTime() == v.ModTime()
}

// Stage under the private library for controlled exports, or next to an
// operator-controlled migration output. Pin the directory during writes.
const stagePrefix = ".intake-"

type pendingFile struct {
	root       *os.Root
	parent     string
	dir        os.FileInfo
	tmp, final string
	file       *os.File
	prefix     [8]byte
	used       int
}

func stageFile(path string) (*pendingFile, error) {
	dir, base := filepath.Split(filepath.Clean(path))
	if dir == "" {
		dir = "."
	}
	if !filepath.IsLocal(base) || base == "." {
		return nil, errUsage
	}
	st, e := os.Lstat(dir)
	if e != nil || !st.IsDir() {
		return nil, errIntegrity
	}
	root, e := os.OpenRoot(dir)
	if e != nil {
		return nil, errIntegrity
	}
	tmp := stagePrefix + hex.EncodeToString(randomBuffer())
	f, e := root.OpenFile(tmp, os.O_RDWR|os.O_CREATE|os.O_EXCL, 0600)
	if e != nil {
		root.Close()
		return nil, e
	}
	return &pendingFile{root: root, parent: dir, dir: st, tmp: tmp, final: base, file: f}, nil
}
func randomBuffer() []byte {
	var b [16]byte
	rand.Read(b[:])
	return b[:]
}

// Hide the standalone signature throughout copying and verification. A
// killed process can leave a staging file, but offline cannot read it.
// Only the final, authorized publication writes the original eight bytes.
func (p *pendingFile) Write(b []byte) (int, error) {
	saved := copy(p.prefix[p.used:], b)
	if saved > 0 {
		if _, err := p.file.Write(make([]byte, saved)); err != nil {
			return 0, err
		}
		p.used += saved
	}
	n, err := p.file.Write(b[saved:])
	return saved + n, err
}
func (p *pendingFile) ReadAt(b []byte, offset int64) (int, error) {
	if offset < 0 {
		return 0, errIntegrity
	}
	saved := 0
	if offset < int64(p.used) {
		saved = copy(b, p.prefix[offset:p.used])
		if saved == len(b) {
			return saved, nil
		}
	}
	n, err := p.file.ReadAt(b[saved:], offset+int64(saved))
	return saved + n, err
}
func (p *pendingFile) close() {
	p.file.Close()
	p.root.Remove(p.tmp)
	p.root.Close()
}
func (p *pendingFile) validate(ctx context.Context) error {
	if e := ctx.Err(); e != nil {
		return e
	}
	now, e := os.Lstat(p.parent)
	if e != nil || !os.SameFile(now, p.dir) {
		return errIntegrity
	}
	st, e := p.file.Stat()
	if e != nil {
		return e
	}
	q, e := p.root.Lstat(p.tmp)
	if e != nil || !os.SameFile(st, q) {
		return errIntegrity
	}
	return nil
}
func (p *pendingFile) seal() error {
	if p.used != len(p.prefix) {
		return errIntegrity
	}
	if _, err := p.file.WriteAt(p.prefix[:], 0); err != nil {
		return err
	}
	return p.file.Sync()
}
func (p *pendingFile) publish(ctx context.Context, replace bool) error {
	if e := p.validate(ctx); e != nil {
		return e
	}
	if replace {
		return p.root.Rename(p.tmp, p.final)
	}
	if e := p.seal(); e != nil {
		return e
	}
	if e := p.root.Link(p.tmp, p.final); e != nil {
		return errDestination
	}
	return nil
}

var errDestination = errors.New("unsafe or existing destination")

func (l *library) build(ctx context.Context, s access.Session, m *stored) (*replaypack.Manifest, error) {
	g := m.grant
	dir, sum, e := l.slot(ctx, g.ID(), g.Key())
	if e != nil {
		return nil, e
	}
	p, e := stageFile(filepath.Join(dir, "archive.pack"))
	if e != nil {
		return nil, e
	}
	defer p.close()
	if _, e = p.file.WriteString(privateMagic); e != nil {
		return nil, e
	}
	manifest, e := replaypack.Build(ctx, m.source, p.file)
	if e != nil {
		return nil, e
	}
	if manifest.SourceSHA256 != sum {
		return nil, errIntegrity
	}
	if e = p.file.Chmod(0400); e != nil {
		return nil, e
	}
	if e = p.file.Sync(); e != nil {
		return nil, e
	}
	st, e := p.file.Stat()
	if e != nil {
		return nil, e
	}
	section := io.NewSectionReader(p.file, int64(len(privateMagic)), st.Size()-int64(len(privateMagic)))
	reader, e := replaypack.Open(ctx, section, section.Size())
	if e != nil {
		return nil, e
	}
	defer reader.Invalidate()
	if reader.Manifest().RootSHA256 != manifest.RootSHA256 {
		return nil, errIntegrity
	}
	if e = reader.Verify(ctx); e != nil {
		return nil, e
	}
	// Rehash the entire private source after the long build. The grant and
	// material ID are rechecked again inside the short publication transaction.
	current, e := l.read(ctx, s, g.ID())
	if e != nil {
		return nil, e
	}
	if current.grant != g {
		return nil, access.ErrDenied
	}
	e = l.update(context.WithoutCancel(ctx), func(tx *sql.Tx) error {
		if e := l.acl.ValidateTx(ctx, tx, s, g); e != nil {
			return e
		}
		_, e := tx.ExecContext(ctx, `INSERT INTO intake_archives(material,source,root)
   SELECT id,digest,? FROM intake_materials WHERE id=? AND digest=? AND parser=? AND slot=?
   ON CONFLICT(material) DO NOTHING`, manifest.RootSHA256, g.ID(), sum, revision, strings.TrimPrefix(filepath.Base(dir), "snapshot-"))
		if e != nil {
			return e
		}
		var root string
		e = tx.QueryRowContext(ctx, "SELECT root FROM intake_archives WHERE material=? AND source=?", g.ID(), sum).Scan(&root)
		if e != nil || root != manifest.RootSHA256 {
			return errIntegrity
		}
		// Deterministic refresh can repair a damaged block. A conflicting root
		// never replaces the registered archive, including during concurrent builds.
		return p.publish(ctx, true)
	})
	if e != nil {
		return nil, e
	}
	return &manifest, nil
}

// Reject a destination under the current library or any other live library.
// Resolve ancestor aliases, including the system's /tmp and /var links.
func externalPath(path, home string) (string, error) {
	if strings.HasPrefix(filepath.Base(path), stagePrefix) {
		return "", errDestination
	}
	abs, e := filepath.Abs(path)
	if e != nil {
		return "", errDestination
	}
	dir, e := filepath.EvalSymlinks(filepath.Dir(abs))
	if e != nil {
		return "", errDestination
	}
	if st, e := os.Lstat(filepath.Dir(abs)); e != nil || !st.IsDir() {
		return "", errDestination
	}
	var h os.FileInfo
	if home != "" {
		h, _ = os.Stat(home)
	}
	for d := dir; ; d = filepath.Dir(d) {
		st, e := os.Stat(d)
		if e != nil || h != nil && os.SameFile(h, st) {
			return "", errDestination
		}
		if _, e = os.Lstat(filepath.Join(d, "intake.sqlite")); !errors.Is(e, os.ErrNotExist) {
			return "", errDestination
		}
		if filepath.Dir(d) == d {
			break
		}
	}
	return filepath.Join(dir, filepath.Base(abs)), nil
}

type contextReader struct {
	ctx context.Context
	r   io.Reader
}

func (r contextReader) Read(b []byte) (int, error) {
	if e := r.ctx.Err(); e != nil {
		return 0, e
	}
	return r.r.Read(b)
}

func (c request) external(ctx context.Context, t Terminal) (response, error) {
	var out response
	a := c.args
	// Isolated readers need only the approved file itself. Controlled files
	// have a different magic and cannot pass the standalone decoder.
	path := a[0]
	if strings.HasPrefix(filepath.Base(path), stagePrefix) {
		return out, errIntegrity
	}
	if c.name == "migrate" {
		var err error
		path, err = externalPath(path, c.home)
		if err != nil {
			return out, err
		}
	}
	f, st, e := regular(path)
	if e != nil {
		return out, e
	}
	defer f.Close()
	if c.name == "migrate" {
		out.Migrate, e = c.migrate(ctx, f, path, st)
		return out, e
	}
	r, e := replaypack.Open(ctx, f, st.Size())
	if e != nil {
		return out, e
	}
	defer r.Invalidate()
	off := &offlineResult{Manifest: r.Manifest(), Protocol: "SAGEOBS2"}
	if off.Manifest.Origin == "SAGEOBS1" {
		for _, gap := range r.Header().Report.Gaps {
			out.Missing = append(out.Missing, gap.Track)
		}
	}
	switch {
	case len(a) == 1:
		e = r.Verify(ctx)
		if e == nil {
			h := r.Header()
			off.Header = &h
		}
	case len(a) == 2:
		ms, err := millis(a[1])
		if err != nil {
			return out, err
		}
		frame, err := r.Seek(ctx, ms)
		if err != nil {
			return out, err
		}
		out.Requested = &ms
		off.Frame = &frame
	case len(a) == 4 && a[1] == "events":
		if off.Manifest.Origin == "SAGEOBS1" {
			return out, errMissingTrack
		}
		off.Events, e = readEvents(ctx, r, a[2:])
	case len(a) == 3 && a[1] == "play":
		return (*library)(nil).play(ctx, c, t, out, r, a[2], func() bool { return unchanged(path, st) })
	default:
		return out, errUsage
	}
	if e != nil {
		return out, e
	}
	if !unchanged(path, st) {
		return out, errIntegrity
	}
	out.Offline = off
	return out, nil
}

func (c request) migrate(ctx context.Context, old *os.File, path string, st os.FileInfo) (*replaypack.Manifest, error) {
	if len(c.sha) != 64 {
		return nil, errUsage
	}
	check := func() error {
		h := sha256.New()
		n, e := io.Copy(h, contextReader{ctx, io.NewSectionReader(old, 0, st.Size())})
		if e != nil {
			return e
		}
		if n != st.Size() || hex.EncodeToString(h.Sum(nil)) != c.sha || !unchanged(path, st) {
			return errIntegrity
		}
		return nil
	}
	if e := check(); e != nil {
		return nil, e
	}
	dest, e := externalPath(c.args[1], c.home)
	if e != nil {
		return nil, e
	}
	p, e := stageFile(dest)
	if e != nil {
		return nil, e
	}
	defer p.close()
	m, e := replaypack.Migrate(ctx, old, st.Size(), p)
	if e != nil {
		return nil, e
	}
	if e = p.file.Sync(); e != nil {
		return nil, e
	}
	info, e := p.file.Stat()
	if e != nil {
		return nil, e
	}
	r, e := replaypack.Open(ctx, p, info.Size())
	if e != nil {
		return nil, e
	}
	defer r.Invalidate()
	if e = replaypack.CompareLegacy(ctx, old, st.Size(), r); e != nil {
		return nil, e
	}
	if e = check(); e != nil {
		return nil, e
	}
	if again, e := externalPath(c.args[1], c.home); e != nil || again != dest {
		return nil, errDestination
	}
	if e = p.publish(ctx, false); e != nil {
		return nil, e
	}
	return &m, nil
}
