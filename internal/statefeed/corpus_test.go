package statefeed

import (
	"context"
	"fmt"
	"os"
	"path/filepath"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/sage"
)

type counts struct{ frames, entities, action, created, deleted, events, commands, fog int }

// Frozen from direct DuckDB physical-row scans. Keys are final world times.
// The private store is optional for public unit tests only.
func TestSAGEFeedCorpus(t *testing.T) {
	root := os.Getenv("ACADEMY_OBSERVATION_STORE")
	if root == "" {
		t.Skip("set ACADEMY_OBSERVATION_STORE for the seven original SAGE materials")
	}
	want := map[int64]counts{
		1804422: {1803, 5336679, 177851, 1219, 4023, 8667, 4745, 25977600},
		3613956: {3577, 13835245, 777636, 5131, 29538, 55923, 10998, 51523200},
		1802424: {1801, 5705479, 164040, 976, 3372, 7924, 7499, 25948800},
		1800322: {1788, 4013465, 163865, 1194, 3102, 6880, 4992, 25761600},
		3600522: {3595, 10661859, 715116, 5535, 32140, 59649, 8834, 51782400},
		3613698: {3577, 10015352, 777362, 8822, 32462, 68879, 8598, 51523200},
		1909997: {1893, 3443118, 192664, 1327, 5641, 10787, 6240, 27273600},
	}
	inputs, err := filepath.Glob(filepath.Join(root, "sources", "*", "world.parquet"))
	if err != nil || len(inputs) != len(want) {
		t.Fatal("expected seven SAGE materials")
	}
	for i, path := range inputs {
		t.Run(fmt.Sprintf("game%d", i+1), func(t *testing.T) {
			dir := filepath.Dir(path)
			src := &sage.Source{Digest: filepath.Base(dir), Files: map[string]string{}}
			for _, name := range []string{"players", "commands", "events", "map", "world", "fow", "entities"} {
				src.Files[name+".parquet"] = filepath.Join(dir, name+".parquet")
			}
			var got counts
			var last int64
			prev := int64(-1)
			cancel := false
			err := Stream(context.Background(), src, func(h Header) error {
				last = h.Map.LastMS
				if _, ok := want[last]; !ok || h.Map.Width != 120 || h.Map.Height != 120 || h.Digest != src.Digest {
					t.Fatal("unexpected header")
				}
				for _, track := range []string{"facing", "action_start", "action_stop", "interruption"} {
					gap := false
					for _, g := range h.Report.Gaps {
						if g.Track == track {
							gap = true
						}
					}
					if !gap || h.Report.Tracks[track].Samples != 0 {
						t.Fatalf("missing gap %s", track)
					}
				}
				return nil
			}, func(f Frame) error {
				if f.Window != got.frames || f.AtMS <= prev || len(f.Players) != 3 {
					t.Fatalf("bad world %d", f.Window)
				}
				got.frames++
				for _, e := range f.Entities {
					got.entities++
					if e.Row != got.entities || e.DoppleFlag != (e.Generation == 0) || e.Facing != nil || len(e.LastSeen) != 3 {
						t.Fatalf("entity %d", got.entities)
					}
					if e.Action != nil {
						if e.Action.Type != nil {
							got.action++
						}
						if e.Action.StartTime != nil || e.Action.StopTime != nil || e.Action.Interrupted != nil {
							t.Fatal("invented action evidence")
						}
					}
					if last == 1802424 && e.Row == 3187281 {
						if e.ID != 5386 || e.Generation != 1 || e.OwnerID != 1 || e.DuctType != "Transient" || *e.CreatedMS != 1008202 || *e.DeletedMS-*e.CreatedMS != 819 || *e.X != 94.5 || *e.Y != 104.5 || e.LastSeen[0] != nil || e.MasterID != -1 {
							t.Fatal("transient evidence")
						}
					}
				}
				for i, e := range f.Events {
					if e.AtMS <= prev || e.AtMS > f.AtMS || i > 0 && compareEvent(f.Events[i-1], e) >= 0 || e.Record.AtMS != e.AtMS || e.Record.Row != e.Row {
						t.Fatal("invalid event chronology")
					}
					switch e.Source {
					case "events":
						got.events++
						if e.Row != got.events {
							t.Fatal("events order")
						}
					case "commands":
						got.commands++
						if e.Row != got.commands {
							t.Fatal("commands order")
						}
					case "entities":
						if e.Kind == "created" {
							got.created++
							if _, ok := e.Record.Values["sage:deletionTime"]; ok {
								t.Fatal("future death")
							}
						} else if e.Kind == "deleted" {
							got.deleted++
						} else {
							t.Fatal("invalid lifecycle")
						}
					default:
						t.Fatal("invalid source")
					}
				}
				for _, g := range f.Fog {
					got.fog++
					if g.Row != got.fog || g.AtMS <= prev || g.AtMS > f.AtMS {
						t.Fatal("fog chronology")
					}
				}
				if last == 1802424 && f.Window == 1007 {
					if prev != 1008085 || f.AtMS != 1009086 {
						t.Fatal("cancel interval")
					}
					checkCancellation(t, f.Events)
					cancel = true
				}
				prev = f.AtMS
				return nil
			})
			if err != nil {
				t.Fatal(err)
			}
			if got != want[last] || last == 1802424 && !cancel {
				t.Fatalf("got %+v want %+v", got, want[last])
			}
			delete(want, last)
			t.Logf("world end %d counts %+v", last, got)
		})
	}
}

func checkCancellation(t *testing.T, values []Event) {
	t.Helper()
	for _, c := range []struct {
		s    string
		row  int
		at   int64
		kind string
	}{
		{"events", 2604, 1008202, "lifeCycle"}, {"commands", 4198, 1009008, "cancelbuild"},
		{"entities", 3187281, 1008202, "created"}, {"entities", 3187281, 1009021, "deleted"},
	} {
		for _, end := range []int64{c.at - 1, c.at, c.at + 1} {
			count := 0
			for _, e := range Slice(values, 1008085, end) {
				if e.Source != c.s || e.Row != c.row || e.Kind != c.kind {
					continue
				}
				count++
				refs := e.Record.Objects
				if e.AtMS != c.at || len(refs) != 1 || refs[0].ID != 5386 || refs[0].Generation != 1 {
					t.Fatalf("bad reference %+v", c)
				}
			}
			if (end < c.at && count != 0) || (end >= c.at && count != 1) {
				t.Fatalf("cutoff %d %+v hits %d", end, c, count)
			}
		}
	}
	tie := Slice(values, 1008202, 1008202)
	if len(tie) < 2 || tie[0].Row != 4195 || tie[1].Row != 4196 || tie[0].Source != "commands" || tie[1].Source != "commands" {
		t.Fatal("same tick order")
	}
}
