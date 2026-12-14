package academy

import (
	"archive/zip"
	"bytes"
	"compress/flate"
	"encoding/binary"
	"os"
	"path/filepath"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/ingest"
	"github.com/YJM1024/aoe2-academy/internal/recording"
)

// Synthetic DE envelope containing a single sync and one action packet.
func syntheticRecording(t *testing.T, build, save uint32) []byte {
	t.Helper()
	h := make([]byte, 118)
	copy(h, "VER 9.4")
	for pos, v := range map[int]uint32{8: 0xbf800000, 12: save, 16: build, 80: 0x25fa3, 84: 0x25fa3, 100: 2, 113: 0x25fa3} {
		binary.LittleEndian.PutUint32(h[pos:], v)
	}
	var buf bytes.Buffer
	z, err := flate.NewWriter(&buf, flate.BestSpeed)
	if err != nil {
		t.Fatal(err)
	}
	if _, err = z.Write(h); err != nil {
		t.Fatal(err)
	}
	if err = z.Close(); err != nil {
		t.Fatal(err)
	}
	b := make([]byte, 8)
	binary.LittleEndian.PutUint32(b, uint32(8+buf.Len()))
	b = append(b, buf.Bytes()...)
	for _, v := range []uint32{5, 500, 1, 1, 2, 0, 0, 0, 2, 100, 1, 4, 0x02fe, 100} {
		b = binary.LittleEndian.AppendUint32(b, v)
	}
	return b
}

func TestLegacyImport(t *testing.T) {
	for _, tc := range []struct {
		name                     string
		build, save              uint32
		supportedBefore, upgrade bool
	}{
		{"newly supported", 188329, 0x44e666, false, true},
		{"nearby save", 188329, 0x44e667, false, false},
		{"previously supported", 158041, 0x429999, true, false},
	} {
		t.Run(tc.name, func(t *testing.T) {
			d := t.TempDir()
			file := filepath.Join(d, "one.aoe2record")
			raw := syntheticRecording(t, tc.build, tc.save)
			if err := os.WriteFile(file, raw, 0600); err != nil {
				t.Fatal(err)
			}
			var buf bytes.Buffer
			w := zip.NewWriter(&buf)
			entry, err := w.Create("two.AOE2Record")
			if err != nil {
				t.Fatal(err)
			}
			if _, err = entry.Write(raw); err != nil {
				t.Fatal(err)
			}
			if err = w.Close(); err != nil {
				t.Fatal(err)
			}
			archive := filepath.Join(d, "file.zip")
			if err = os.WriteFile(archive, buf.Bytes(), 0600); err != nil {
				t.Fatal(err)
			}
			src, err := ingest.Open(file)
			if err != nil {
				t.Fatal(err)
			}
			defer src.Close()
			k := keyFor(src.Digest)
			k.Parser = "sage-de-3"
			x, rec, err := src.Decode()
			if err != nil {
				t.Fatal(err)
			}
			if !tc.supportedBefore {
				rec.Timeline = nil
				rec.Capabilities = []string{"de_header"}
				rec.ClockMS = 0
				x.CommandEnd = 0
				x.Events = nil
				x.Tracks["commands"] = 0
			}
			r, err := engine.Analyze(x)
			if err != nil {
				t.Fatal(err)
			}
			s, err := Open(t.TempDir())
			if err != nil {
				t.Fatal(err)
			}
			defer s.Close()
			if err = s.repo.Commit(k, "recording", x, rec, r); err != nil {
				t.Fatal(err)
			}
			check := func(parser string, n int) {
				t.Helper()
				matches, err := s.List()
				if err != nil || len(matches) != 1 || matches[0].ID != k.ID {
					t.Fatal(matches, err)
				}
				a, err := s.Recording(k.ID)
				if err != nil || len(a.Timeline) != n {
					t.Fatal("recording", err)
				}
				study, err := s.Study(k.ID, 10000, true)
				if err != nil || len(study.Blocks) != 1 || len(study.Blocks[0].Events) != n {
					t.Fatal("study", err)
				}
				var out bytes.Buffer
				if err = s.Export(k.ID, &out); err != nil || !bytes.Contains(out.Bytes(), []byte(`"parser":"`+parser+`"`)) {
					t.Fatal("export", err)
				}
			}
			check(k.Parser, len(x.Events))
			result, err := s.Import(archive)
			if err != nil || result.ID != k.ID || result.ReusedReport == tc.upgrade || result.ReusedFacts == tc.upgrade {
				t.Fatal(result, err)
			}
			if tc.upgrade {
				check(ingest.Version, 1)
				var prior recording.Report
				if err = s.repo.Recording(k, &prior); err != nil || len(prior.Timeline) != 0 {
					t.Fatal("old row changed", err)
				}
			} else {
				check(k.Parser, len(x.Events))
				if rows, err := s.repo.List(ingest.Version); err != nil || len(rows) != 0 {
					t.Fatal("unexpected copy", err)
				}
			}
			result, err = s.Import(file)
			if err != nil || result.ID != k.ID || !result.ReusedReport || !result.ReusedFacts {
				t.Fatal(result, err)
			}
		})
	}
}

// Identical cards from two parser revisions must still have distinct keys.
func TestExplanationRevision(t *testing.T) {
	s, err := Open(t.TempDir())
	if err != nil {
		t.Fatal(err)
	}
	defer s.Close()
	x := exampleFacts()
	r, err := engine.Analyze(x)
	if err != nil {
		t.Fatal(err)
	}
	var previous string
	for _, parser := range []string{"sage-de-3", ingest.Version} {
		k := keyFor(x.ID)
		k.Parser = parser
		if err = s.repo.Commit(k, x.Source, x, nil, r); err != nil {
			t.Fatal(err)
		}
		if _, err = s.Rebuild(x.ID); err != nil {
			t.Fatal(err)
		}
		p, err := s.Plan(x.ID, "", 0, 1<<20)
		if err != nil || p.Cached != 0 {
			t.Fatal("stale plan", p, err)
		}
		a, err := s.Explain(x.ID, "point", r.Candidates[0].ID, "", 1<<20)
		if err != nil || a.Cached || a.Key == previous {
			t.Fatal("stale explanation", a, err)
		}
		previous = a.Key
		p, err = s.Plan(x.ID, "", 0, 1<<20)
		if err != nil || p.Cached != 1 {
			t.Fatal("missed answer", p, err)
		}
		m, err := s.List()
		if err != nil || len(m) != 1 || m[0].Explanations != 1 {
			t.Fatal(m, err)
		}
	}
}
