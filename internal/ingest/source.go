// Package ingest owns input snapshots, their identity, and source selection.
package ingest

import (
	"context"
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"strings"
)

const (
	maxBytes     int64 = 2 << 30
	maxRecording       = 64 << 20
	matchFile          = "match.aoe2record"
)

var (
	ErrFormat    = errors.New("unsupported source format or path")
	ErrIntegrity = errors.New("source integrity check failed")
	ErrLimit     = errors.New("source exceeds limit")
)

// The order and spelling below are part of the existing manifest digest.
var tableNames = []string{
	"world.parquet", "players.parquet", "events.parquet", "commands.parquet", "entities.parquet",
	"map.parquet", "fow.parquet", "research-states.parquet", "masters.parquet", "settings.parquet",
	"strings.parquet", "descriptor.json",
}

// Source is a private snapshot. Digest identifies the normalized manifest,
// independent of file names outside the snapshot and ZIP packaging.
// TransportSHA256 is empty for directories. SHA256 covers each original file.
type Source struct {
	Root, Digest, Format             string
	Files                            map[string]string
	TransportSHA256, RecordingSHA256 string
	SHA256                           map[string]string
	temp                             os.FileInfo
	tempPath                         string
}

func Open(path string) (*Source, error) {
	return OpenContext(context.Background(), path, nil)
}

func OpenContext(ctx context.Context, path string, progress func(done, total int64)) (*Source, error) {
	return OpenIn(ctx, path, "", progress)
}

// OpenIn creates a new 0700 subdirectory of tempParent, or of the system's
// temporary directory when empty. Progress counts bytes within each input.
// For a ZIP, copying the container and unpacking each get half the work.
func OpenIn(ctx context.Context, path, tempParent string, progress func(done, total int64)) (*Source, error) {
	if err := ctx.Err(); err != nil {
		return nil, err
	}
	if path == "" {
		return nil, ErrFormat
	}
	path = filepath.Clean(path)
	st, err := os.Lstat(path)
	if err != nil {
		return nil, err
	}
	if !st.IsDir() && !isRegular(st) {
		return nil, ErrFormat
	}
	if tempParent != "" {
		tempParent = filepath.Clean(tempParent)
		if fi, err := os.Lstat(tempParent); err != nil || !fi.IsDir() {
			return nil, ErrFormat
		}
	}
	dir, err := os.MkdirTemp(tempParent, "academy-")
	if err != nil {
		return nil, err
	}
	ok := false
	defer func() {
		if !ok {
			os.RemoveAll(dir)
		}
	}()
	s := &Source{Root: dir, tempPath: dir, Format: "sage", Files: map[string]string{}, SHA256: map[string]string{}}
	s.temp, err = os.Lstat(dir)
	if err != nil {
		return nil, err
	}
	dst, err := openDirectory(dir)
	if err != nil {
		return nil, err
	}
	defer dst.Close()

	if st.IsDir() {
		err = s.directory(ctx, dst, path, st, progress)
	} else {
		raw := strings.EqualFold(filepath.Ext(path), ".aoe2record")
		if st.Size() > maxBytes || raw && st.Size() > maxRecording {
			return nil, ErrLimit
		}
		f, e := openRegular(os.OpenFile, path, st)
		if e != nil {
			return nil, e
		}
		defer f.Close()
		if raw {
			s.Format = "recording"
			err = s.save(ctx, dst, matchFile, f, st.Size(), progress)
			s.TransportSHA256 = s.SHA256[matchFile]
		} else {
			err = s.unpack(ctx, dst, f, st.Size(), progress)
		}
		if err == nil {
			err = unchanged(os.Lstat, path, st)
		}
	}
	if err != nil {
		return nil, err
	}
	if err = ctx.Err(); err != nil {
		return nil, err
	}
	if s.Format == "sage" && s.Files["world.parquet"] == "" {
		return nil, fmt.Errorf("%w: missing world.parquet", ErrFormat)
	}
	s.RecordingSHA256 = s.SHA256[matchFile]
	s.Digest = manifest(s.SHA256)
	ok = true
	return s, nil
}

// Close removes only the temporary directory created by OpenIn. A rehydrated
// record or a renamed snapshot is owned by the material catalog.
func (s *Source) Close() {
	if s.temp != nil {
		if fi, err := os.Lstat(s.tempPath); err == nil && os.SameFile(fi, s.temp) {
			os.RemoveAll(s.tempPath)
		}
	}
}

func manifest(sums map[string]string) string {
	h := sha256.New()
	for _, name := range append([]string{matchFile}, tableNames...) {
		if sum, ok := sums[name]; ok {
			fmt.Fprintf(h, "%s:%s\n", name, sum)
		}
	}
	return hex.EncodeToString(h.Sum(nil))
}

func (s *Source) directory(ctx context.Context, dst *os.Root, path string, original os.FileInfo, progress func(int64, int64)) error {
	src, err := openDirectory(path)
	if err != nil {
		return err
	}
	defer src.Close()
	if fi, err := src.Stat("."); err != nil || !os.SameFile(fi, original) {
		return ErrIntegrity
	}
	var total, done int64
	files := make(map[string]os.FileInfo)
	for _, name := range tableNames {
		fi, err := src.Lstat(name)
		if errors.Is(err, os.ErrNotExist) {
			continue
		}
		if err != nil {
			return err
		}
		if !isRegular(fi) {
			return ErrFormat
		}
		if fi.Size() > maxBytes-total {
			return ErrLimit
		}
		total += fi.Size()
		files[name] = fi
	}
	for _, name := range tableNames {
		fi := files[name]
		if fi == nil {
			continue
		}
		r, err := openRegular(src.OpenFile, name, fi)
		if err != nil {
			return err
		}
		err = s.save(ctx, dst, name, r, fi.Size(), func(n, _ int64) {
			if progress != nil {
				progress(done+n, total)
			}
		})
		r.Close()
		if err != nil {
			return err
		}
		done += fi.Size()
	}
	// Refuse a mixed generation if a producer replaces an earlier table
	// while later tables are being copied, including newly added tracks.
	for _, name := range tableNames {
		if err := unchanged(src.Lstat, name, files[name]); err != nil {
			return err
		}
	}
	// The pinned root still sees the old files after a directory rename.
	if fi, err := os.Lstat(path); err != nil || !os.SameFile(fi, original) {
		return ErrIntegrity
	}
	return nil
}

func (s *Source) save(ctx context.Context, dst *os.Root, name string, r io.Reader, size int64, progress func(int64, int64)) error {
	if _, dup := s.Files[name]; dup {
		return ErrFormat
	}
	sum, err := writeSnapshot(ctx, dst, name, r, size, progress)
	if err != nil {
		return err
	}
	s.Files[name], s.SHA256[name] = filepath.Join(s.Root, name), sum
	return nil
}

func openDirectory(path string) (*os.Root, error) {
	st, err := os.Lstat(path)
	if err != nil {
		return nil, err
	}
	if !st.IsDir() {
		return nil, ErrFormat
	}
	root, err := os.OpenRoot(path)
	if err != nil {
		return nil, err
	}
	if fi, err := root.Stat("."); err != nil || !os.SameFile(fi, st) {
		root.Close()
		return nil, ErrIntegrity
	}
	return root, nil
}

func openRegular(open func(string, int, os.FileMode) (*os.File, error), name string, st os.FileInfo) (*os.File, error) {
	if !isRegular(st) {
		return nil, ErrFormat
	}
	f, err := open(name, readFlags, 0)
	if err != nil {
		return nil, err
	}
	fi, err := f.Stat()
	if err != nil || !sameVersion(st, fi) {
		f.Close()
		return nil, ErrIntegrity
	}
	return f, nil
}

func unchanged(stat func(string) (os.FileInfo, error), name string, old os.FileInfo) error {
	fi, err := stat(name)
	if old == nil && errors.Is(err, os.ErrNotExist) {
		return nil
	}
	if err != nil || old == nil || !sameVersion(old, fi) {
		return ErrIntegrity
	}
	return nil
}

func sameVersion(a, b os.FileInfo) bool {
	return isRegular(b) && os.SameFile(a, b) && a.Size() == b.Size() && a.ModTime().Equal(b.ModTime())
}

func writeSnapshot(ctx context.Context, dst *os.Root, name string, r io.Reader, size int64, progress func(int64, int64)) (string, error) {
	w, err := dst.OpenFile(name, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0400)
	if err != nil {
		return "", err
	}
	sum, err := transfer(ctx, w, r, size, progress)
	if closeErr := w.Close(); err == nil {
		err = closeErr
	}
	return sum, err
}

// The extra byte forces a final EOF/CRC check, even for empty ZIP members.
func transfer(ctx context.Context, w io.Writer, r io.Reader, size int64, progress func(int64, int64)) (string, error) {
	h := sha256.New()
	count := countedReader{ctx: ctx, r: io.LimitReader(r, size+1), total: size, progress: progress}
	n, err := io.Copy(io.MultiWriter(w, h), &count)
	if err != nil {
		return "", err
	}
	if err := ctx.Err(); err != nil {
		return "", err
	}
	if n != size {
		return "", ErrIntegrity
	}
	return hex.EncodeToString(h.Sum(nil)), nil
}

type countedReader struct {
	ctx         context.Context
	r           io.Reader
	done, total int64
	progress    func(int64, int64)
}

func (c *countedReader) Read(p []byte) (int, error) {
	if err := c.ctx.Err(); err != nil {
		return 0, err
	}
	n, err := c.r.Read(p)
	c.done += int64(n)
	if n > 0 && c.progress != nil {
		c.progress(min(c.done, c.total), c.total)
	}
	if c.ctx.Err() != nil {
		return 0, c.ctx.Err()
	}
	return n, err
}
