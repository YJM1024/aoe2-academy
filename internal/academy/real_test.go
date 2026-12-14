package academy

import (
	"encoding/json"
	"os"
	"path/filepath"
	"slices"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

// The corpus is optional and never downloaded by the test suite.
// Map the seven public sample codes to paths in a local JSON object.
func TestSAGECorpus(t *testing.T) {
	manifest := os.Getenv("ACADEMY_CORPUS")
	if manifest == "" {
		t.Skip("set ACADEMY_CORPUS to a JSON file of seven sample paths")
	}
	raw, e := os.ReadFile(manifest)
	if e != nil {
		t.Fatal(e)
	}
	var paths map[string]string
	if e = json.Unmarshal(raw, &paths); e != nil {
		t.Fatal(e)
	}
	db, e := Open(t.TempDir())
	if e != nil {
		t.Fatal(e)
	}
	defer db.Close()
	var events, between, pairs, observed, kept, overlaps, wood int
	for _, tc := range []struct {
		name           string
		one, two       int64
		pairs, between int
	}{
		{"KotD4", 1282967, 929995, 92, 1}, {"00049", 958166, 1380333, 118, 7}, {"00123", 1371448, 1147224, 171, 17},
		{"03048", 986063, 1354441, 196, 29}, {"02368", 0, 2785884, 283, 14}, {"01927", 1042159, 1002098, 492, 13}, {"01846", 2104903, 2165709, 217, 9},
	} {
		t.Run(tc.name, func(t *testing.T) {
			m, e := db.Import(paths[tc.name])
			if e != nil {
				t.Fatal(e)
			}
			r := m.Report
			a := r.Summary.Audit
			if len(a.AdaptiveMissed) != 0 || a.GarrisonPairs != tc.pairs || a.BetweenFrames != tc.between || a.Events != int(r.Summary.Tracks["commands"]+r.Summary.Tracks["events"]) {
				t.Fatalf("event/sample regression %+v", a)
			}
			if tc.name != "KotD4" {
				pairs += a.GarrisonPairs
				between += a.BetweenFrames
				overlaps += r.Summary.CandidateCounts["dual_range"]
				wood += r.Summary.CandidateCounts["wood_low"]
			}
			events += a.Events
			observed += a.Observations
			kept += a.Retained
			first := map[int]int64{}
			var target engine.Candidate
			for _, p := range r.Candidates {
				if p.Kind == "dual_range" && first[p.Side] == 0 {
					first[p.Side] = p.Start
					if p.Side == 2 && tc.name == "KotD4" {
						target = p
					}
				}
				if tc.name == "00123" && p.Kind == "cancel_build" && slices.Contains(p.Entities, 5386) {
					target = p
				}
				if tc.name == "00049" && p.Kind == "tower_observed" && slices.Contains(p.Entities, 4416) {
					target = p
				}
			}
			if first[1] != tc.one || first[2] != tc.two {
				t.Errorf("range mismatch: %v", first)
			}
			if tc.name == "KotD4" || tc.name == "00123" || tc.name == "00049" {
				if target.ID == "" {
					t.Fatal("missing target")
				}
				f, e := db.Facts(m.ID)
				if e != nil {
					t.Fatal(e)
				}
				clip, e := f.Clip(target, 5000)
				if e != nil {
					t.Fatal(e)
				}
				if tc.name == "KotD4" {
					if !slices.Equal(target.Entities, []int{2509, 2737}) {
						t.Error(target)
					}
					seen := map[int64]bool{}
					for _, ref := range clip.Evidence {
						seen[ref.Ref.At] = true
					}
					for _, at := range []int64{624368, 868073, 920995, 928979, 929995, 930997} {
						if !seen[at] {
							t.Errorf("missing evidence %d", at)
						}
					}
					for _, ev := range f.Events {
						if ev.Source == "commands" && ev.Side > 0 {
							t.Fatal("false issuer")
						}
					}
				}
				if tc.name == "00123" {
					if target.Start != 1008202 || target.End != 1009021 || target.Evidence[1].At != 1009008 {
						t.Error(target)
					}
					for _, fr := range clip.Frames {
						if fr.At >= target.Start && fr.At <= target.End {
							t.Fatal("not strictly between frames")
						}
					}
				}
				a, e := db.Explain(m.ID, "point", target.ID, "evidence", 4096)
				if e != nil || a.Cached {
					t.Fatal(a, e)
				}
				b, e := db.Explain(m.ID, "point", target.ID, "evidence", 0)
				if e != nil || !b.Cached || a.Key != b.Key {
					t.Fatal(b, e)
				}
			}
			again, e := db.Import(paths[tc.name])
			if e != nil || !again.ReusedReport || !again.ReusedFacts {
				t.Fatal("cache miss", e)
			}
			t.Logf("%d observations => %d retained, %d events, %d candidates", a.Observations, a.Retained, a.Events, len(r.Candidates))
		})
	}
	t.Logf("combined: %d observations => %d retained, %d events", observed, kept, events)
	if pairs != 1477 || between != 89 || overlaps != 136 || wood != 177 {
		t.Errorf("six-match counts: %d %d %d %d", pairs, between, overlaps, wood)
	}
}
func TestRecordingCorpus(t *testing.T) {
	dir := os.Getenv("AOE2_RECORDINGS")
	if dir == "" {
		t.Skip("set AOE2_RECORDINGS")
	}
	db, e := Open(t.TempDir())
	if e != nil {
		t.Fatal(e)
	}
	defer db.Close()
	for name, count := range map[string]int{"de-50.2.aoe2record": 320, "de-61.5.aoe2record": 136, "de-66.6.aoe2record": 135} {
		m, e := db.Import(filepath.Join(dir, name))
		if e != nil {
			t.Fatal(e)
		}
		rec, e := db.Recording(m.ID)
		if e != nil {
			t.Fatal(e)
		}
		s := m.Report.Summary
		if s.Audit.Events != len(rec.Timeline) || s.Audit.Observations != 0 || s.CandidateCounts["build_order"] != count || s.CandidateCounts["dual_range"] != 0 {
			t.Fatal(s)
		}
		f, e := db.Facts(m.ID)
		if e != nil {
			t.Fatal(e)
		}
		for _, c := range m.Report.Candidates {
			if c.Kind == "build_order" {
				clip, e := f.Clip(c, 0)
				if e != nil || len(clip.Frames) > 0 || clip.Evidence[0].Event.ByteLength == 0 {
					t.Fatal("bad command evidence", e)
				}
				break
			}
		}
	}
}
