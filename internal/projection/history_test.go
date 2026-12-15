package projection

import (
	"errors"
	"os"
	"reflect"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/ingest"
	"github.com/YJM1024/aoe2-academy/internal/sage"
	"github.com/YJM1024/aoe2-academy/internal/statefeed"
)

func material(t *testing.T, key string) *sage.Source {
	t.Helper()
	path := os.Getenv(key)
	if path == "" {
		t.Skip("set " + key + " for authorized historical input")
	}
	s, err := ingest.OpenContext(t.Context(), path, nil)
	if err != nil {
		t.Fatal("authorized input unavailable")
	}
	t.Cleanup(s.Close)
	return &sage.Source{Digest: s.Digest, Files: s.Files}
}

func entity(f statefeed.Frame, id int) *statefeed.Entity {
	for i := range f.Entities {
		if f.Entities[i].ID == id {
			return &f.Entities[i]
		}
	}
	return nil
}

func TestProjectionHistoricalDualEvidence(t *testing.T) {
	for _, tc := range []struct {
		key                                   string
		seat, id                              int
		visible, hidden, reappeared, conflict int64
	}{
		{"AOE_PLAYBACK_KOTD4", 1, 1863, 79564, 80570, 196542, 0},
		{"ACADEMY_DES05_CANCEL", 2, 4944, 258336, 259337, 260338, 1011088},
	} {
		t.Run(tc.key, func(t *testing.T) {
			src := material(t, tc.key)
			end := max(tc.reappeared, tc.conflict)
			var p *projector
			var old statefeed.Entity
			checks := 0
			done := errors.New("all required instants reached")
			err := statefeed.Stream(t.Context(), src, func(h statefeed.Header) error {
				p = newProjector(tc.seat, h.Map.Width, h.Map.Height, end)
				return nil
			}, func(f statefeed.Frame) error {
				if err := p.observe(t.Context(), f); err != nil {
					return err
				}
				switch f.AtMS {
				case tc.visible, tc.hidden, tc.reappeared:
					raw, got := entity(f, tc.id), entity(p.snapshot(), tc.id)
					if raw == nil || got == nil || got.LastSeenMS == nil || got.Generation <= 0 || got.OwnerID == tc.seat || got.X == nil || got.Y == nil || raw.X == nil || raw.Y == nil {
						t.Fatal("missing enemy evidence")
					}
					if f.AtMS == tc.hidden {
						old.Remembered = true
						if !reflect.DeepEqual(*got, old) || *raw.X == *got.X && *raw.Y == *got.Y {
							t.Fatal("lost sight without frozen memory")
						}
					} else {
						if got.Remembered || got.SeenWindow != f.Window || *got.LastSeenMS != f.AtMS || *got.X != *raw.X || *got.Y != *raw.Y || got.Generation != raw.Generation {
							t.Fatal("wrong visible sample")
						}
						old = *got
					}
					checks++
				case tc.conflict:
					if tc.conflict == 0 {
						break
					}
					for _, id := range []int{5199, 5136} {
						raw, got := entity(f, id), entity(p.snapshot(), id)
						if raw == nil || len(raw.LastSeen) != 3 || raw.LastSeen[tc.seat] == nil || int64(*raw.LastSeen[tc.seat]) != f.AtMS {
							t.Fatal("missing contradictory source")
						}
						if got != nil && (!got.Remembered || *got.LastSeenMS >= f.AtMS) {
							t.Fatal("single signal revealed a current value")
						}
					}
					checks++
				}
				if f.AtMS == end {
					return done
				}
				return nil
			})
			want := 3
			if tc.conflict > 0 {
				want++
			}
			if !errors.Is(err, done) || checks != want {
				t.Fatalf("historical checks %d/%d", checks, want)
			}
		})
	}
}
