package intake

import (
	"context"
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

// Staging names live in the private library, never in a shared destination.
// Reopen garbage collection and creation serialize under the same database
// writer lock. The file lock then spans the long copy without blocking logout.
func (l *library) stageExport(ctx context.Context) (*pendingFile, error) {
	var p *pendingFile
	e := l.update(ctx, func(tx *sql.Tx) error {
		var e error
		p, e = stageFile(filepath.Join(l.home, "export"))
		if e != nil {
			return e
		}
		held, e := lockExport(p.file)
		if e != nil {
			return e
		}
		if !held {
			return errDestination
		}
		_, e = tx.ExecContext(ctx, "INSERT INTO intake_exports(name) VALUES(?)", p.tmp)
		return e
	})
	if e != nil && p != nil {
		p.close()
		p = nil
	}
	return p, e
}

func (l *library) sweepExports(ctx context.Context) error {
	return l.update(ctx, func(tx *sql.Tx) error {
		rows, e := tx.QueryContext(ctx, "SELECT name FROM intake_exports")
		if e != nil {
			return e
		}
		var pending []string
		for rows.Next() {
			var name string
			if e = rows.Scan(&name); e != nil {
				rows.Close()
				return e
			}
			pending = append(pending, name)
		}
		if e = rows.Err(); e != nil {
			return e
		}
		if e = rows.Close(); e != nil {
			return e
		}
		for _, name := range pending {
			suffix, ok := strings.CutPrefix(name, stagePrefix)
			if !ok || len(suffix) != 32 {
				return errIntegrity
			}
			if _, e := hex.DecodeString(suffix); e != nil {
				return errIntegrity
			}
			done, e := sweepOne(filepath.Join(l.home, name))
			if e != nil && !errors.Is(e, os.ErrNotExist) {
				return errCleanup
			}
			if done || errors.Is(e, os.ErrNotExist) {
				if _, e = tx.ExecContext(ctx, "DELETE FROM intake_exports WHERE name=?", name); e != nil {
					return e
				}
			}
		}
		return nil
	})
}
func sweepOne(path string) (bool, error) {
	st, e := os.Lstat(path)
	if e != nil {
		return false, e
	}
	if !st.Mode().IsRegular() {
		return false, errIntegrity
	}
	f, e := os.Open(path)
	if e != nil {
		return false, e
	}
	defer f.Close()
	held, e := lockExport(f)
	if e != nil || !held {
		return false, e
	}
	current, e := f.Stat()
	if e != nil || !os.SameFile(st, current) {
		return false, errIntegrity
	}
	// If a crash followed Linkat, this unlinks only our staging name.
	return true, os.Remove(path)
}

func pinDirectory(path string) (*os.File, error) {
	f, e := os.Open(path)
	if e != nil {
		return nil, errDestination
	}
	if !sameDirectory(f, path) {
		f.Close()
		return nil, errDestination
	}
	return f, nil
}

func sameDirectory(f *os.File, path string) bool {
	before, e := f.Stat()
	if e != nil || !before.IsDir() {
		return false
	}
	now, e := os.Lstat(path)
	return e == nil && os.SameFile(now, before)
}

func (l *library) export(ctx context.Context, s access.Session, g access.Grant, a *archive, path string) error {
	dest, e := externalPath(path, l.home)
	if e != nil {
		return e
	}
	if _, e = os.Lstat(dest); !errors.Is(e, os.ErrNotExist) {
		return errDestination
	}
	dir := filepath.Dir(dest)
	target, e := pinDirectory(dir)
	if e != nil {
		return e
	}
	defer target.Close()
	src, e := pinDirectory(l.home)
	if e != nil {
		return e
	}
	defer src.Close()
	p, e := l.stageExport(ctx)
	if e != nil {
		return e
	}
	defer p.close()
	n, e := io.Copy(p, contextReader{ctx, a.bytes})
	if e != nil {
		return e
	}
	if n != a.bytes.Size() {
		return errIntegrity
	}
	if e = p.file.Sync(); e != nil {
		return e
	}
	r, e := replaypack.Open(ctx, p, n)
	if e != nil {
		return e
	}
	defer r.Invalidate()
	if r.Manifest().RootSHA256 != a.reader.Manifest().RootSHA256 {
		return errIntegrity
	}
	if e = r.Verify(ctx); e != nil {
		return e
	}
	return l.acl.WithGrant(ctx, s, g, func() error {
		if again, e := externalPath(path, l.home); e != nil || again != dest {
			return errDestination
		}
		if e := p.validate(ctx); e != nil {
			return e
		}
		if e := p.seal(); e != nil {
			return e
		}
		if !sameDirectory(src, l.home) || !sameDirectory(target, dir) {
			return errDestination
		}
		if e := ctx.Err(); e != nil {
			return e
		}
		return linkExport(src, p.tmp, target, filepath.Base(dest))
	})
}
