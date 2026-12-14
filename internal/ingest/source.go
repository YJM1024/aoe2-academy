// Package ingest owns input snapshots, their identity, and source selection.
package ingest

import (
	"archive/zip"
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"slices"
	"strings"

	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/sage"
)

const maxBytes int64 = 2 << 30
const maxRecording = 64 << 20

var tables = []string{"world", "players", "events", "commands", "entities"}

// Source is a stable private snapshot of the recognized input files.
type Source struct {
	Root, Digest, Format string
	Files                map[string]string
}

func Open(path string) (*Source, error) {
	stat, err := os.Stat(path)
	if err != nil {
		return nil, err
	}
	dir, err := os.MkdirTemp("", "academy-")
	if err != nil {
		return nil, err
	}
	s := &Source{Root: dir, Files: map[string]string{}, Format: "sage"}
	ok := false
	defer func() {
		if !ok {
			s.Close()
		}
	}()
	h := sha256.New()
	left := maxBytes
	save := func(name string, r io.ReadCloser) error {
		defer r.Close()
		if _, dup := s.Files[name]; dup {
			return fmt.Errorf("duplicate source table %q", name)
		}
		dest := filepath.Join(dir, name)
		w, err := os.OpenFile(dest, os.O_WRONLY|os.O_EXCL|os.O_CREATE, 0600)
		if err != nil {
			return err
		}
		n, err := io.Copy(w, io.LimitReader(r, left+1))
		closeErr := w.Close()
		if err != nil {
			return err
		}
		if closeErr != nil {
			return closeErr
		}
		if n > left {
			return errors.New("input exceeds size limit")
		}
		left -= n
		s.Files[name] = dest
		return nil
	}
	if stat.IsDir() {
		for _, name := range tableFiles() {
			file := filepath.Join(path, name)
			fi, e := os.Lstat(file)
			if errors.Is(e, os.ErrNotExist) {
				continue
			}
			if e != nil {
				return nil, e
			}
			if !fi.Mode().IsRegular() || fi.Size() > left {
				return nil, fmt.Errorf("invalid source file %s", name)
			}
			f, e := os.Open(file)
			if e != nil {
				return nil, e
			}
			if e = save(name, f); e != nil {
				return nil, e
			}
		}
	} else if stat.Mode().IsRegular() && strings.EqualFold(filepath.Ext(path), ".aoe2record") {
		left = maxRecording
		if stat.Size() > left {
			return nil, errors.New("recording larger than 64 MiB")
		}
		s.Format = "recording"
		f, e := os.Open(path)
		if e != nil {
			return nil, e
		}
		if e = save("match.aoe2record", f); e != nil {
			return nil, e
		}
	} else if stat.Mode().IsRegular() && stat.Size() <= maxBytes {
		archive, e := zip.OpenReader(path)
		if e != nil {
			return nil, e
		}
		defer archive.Close()
		if len(archive.File) > 128 {
			return nil, errors.New("too many ZIP entries")
		}
		for _, entry := range archive.File {
			if !filepath.IsLocal(entry.Name) || strings.ContainsAny(entry.Name, "\\/") || !entry.Mode().IsRegular() {
				return nil, fmt.Errorf("expected flat archive: %q", entry.Name)
			}
			if strings.EqualFold(filepath.Ext(entry.Name), ".aoe2record") {
				if len(archive.File) != 1 {
					return nil, errors.New("recording ZIP must contain exactly one file")
				}
				s.Format = "recording"
				left = maxRecording
			}
		}
		for _, entry := range archive.File {
			name := entry.Name
			if s.Format == "recording" {
				name = "match.aoe2record"
			} else if !slices.Contains(tableFiles(), name) {
				continue
			}
			if entry.UncompressedSize64 > uint64(left) {
				return nil, errors.New("oversized ZIP entry")
			}
			r, e := entry.Open()
			if e != nil {
				return nil, e
			}
			if e = save(name, r); e != nil {
				return nil, e
			}
		}
	} else {
		return nil, errors.New("unsupported input or size")
	}
	if s.Format == "sage" && s.Files["world.parquet"] == "" {
		return nil, errors.New("missing world.parquet")
	}
	for _, name := range append([]string{"match.aoe2record"}, tableFiles()...) {
		if file := s.Files[name]; file != "" {
			f, e := os.Open(file)
			if e != nil {
				return nil, e
			}
			sum := sha256.New()
			_, e = io.Copy(sum, f)
			f.Close()
			if e != nil {
				return nil, e
			}
			fmt.Fprintf(h, "%s:%x\n", name, sum.Sum(nil))
		}
	}
	s.Digest = hex.EncodeToString(h.Sum(nil))
	ok = true
	return s, nil
}
func tableFiles() []string {
	names := make([]string, len(tables))
	for i, t := range tables {
		names[i] = t + ".parquet"
	}
	return append(names, "map.parquet", "fow.parquet", "research-states.parquet", "masters.parquet", "settings.parquet", "strings.parquet", "descriptor.json")
}
func (s *Source) Close() { os.RemoveAll(s.Root) }

func (s *Source) Load() (*engine.Facts, error) {
	if s.Format != "sage" {
		return nil, errors.New("expected state export")
	}
	return (&sage.Source{Digest: s.Digest, Files: s.Files}).Load()
}

// Archive the exact input tracks used for this projection, separately from derived data.
func (s *Source) Archive(root string) error {
	parent := filepath.Join(root, "sources")
	dest := filepath.Join(parent, s.Digest)
	if err := os.MkdirAll(parent, 0700); err != nil {
		return err
	}
	if fi, e := os.Stat(dest); e == nil && fi.IsDir() {
		return nil
	}
	tmp, e := os.MkdirTemp(parent, ".import-")
	if e != nil {
		return e
	}
	defer os.RemoveAll(tmp)
	for name, path := range s.Files {
		r, e := os.Open(path)
		if e != nil {
			return e
		}
		w, e := os.OpenFile(filepath.Join(tmp, name), os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0600)
		if e != nil {
			r.Close()
			return e
		}
		_, e = io.Copy(w, r)
		r.Close()
		closeErr := w.Close()
		if e != nil {
			return e
		}
		if closeErr != nil {
			return closeErr
		}
	}
	return os.Rename(tmp, dest)
}
