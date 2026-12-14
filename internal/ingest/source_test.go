package ingest

import (
	"archive/zip"
	"os"
	"path/filepath"
	"testing"

	"github.com/parquet-go/parquet-go"
)

func TestInvalidArchives(t *testing.T) {
	for _, names := range [][]string{{"../world.parquet"}, {"folder/world.parquet"}, {"world.parquet", "world.parquet"}, {"commands.parquet"},
		{"a.aoe2record", "b.AOE2RECORD"}, {"world.parquet", "a.aoe2record"},
		{"a.aoe2record", "other.txt"}, {"sub/a.aoe2record"}, {"../a.aoe2record"}, {`sub\a.aoe2record`},
	} {
		path := filepath.Join(t.TempDir(), "bad.zip")
		f, e := os.Create(path)
		if e != nil {
			t.Fatal(e)
		}
		z := zip.NewWriter(f)
		for _, n := range names {
			if _, e = z.Create(n); e != nil {
				t.Fatal(e)
			}
		}
		if e = z.Close(); e != nil {
			t.Fatal(e)
		}
		f.Close()
		if s, e := Open(path); e == nil {
			s.Close()
			t.Fatal("accepted invalid archive", names)
		}
	}
}
func TestBadWorld(t *testing.T) {
	d := t.TempDir()
	file := filepath.Join(d, "world.parquet")
	type w struct {
		Window uint32 `parquet:"sage:windowId"`
		At     uint32 `parquet:"time"`
	}
	for _, data := range [][]w{nil, {{0, 3}, {1, 2}}, {{1, 0}}, {{0, 1}, {0, 2}}} {
		if e := parquet.WriteFile(file, data); e != nil {
			t.Fatal(e)
		}
		s, e := Open(d)
		if e != nil {
			t.Fatal(e)
		}
		_, e = s.Load()
		s.Close()
		if e == nil {
			t.Error("invalid clock accepted", data)
		}
	}
	if e := os.WriteFile(file, []byte("bad"), 0600); e != nil {
		t.Fatal(e)
	}
	s, e := Open(d)
	if e != nil {
		t.Fatal(e)
	}
	defer s.Close()
	if _, e = s.Load(); e == nil {
		t.Error("invalid file accepted")
	}
}
func TestDirectoryAndArchiveIdentity(t *testing.T) {
	d := t.TempDir()
	if e := os.WriteFile(filepath.Join(d, "world.parquet"), []byte("x"), 0600); e != nil {
		t.Fatal(e)
	}
	zpath := filepath.Join(d, "pack.zip")
	w, e := os.Create(zpath)
	if e != nil {
		t.Fatal(e)
	}
	z := zip.NewWriter(w)
	entry, e := z.Create("world.parquet")
	if e != nil {
		t.Fatal(e)
	}
	entry.Write([]byte("x"))
	z.Close()
	w.Close()
	a, e := Open(d)
	if e != nil {
		t.Fatal(e)
	}
	defer a.Close()
	b, e := Open(zpath)
	if e != nil {
		t.Fatal(e)
	}
	defer b.Close()
	if a.Digest != b.Digest {
		t.Fatal("transport changed identity")
	}
}

func TestRecordingZIPSize(t *testing.T) {
	path := filepath.Join(t.TempDir(), "oversize.zip")
	f, err := os.Create(path)
	if err != nil {
		t.Fatal(err)
	}
	z := zip.NewWriter(f)
	if _, err = z.CreateRaw(&zip.FileHeader{Name: "a.aoe2record", UncompressedSize64: maxRecording + 1}); err != nil {
		t.Fatal(err)
	}
	if err = z.Close(); err != nil {
		t.Fatal(err)
	}
	if err = f.Close(); err != nil {
		t.Fatal(err)
	}
	if src, err := Open(path); err == nil {
		src.Close()
		t.Fatal("oversized recording accepted")
	} else if err.Error() != "oversized ZIP entry" {
		t.Fatal(err)
	}
}
