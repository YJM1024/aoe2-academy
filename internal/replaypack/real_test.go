package replaypack

import (
	"bytes"
	"errors"
	"os"
	"slices"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/ingest"
	"github.com/YJM1024/aoe2-academy/internal/observation"
	"github.com/YJM1024/aoe2-academy/internal/playback"
	"github.com/YJM1024/aoe2-academy/internal/sage"
	"github.com/YJM1024/aoe2-academy/internal/statefeed"
)

func original(t *testing.T, env string) *ingest.Source {
	t.Helper()
	root := os.Getenv(env)
	if root == "" {
		t.Skip("set " + env + " to the authorized SAGE directory")
	}
	s, err := ingest.Open(root)
	if err != nil {
		t.Fatal("cannot open observation snapshot")
	}
	t.Cleanup(func() { s.Close() })
	return s
}
func TestRealPackage(t *testing.T) {
	ctx := t.Context()
	for i, name := range []string{"AOE_PLAYBACK_KOTD4", "ACADEMY_DES05_CANCEL"} {
		s := original(t, name)
		src := &sage.Source{Digest: s.Digest, Files: s.Files}
		f, err := os.CreateTemp(t.TempDir(), "pack-*")
		if err != nil {
			t.Fatal(err)
		}
		defer f.Close()
		m, err := Build(ctx, src, f)
		if err != nil {
			t.Fatal(err)
		}
		t.Logf("sample %d bytes %d blocks %d", i, m.Size, len(m.Blocks))
		r, err := Open(ctx, f, m.Size)
		if err != nil {
			t.Fatal(err)
		}
		if err = r.Verify(ctx); err != nil {
			t.Fatal(err)
		}
		if r.header.Map.Frames != []int{1893, 1801}[i] || m.SourceSHA256 != src.Digest || m.RootSHA256 != r.m.RootSHA256 {
			t.Fatal("source, windows or index root mismatch")
		}
		if i == 1 {
			lateRead(t, f, m)
			var rows []int
			want := map[int64]int{1008202: 2604, 1009008: 4198, 1009021: 3187281}
			err = r.Events(ctx, 1008202, 1009021, func(v statefeed.Event) error {
				rows = append(rows, v.Row)
				if want[v.AtMS] == v.Row {
					if !slices.ContainsFunc(v.Record.Objects, func(ref observation.Reference) bool { return ref.ID == 5386 && ref.Generation == 1 }) {
						t.Fatal("wrong object generation")
					}
					delete(want, v.AtMS)
				}
				return nil
			})
			if err != nil || len(want) != 0 || len(rows) < 2 || rows[0] != 4195 || rows[1] != 4196 {
				t.Fatal("missing inter-window evidence", err)
			}
			for _, ms := range []int64{1009007, 1009008, 1009009} {
				hit, err := r.Seek(ctx, ms)
				if err != nil || hit.AtMS != 1008085 || slices.ContainsFunc(hit.Events, func(v statefeed.Event) bool { return v.Source == "commands" && v.Row == 4198 }) != (ms == 1009008) {
					t.Fatal("wrong cancellation boundary", ms, err)
				}
			}
			compareMutations(t, r)
			diff, err := r.Compare(ctx, src)
			if err != nil || diff != nil {
				t.Fatal("source comparison", diff, err)
			}
			if _, err := r.Compare(ctx, &sage.Source{}); !errors.Is(err, ErrIdentity) {
				t.Fatal("source identity")
			}
		}
		// Target a real event before the damaged block's first world.
		var b Block
		var eventMS int64 = -1
		for id := len(m.Blocks) / 2; id < len(m.Blocks)-1; id++ {
			b = m.Blocks[id]
			if err := r.Events(ctx, m.Blocks[id-1].LastMS+1, b.FirstMS-1, func(v statefeed.Event) error { eventMS = v.AtMS; return nil }); err != nil {
				t.Fatal(err)
			}
			if eventMS >= 0 {
				break
			}
		}
		if eventMS < 0 {
			t.Fatal("no cross-block evidence")
		}

		var bit [1]byte
		if _, err = f.ReadAt(bit[:], b.Offset); err != nil {
			t.Fatal(err)
		}
		bit[0] ^= 1
		if _, err = f.WriteAt(bit[:], b.Offset); err != nil {
			t.Fatal(err)
		}
		r.Invalidate()
		_, err = r.Seek(ctx, b.FirstMS)
		var bad *BlockError
		if !errors.As(err, &bad) || bad.ID != b.ID {
			t.Fatal("wrong corrupt block", err)
		}
		if err = r.Events(ctx, eventMS, eventMS, func(statefeed.Event) error { t.Fatal("corrupt early event"); return nil }); !errors.As(err, &bad) || bad.ID != b.ID || bad.FirstMS != m.Blocks[b.ID-1].LastMS+1 || bad.FirstMS > eventMS || bad.LastMS != b.LastMS {
			t.Fatal("interval excludes event", err)
		}
		if _, err = r.Seek(ctx, m.Blocks[b.ID+1].FirstMS); err != nil {
			t.Fatal(err)
		}
		bit[0] ^= 1
		if _, err = f.WriteAt(bit[:], b.Offset); err != nil {
			t.Fatal(err)
		}
		r.Invalidate()
		if _, err = r.Seek(ctx, b.FirstMS); err != nil {
			t.Fatal("recovery failed", err)
		}
	}
}

func TestLegacyMigration(t *testing.T) {
	ctx := t.Context()
	src := original(t, "AOE_PLAYBACK_KOTD4")
	timeline, err := playback.Open(src.Root)
	if err != nil {
		t.Fatal("cannot open legacy timeline")
	}
	var old bytes.Buffer
	if err = timeline.WriteArchive(&old, src.Digest); err != nil {
		t.Fatal(err)
	}
	oldReader := bytes.NewReader(old.Bytes())
	before := checksum(old.Bytes())
	var dest bytes.Buffer
	m, err := Migrate(ctx, oldReader, oldReader.Size(), &dest)
	if err != nil {
		t.Fatal(err)
	}
	r, err := Open(ctx, bytes.NewReader(dest.Bytes()), m.Size)
	if err != nil {
		t.Fatal(err)
	}
	if err := CompareLegacy(ctx, oldReader, oldReader.Size(), r); err != nil {
		t.Fatal(err)
	}
	if r.header.Map.Frames != 1893 || m.Origin != originLegacy || m.SourceSHA256 != src.Digest || len(r.header.Report.Gaps) == 0 {
		t.Fatal("legacy scope changed")
	}
	if before != checksum(old.Bytes()) {
		t.Fatal("original changed")
	}
	r.header.Map.Terrain[0] ^= 1
	if err := CompareLegacy(ctx, oldReader, oldReader.Size(), r); !errors.Is(err, ErrInvalid) {
		t.Fatal("bad map accepted")
	}
	old.Bytes()[old.Len()/2] ^= 1
	if _, err := Migrate(ctx, oldReader, oldReader.Size(), &bytes.Buffer{}); !errors.Is(err, ErrInvalid) {
		t.Fatal("corrupt legacy accepted")
	}
	old.Bytes()[old.Len()/2] ^= 1
	a, err := playback.ReadArchive(oldReader, oldReader.Size())
	if err != nil {
		t.Fatal(err)
	}
	if f, ok, err := a.At(m.LastMS); err != nil || !ok || f.Window != 1892 || checksum(old.Bytes()) != before {
		t.Fatal("fallback failed")
	}
}

// Mutate only copies of an observed frame. Both the short-lived object and
// its cancellation occur before the next world sample, in stable row order.
func compareMutations(t *testing.T, r *Reader) {
	t.Helper()
	var want statefeed.Frame
	if err := r.Read(t.Context(), 1008086, 1009086, func(f statefeed.Frame) error { want = f; return nil }); err != nil || want.AtMS != 1009086 {
		t.Fatal("reference window", err)
	}
	command := slices.IndexFunc(want.Events, func(e statefeed.Event) bool { return e.Source == "commands" && e.Row == 4198 })
	birth := slices.IndexFunc(want.Events, func(e statefeed.Event) bool { return e.Kind == "created" && e.Row == 3187281 })
	if command < 0 || birth < 0 {
		t.Fatal("missing cancellation or creation")
	}
	run := func(f statefeed.Frame) *Difference {
		c := comparison{last: 1008085}
		c.frame(want, f)
		if c.first == nil {
			t.Fatal("wrong frame reported equal")
		}
		return c.first
	}
	changed := want
	changed.Events = copyEvents(want.Events)
	changed.Entities = slices.Clone(want.Entities)
	changed.Events[birth].Record.Values["id"] = 5387
	changed.Entities[0].OwnerID += 12
	if d := run(changed); d.AtMS != 1008202 || d.Row != 3187281 || d.Track != "entities" || d.Expected != "5386" || d.Actual != "5387" || d.MaxError != 12 || d.LastMatchMS < 1008085 || d.LastMatchMS >= 1008202 {
		t.Fatal("bad first or worst difference", d)
	}
	changed = want
	changed.Events = copyEvents(want.Events)
	changed.Events[command].Kind = "other"
	if d := run(changed); d.AtMS != 1009008 || d.Field != "Kind" || d.Expected != "cancelbuild" || d.Actual != "other" || d.Missing != 0 || d.Extra != 0 {
		t.Fatal("wrong type change", d)
	}
	changed.Events = slices.Delete(copyEvents(want.Events), command, command+1)
	if d := run(changed); d.Missing != 1 || d.Extra != 0 || d.Row != 4198 {
		t.Fatal("missing command", d)
	}
	changed.Events = slices.Insert(copyEvents(want.Events), command, want.Events[command])
	if d := run(changed); d.Missing != 0 || d.Extra != 1 || d.Row != 4198 {
		t.Fatal("duplicate command", d)
	}
}
