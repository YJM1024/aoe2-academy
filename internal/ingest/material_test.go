package ingest

import (
	"archive/zip"
	"bytes"
	"context"
	"crypto/sha256"
	"encoding/binary"
	"errors"
	"fmt"
	"maps"
	"os"
	"path/filepath"
	"sync"
	"testing"
)

func writeInput(t *testing.T, path string, data []byte) string {
	t.Helper()
	if err := os.WriteFile(path, data, 0600); err != nil {
		t.Fatal(err)
	}
	return path
}

func pack(t *testing.T, names []string, data []byte) []byte {
	t.Helper()
	var b bytes.Buffer
	z := zip.NewWriter(&b)
	for _, name := range names {
		w, err := z.Create(name)
		if err != nil {
			t.Fatal(err)
		}
		if _, err := w.Write(data); err != nil {
			t.Fatal(err)
		}
	}
	if err := z.Close(); err != nil {
		t.Fatal(err)
	}
	return b.Bytes()
}

func openInput(t *testing.T, path string) *Source {
	t.Helper()
	s, err := Open(path)
	if err != nil {
		t.Fatal("failed to snapshot input")
	}
	t.Cleanup(s.Close)
	if err := s.VerifyContext(t.Context()); err != nil {
		t.Fatal("snapshot checksum mismatch")
	}
	return s
}

func digest(data []byte) string { return fmt.Sprintf("%x", sha256.Sum256(data)) }

func TestMaterialIdentity(t *testing.T) {
	dir := t.TempDir()
	a := []byte("first input")
	path := writeInput(t, filepath.Join(dir, "one.aoe2record"), a)
	first := openInput(t, path)
	renamed := openInput(t, writeInput(t, filepath.Join(dir, "two.AOE2RECORD"), a))
	z := pack(t, []string{"renamed.aoe2record"}, a)
	other := openInput(t, writeInput(t, filepath.Join(dir, "transport.zip"), z))
	changed := openInput(t, writeInput(t, path, []byte("other input")))
	want := digest([]byte("match.aoe2record:" + digest(a) + "\n"))
	for _, s := range []*Source{first, renamed, other} {
		if s.Format != "recording" || s.Digest != want || s.RecordingSHA256 != digest(a) || s.SHA256[matchFile] != digest(a) {
			t.Fatal("manifest, recording or member digest mismatch")
		}
	}
	if first.TransportSHA256 != digest(a) || other.TransportSHA256 != digest(z) || first.Digest == changed.Digest {
		t.Fatal("transport confused with original or same name reused")
	}
	if err := first.VerifyContext(t.Context()); err != nil {
		t.Fatal("snapshot changed with original")
	}

	state := t.TempDir()
	writeInput(t, filepath.Join(state, "world.parquet"), a)
	writeInput(t, filepath.Join(state, "events.parquet"), a)
	tables := openInput(t, state)
	archive := pack(t, []string{"events.parquet", "world.parquet"}, a)
	zipped := openInput(t, writeInput(t, filepath.Join(dir, "states.zip"), archive))
	if tables.TransportSHA256 != "" || tables.RecordingSHA256 != "" ||
		tables.Digest != digest([]byte("world.parquet:"+digest(a)+"\nevents.parquet:"+digest(a)+"\n")) ||
		zipped.TransportSHA256 != digest(archive) || zipped.Digest != tables.Digest || !maps.Equal(tables.SHA256, zipped.SHA256) {
		t.Fatal("table manifest is not transport independent")
	}
	writeInput(t, filepath.Join(state, "events.parquet"), []byte("changed"))
	if tables.Digest == openInput(t, state).Digest {
		t.Fatal("changed table ignored")
	}
}

func TestSnapshotIntegrity(t *testing.T) {
	ctx := t.Context()
	// Swap each path after the descriptor has already been opened. The
	// original can still be read through it, but the path no longer agrees.
	for _, kind := range []string{"recording", "zip", "table", "directory"} {
		dir, staging := t.TempDir(), t.TempDir()
		name, data := "world.parquet", []byte("original")
		switch kind {
		case "recording":
			name = "one.aoe2record"
		case "zip":
			name, data = "one.zip", pack(t, []string{"one.aoe2record"}, data)
		}
		file := writeInput(t, filepath.Join(dir, name), data)
		path, target := file, file
		if kind == "directory" || kind == "table" {
			path = dir
		}
		if kind == "directory" {
			target = dir
		}
		swapped := false
		got, err := OpenIn(ctx, path, staging, func(_, _ int64) {
			if swapped {
				return
			}
			swapped = true
			if err := os.Rename(target, target+".old"); err != nil {
				t.Fatal(err)
			}
			if kind == "directory" {
				if err := os.Mkdir(dir, 0700); err != nil {
					t.Fatal(err)
				}
			}
			writeInput(t, file, []byte("replaced"))
		})
		if got != nil {
			got.Close()
		}
		if !swapped || got != nil || !errors.Is(err, ErrIntegrity) {
			t.Fatalf("%s replacement escaped verification: %v", kind, err)
		}
		if rest, err := os.ReadDir(staging); err != nil || len(rest) != 0 {
			t.Fatal("rejected import left staging files")
		}
	}
	path := writeInput(t, filepath.Join(t.TempDir(), "one.aoe2record"), []byte("first"))
	src := openInput(t, path)
	dest := t.TempDir()
	var g sync.WaitGroup
	for range 8 {
		g.Go(func() {
			if err := src.Archive(dest); err != nil {
				t.Error(err)
			}
		})
	}
	g.Wait()
	children, err := os.ReadDir(filepath.Join(dest, "sources"))
	if err != nil || len(children) != 1 || children[0].Name() != src.Digest {
		t.Fatal("duplicate or uncommitted archives")
	}
	published := filepath.Join(dest, "sources", src.Digest, matchFile)
	for _, name := range []string{src.Files[matchFile], published} {
		if fi, err := os.Lstat(name); err != nil || fi.Mode().Perm() != 0400 {
			t.Fatal("original is writable")
		}
	}
	if err := os.Chmod(published, 0600); err != nil {
		t.Fatal(err)
	}
	writeInput(t, published, []byte("other"))
	if err := os.Chmod(published, 0400); err != nil {
		t.Fatal(err)
	}
	if !errors.Is(src.Archive(dest), ErrIntegrity) {
		t.Fatal("trusted an existing damaged archive")
	}
	bad := *src
	bad.Files = maps.Clone(src.Files)
	bad.Files[matchFile] = path
	if !errors.Is(bad.VerifyContext(ctx), ErrIntegrity) {
		t.Fatal("trusted a substituted path")
	}
	bad = *src
	bad.Digest = "../escape"
	if !errors.Is(bad.Archive(dest), ErrIntegrity) {
		t.Fatal("trusted a substituted digest")
	}
	if err := os.Chmod(src.Files[matchFile], 0600); err != nil {
		t.Fatal(err)
	}
	writeInput(t, src.Files[matchFile], []byte("other"))
	if err := os.Chmod(src.Files[matchFile], 0400); err != nil {
		t.Fatal(err)
	}
	if !errors.Is(src.VerifyContext(ctx), ErrIntegrity) || !errors.Is(src.Archive(t.TempDir()), ErrIntegrity) {
		t.Fatal("published modified snapshot")
	}
}

func TestImportCancellation(t *testing.T) {
	root := t.TempDir()
	data := bytes.Repeat([]byte{9}, 2<<20)
	dir := t.TempDir()
	raw := writeInput(t, filepath.Join(dir, "input.aoe2record"), data)
	zipped := writeInput(t, filepath.Join(dir, "input.zip"), pack(t, []string{"input.aoe2record"}, data))
	state := t.TempDir()
	writeInput(t, filepath.Join(state, "world.parquet"), data)
	for _, path := range []string{raw, zipped, state} {
		ctx, cancel := context.WithCancel(t.Context())
		src, err := OpenIn(ctx, path, root, func(done, total int64) {
			if done > total/2 && done < total {
				cancel()
			}
		})
		cancel()
		if !errors.Is(err, context.Canceled) || src != nil {
			t.Fatal("canceled import returned data", err)
		}
		if dirs, err := os.ReadDir(root); err != nil || len(dirs) > 0 {
			t.Fatal("canceled import left staging files")
		}
	}
	var last, limit int64
	retry, err := OpenIn(t.Context(), zipped, root, func(n, total int64) {
		if n < last || n > total || limit > 0 && limit != total {
			t.Fatal("invalid progress")
		}
		last, limit = n, total
	})
	if err != nil {
		t.Fatal(err)
	}
	defer retry.Close()
	if limit <= 0 || last != limit {
		t.Fatal("no completion progress")
	}
	ctx, cancel := context.WithCancel(t.Context())
	defer cancel()
	archive := t.TempDir()
	err = retry.ArchiveContext(ctx, archive, func(_, _ int64) { cancel() })
	if !errors.Is(err, context.Canceled) {
		t.Fatal(err)
	}
	if files, err := os.ReadDir(filepath.Join(archive, "sources")); err != nil || len(files) != 0 {
		t.Fatal("canceled archive was published")
	}
	if err := retry.Archive(archive); err != nil {
		t.Fatal(err)
	}
}

func TestUnsafeSources(t *testing.T) {
	dir := t.TempDir()
	input := writeInput(t, filepath.Join(dir, "real.aoe2record"), []byte("x"))
	state := t.TempDir()
	link := filepath.Join(dir, "link.aoe2record")
	for _, entry := range []string{link, filepath.Join(state, "world.parquet")} {
		if err := os.Symlink(input, entry); err != nil {
			t.Fatal(err)
		}
	}
	stateLink := filepath.Join(dir, "state")
	if err := os.Symlink(state, stateLink); err != nil {
		t.Fatal(err)
	}
	reject := func(path string) {
		t.Helper()
		if s, err := Open(path); err == nil {
			s.Close()
			t.Fatal("unsafe source accepted")
		}
	}
	for _, path := range []string{link, state, stateLink} {
		reject(path)
	}
	s := openInput(t, input)
	library := t.TempDir()
	if err := os.Symlink(dir, filepath.Join(library, "sources")); err != nil {
		t.Fatal(err)
	}
	if err := s.Archive(library); err == nil {
		t.Fatal("followed archive symlink")
	}
	for _, names := range [][]string{{"C:game.aoe2record"}, {"a\x00.aoe2record"}, {"world.parquet", "WORLD.parquet"}} {
		reject(writeInput(t, filepath.Join(dir, "unsafe.zip"), pack(t, names, nil)))
	}
	z := pack(t, []string{"one.aoe2record"}, []byte("x"))
	// Keep a valid one-member central directory and insert a second
	// complete local record just before it, invisible to archive/zip.
	index := bytes.Index(z, []byte("PK\x01\x02"))
	hidden := append(bytes.Clone(z[:index]), z...)
	binary.LittleEndian.PutUint32(hidden[len(hidden)-6:], uint32(index*2))
	if r, err := zip.NewReader(bytes.NewReader(hidden), int64(len(hidden))); err != nil || len(r.File) != 1 {
		t.Fatal("invalid hidden-entry fixture")
	}
	reject(writeInput(t, filepath.Join(dir, "hidden.zip"), hidden))
	for _, pos := range []int{30, bytes.Index(z, []byte("PK\x01\x02")) + 16} {
		changed := bytes.Clone(z)
		changed[pos] ^= 1
		reject(writeInput(t, filepath.Join(dir, "bad.zip"), changed))
	}
}

func TestMaterialLimits(t *testing.T) {
	dir := t.TempDir()
	names := []string{"world.parquet"}
	for i := 1; i <= 128; i++ {
		names = append(names, fmt.Sprintf("extra-%d", i))
	}
	archive := filepath.Join(dir, "tables.zip")
	openInput(t, writeInput(t, archive, pack(t, names[:128], []byte("x"))))
	if _, err := Open(writeInput(t, archive, pack(t, names, []byte("x")))); !errors.Is(err, ErrLimit) {
		t.Fatal("ZIP entry limit")
	}
	for name, size := range map[string]int64{"world.parquet": maxBytes + 1, "file.aoe2record": maxRecording + 1} {
		path := writeInput(t, filepath.Join(dir, name), nil)
		if err := os.Truncate(path, size); err != nil {
			t.Fatal(err)
		}
		if name == "world.parquet" {
			path = dir
		}
		if _, err := Open(path); !errors.Is(err, ErrLimit) {
			t.Fatal("oversized file accepted", err)
		}
	}
}
