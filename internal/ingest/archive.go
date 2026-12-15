package ingest

import (
	"context"
	"crypto/rand"
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"slices"
)

func validSum(sum string) bool {
	if len(sum) != 2*sha256.Size {
		return false
	}
	_, err := hex.DecodeString(sum)
	return err == nil
}

// Validate all externally stored fields before using one as a path component.
// The transport is no longer retained. Its receipt belongs in the authenticated
// catalog, outside this check of the original files and normalized manifest.
func (s *Source) validate() error {
	if s == nil || s.Root == "" || len(s.Files) == 0 || len(s.Files) != len(s.SHA256) ||
		(s.TransportSHA256 != "" && !validSum(s.TransportSHA256)) {
		return ErrIntegrity
	}
	switch s.Format {
	case "recording":
		if len(s.Files) != 1 || s.RecordingSHA256 == "" || s.RecordingSHA256 != s.SHA256[matchFile] {
			return ErrIntegrity
		}
	case "sage":
		if s.RecordingSHA256 != "" || s.Files["world.parquet"] == "" {
			return ErrIntegrity
		}
	default:
		return ErrIntegrity
	}
	for name, path := range s.Files {
		if (name != matchFile && !slices.Contains(tableNames, name)) ||
			(s.Format == "sage" && name == matchFile) || filepath.Join(s.Root, name) != path || !validSum(s.SHA256[name]) {
			return ErrIntegrity
		}
	}
	if s.Digest != manifest(s.SHA256) {
		return ErrIntegrity
	}
	return nil
}

// VerifyContext also works on catalog snapshots reopened after a restart.
func (s *Source) VerifyContext(ctx context.Context) error {
	if err := ctx.Err(); err != nil {
		return err
	}
	if err := s.validate(); err != nil {
		return err
	}
	root, err := openDirectory(s.Root)
	if err != nil {
		return fmt.Errorf("%w: %w", ErrIntegrity, err)
	}
	defer root.Close()
	return s.checkFiles(ctx, root, nil, nil)
}

// checkFiles streams every regular, read-only file through SHA-256. When dst
// is set, the verified bytes are also written to a private staging directory.
func (s *Source) checkFiles(ctx context.Context, src, dst *os.Root, progress func(int64, int64)) error {
	dir, err := src.Open(".")
	if err != nil {
		return err
	}
	names, err := dir.Readdirnames(len(s.Files) + 1)
	dir.Close()
	if err != nil && !errors.Is(err, io.EOF) || len(names) != len(s.Files) {
		return ErrIntegrity
	}
	var done, total int64
	limit := maxBytes
	if s.Format == "recording" {
		limit = maxRecording
	}
	files := make(map[string]os.FileInfo)
	for _, name := range names {
		if _, ok := s.SHA256[name]; !ok {
			return ErrIntegrity
		}
		info, err := src.Lstat(name)
		if err != nil || !isRegular(info) || info.Mode().Perm() != 0400 || info.Size() > limit-total {
			return ErrIntegrity
		}
		files[name] = info
		total += info.Size()
	}
	for _, name := range names {
		info := files[name]
		r, err := openRegular(src.OpenFile, name, info)
		if err != nil {
			return fmt.Errorf("%w: %w", ErrIntegrity, err)
		}
		var digest string
		report := func(n, _ int64) {
			if progress != nil {
				progress(done+n, total)
			}
		}
		if dst != nil {
			digest, err = writeSnapshot(ctx, dst, name, r, info.Size(), report)
		} else {
			digest, err = transfer(ctx, io.Discard, r, info.Size(), report)
		}
		r.Close()
		if err != nil {
			return err
		}
		if digest != s.SHA256[name] {
			return ErrIntegrity
		}
		done += info.Size()
	}
	return ctx.Err()
}

func (s *Source) Archive(root string) error {
	return s.ArchiveContext(context.Background(), root, nil)
}

// ArchiveContext publishes only a complete directory of checked originals.
// A concurrent winner is accepted only after independently verifying it.
func (s *Source) ArchiveContext(ctx context.Context, root string, progress func(int64, int64)) error {
	if err := ctx.Err(); err != nil {
		return err
	}
	if err := s.validate(); err != nil {
		return err
	}
	if err := os.MkdirAll(root, 0700); err != nil {
		return err
	}
	base, err := openDirectory(filepath.Clean(root))
	if err != nil {
		return err
	}
	defer base.Close()
	if err := base.Mkdir("sources", 0700); err != nil && !errors.Is(err, os.ErrExist) {
		return err
	}
	if fi, err := base.Lstat("sources"); err != nil || !fi.IsDir() {
		return ErrIntegrity
	}
	parent, err := base.OpenRoot("sources")
	if err != nil {
		return err
	}
	defer parent.Close()
	verify := func() error {
		fi, err := parent.Lstat(s.Digest)
		if err != nil || !fi.IsDir() {
			return ErrIntegrity
		}
		existing, err := parent.OpenRoot(s.Digest)
		if err != nil {
			return err
		}
		defer existing.Close()
		return s.checkFiles(ctx, existing, nil, nil)
	}
	if _, err := parent.Lstat(s.Digest); err == nil {
		if err := s.VerifyContext(ctx); err != nil {
			return err
		}
		return verify()
	} else if !errors.Is(err, os.ErrNotExist) {
		return err
	}

	src, err := openDirectory(s.Root)
	if err != nil {
		return err
	}
	defer src.Close()
	tmp := ".import-" + rand.Text()
	if err := parent.Mkdir(tmp, 0700); err != nil {
		return err
	}
	defer parent.RemoveAll(tmp)
	dst, err := parent.OpenRoot(tmp)
	if err != nil {
		return err
	}
	err = s.checkFiles(ctx, src, dst, progress)
	dst.Close()
	if err != nil {
		return err
	}
	if err := ctx.Err(); err != nil {
		return err
	}
	if err := parent.Rename(tmp, s.Digest); err != nil {
		if _, e := parent.Lstat(s.Digest); e != nil {
			return err
		}
		return verify()
	}
	return nil
}
