package playclock

import (
	"context"
	"errors"
	"io"
	"math"
	"os"
	"reflect"
	"sync/atomic"
	"testing"
	"time"

	"github.com/YJM1024/aoe2-academy/internal/ingest"
	"github.com/YJM1024/aoe2-academy/internal/projection"
	"github.com/YJM1024/aoe2-academy/internal/replaypack"
	"github.com/YJM1024/aoe2-academy/internal/sage"
	"github.com/YJM1024/aoe2-academy/internal/statefeed"
)

func apply(t *testing.T, c *Clock, cmd Command) Result {
	t.Helper()
	r, err := c.Apply(t.Context(), cmd)
	if err != nil {
		t.Fatalf("%s: %v", cmd.Op, err)
	}
	if r.Frame.Window >= 0 && r.Frame.AtMS > r.MS || len(r.Frame.Events) != 0 {
		t.Fatal("future frame or duplicated events")
	}
	return r
}

// The development export has commands, lifecycle changes and events in the
// same gap. The expected keys below come from physical Parquet rows.
func TestEventOrder(t *testing.T) {
	path := os.Getenv("ACADEMY_DES05_CANCEL")
	if path == "" {
		t.Skip("requires authorized state tables")
	}
	src, err := ingest.Open(path)
	if err != nil {
		t.Fatal("open observations")
	}
	defer src.Close()
	f, err := os.CreateTemp(t.TempDir(), "clock")
	if err != nil {
		t.Fatal(err)
	}
	defer f.Close()
	m, err := replaypack.Build(t.Context(), &sage.Source{Digest: src.Digest, Files: src.Files}, f)
	if err != nil {
		t.Fatal(err)
	}
	reader, err := replaypack.Open(t.Context(), f, m.Size)
	if err != nil {
		t.Fatal(err)
	}
	c, err := New(reader, 0, m.LastMS)
	if err != nil {
		t.Fatal(err)
	}
	if _, err := New(reader, 2, 1); err != ErrRange {
		t.Fatal("reversed range")
	}
	first := apply(t, c, Command{Op: "next"})
	if first.Ordinal != 1 || first.Frame.Window != -1 || len(first.Events) != 1 {
		t.Fatal("first step before first world window")
	}
	if _, err := c.Apply(t.Context(), Command{Op: "prev"}); err != io.EOF {
		t.Fatalf("before first: %v", err)
	}
	const start = 1008202
	const end = 1009021
	apply(t, c, Command{Op: "seek", MS: start - 1})
	keys := []struct {
		ms           int64
		source       string
		row, ordinal int
	}{
		{start, "commands", 4195, 1}, {start, "commands", 4196, 2},
		{start, "entities", 3187281, 3}, {start, "events", 2604, 4},
		{1008397, "commands", 4197, 1}, {1009008, "commands", 4198, 1},
		{1009008, "events", 2605, 2}, {end, "entities", 3187281, 1},
	}
	var forward []statefeed.Event
	for i, k := range keys {
		r := apply(t, c, Command{Op: "next"})
		if r.MS != k.ms || r.Ordinal != k.ordinal || len(r.Events) != 1 || r.Events[0].Source != k.source || r.Events[0].Row != k.row || r.Frame.AtMS != 1008085 {
			t.Fatalf("step %d at %d ordinal %d", i, r.MS, r.Ordinal)
		}
		forward = append(forward, r.Events[0])
	}
	for i := len(keys) - 2; i >= 0; i-- {
		r := apply(t, c, Command{Op: "prev"})
		if r.Ordinal != keys[i].ordinal || !reflect.DeepEqual(r.Events, forward[i:i+1]) {
			t.Fatalf("reverse %d", i)
		}
	}
	apply(t, c, Command{Op: "play"})
	tail := apply(t, c, Command{Op: "tick", MS: end - start})
	if !reflect.DeepEqual(tail.Events, forward[1:]) {
		t.Fatal("prefix resume")
	}
	group := apply(t, c, Command{Op: "seek", MS: start})
	if group.Ordinal != 4 || !reflect.DeepEqual(group.Events, forward[:4]) {
		t.Fatal("seek group")
	}
	apply(t, c, Command{Op: "seek", MS: start - 1})
	apply(t, c, Command{Op: "speed", Rate: "0.25"})
	for i := 0; i < 3; i++ {
		r := apply(t, c, Command{Op: "tick", MS: 1})
		if r.MS != start-1 || len(r.Events) != 0 {
			t.Fatal("fraction rounded up")
		}
	}
	apply(t, c, Command{Op: "pause"})
	if r := apply(t, c, Command{Op: "tick", MS: math.MaxInt64}); r.MS != start-1 || r.Playing {
		t.Fatal("paused advancement")
	}
	apply(t, c, Command{Op: "play"})
	group.Rate = "0.25"
	if r := apply(t, c, Command{Op: "tick", MS: 1}); !reflect.DeepEqual(group, r) {
		t.Fatal("fraction or pause drift")
	}
	apply(t, c, Command{Op: "speed", Rate: "8"})
	apply(t, c, Command{Op: "seek", MS: start - 1})
	r := apply(t, c, Command{Op: "tick", MS: 103})
	if !reflect.DeepEqual(r.Events, forward) {
		t.Fatal("fast replay")
	}
	if _, err := c.Apply(t.Context(), Command{Op: "tick", MS: math.MaxInt64}); err != ErrRange {
		t.Fatal("overflow")
	}
	if now := apply(t, c, Command{Op: "tick"}); now.MS != r.MS || len(now.Events) != 0 {
		t.Fatal("failed tick moved cursor")
	}
	ctx, cancel := context.WithCancel(t.Context())
	cancel()
	if _, err := c.Apply(ctx, Command{Op: "seek", MS: 1}); err != context.Canceled {
		t.Fatal("canceled read")
	}
	if now := apply(t, c, Command{Op: "pause"}); now.MS != r.MS {
		t.Fatal("canceled read committed")
	}
	apply(t, c, Command{Op: "seek", MS: m.LastMS})
	if _, err := c.Apply(t.Context(), Command{Op: "next"}); err != io.EOF {
		t.Fatal("past last")
	}
	// Two commands coincide with the actual world sample here. Even a
	// correct timestamp would be premature until its full group is consumed.
	apply(t, c, Command{Op: "seek", MS: 41118})
	prefix := apply(t, c, Command{Op: "next"})
	if prefix.MS != 41119 || prefix.Ordinal != 1 || prefix.Frame.AtMS >= prefix.MS || prefix.Frame.Window < 0 {
		t.Fatal("premature world observation")
	}
	full := apply(t, c, Command{Op: "seek", MS: 41119})
	if full.Ordinal < 2 || full.Frame.AtMS != 41119 {
		t.Fatal("missing world observation")
	}
	previous := apply(t, c, Command{Op: "prev"})
	if previous.Frame.AtMS != prefix.Frame.AtMS || previous.Ordinal != full.Ordinal-1 {
		t.Fatal("reverse retained later snapshot")
	}
	restored := apply(t, c, Command{Op: "next"})
	if !reflect.DeepEqual(restored.Frame, full.Frame) {
		t.Fatal("reverse replay changed world")
	}
	t.Run("CrossBlock", func(t *testing.T) {
		i := len(m.Blocks) / 2
		b := m.Blocks[i]
		from := m.Blocks[i-1].FirstMS
		var want []statefeed.Event
		if err := reader.Read(t.Context(), from, b.LastMS, func(f statefeed.Frame) error {
			want = append(want, f.Events...)
			return nil
		}); err != nil {
			t.Fatal(err)
		}
		if len(want) == 0 || want[0].AtMS >= b.FirstMS || want[len(want)-1].AtMS < b.FirstMS {
			t.Fatal("missing boundary observations")
		}
		apply(t, c, Command{Op: "seek", MS: from - 1})
		apply(t, c, Command{Op: "speed", Rate: "1"})
		apply(t, c, Command{Op: "play"})
		now := apply(t, c, Command{Op: "tick", MS: b.LastMS - from + 1})
		if !reflect.DeepEqual(now.Events, want) {
			t.Fatal("cross-block events")
		}
	})
	t.Run("Restricted", func(t *testing.T) {
		s, err := projection.Restrict(reader, 2, 259337)
		if err != nil {
			t.Fatal(err)
		}
		view, err := New(s, m.FirstMS, 259337)
		if err != nil {
			t.Fatal(err)
		}
		r := apply(t, view, Command{Op: "seek", MS: 259337})
		if r.Ordinal != 0 || len(r.Events)+len(r.Frame.Fog)+len(r.Frame.Players) != 0 {
			t.Fatal("restricted counts")
		}
		found := false
		for _, e := range r.Frame.Entities {
			if e.ID == 4944 && e.Remembered && e.LastSeenMS != nil && *e.LastSeenMS == 258336 {
				found = true
			}
		}
		if !found {
			t.Fatal("missing last visible observation")
		}
		if _, err := view.Apply(t.Context(), Command{Op: "prev"}); err != io.EOF {
			t.Fatal("hidden cursor")
		}
		if _, err := view.Apply(t.Context(), Command{Op: "seek", MS: 259338}); err != ErrRange {
			t.Fatal("cutoff")
		}
	})
	t.Run("Superseded", func(t *testing.T) { testSuperseded(t, f, m) })
	// Mutate only the disposable copy, after all intact-pack checks.
	b := m.Blocks[len(m.Blocks)/2]
	var buf [1]byte
	if _, err := f.ReadAt(buf[:], b.Offset); err != nil {
		t.Fatal(err)
	}
	buf[0] ^= 1
	if _, err := f.WriteAt(buf[:], b.Offset); err != nil {
		t.Fatal(err)
	}
	damaged, err := replaypack.Open(t.Context(), f, m.Size)
	if err != nil {
		t.Fatal(err)
	}
	dc, err := New(damaged, 0, m.LastMS)
	if err != nil {
		t.Fatal(err)
	}
	before := apply(t, dc, Command{Op: "seek", MS: m.FirstMS})
	var block *replaypack.BlockError
	if _, err := dc.Apply(t.Context(), Command{Op: "seek", MS: b.FirstMS}); !errors.As(err, &block) || block.ID != b.ID {
		t.Fatal("unreported corrupt block")
	}
	if got := apply(t, dc, Command{Op: "pause"}); got.MS != before.MS {
		t.Fatal("corrupt seek committed")
	}
	apply(t, dc, Command{Op: "seek", MS: m.LastMS})

}

// Delay one real disk read after it completes, without replacing its bytes,
// the package reader, or the playback source.
type delayedFile struct {
	*os.File
	delay            atomic.Bool
	arrived, release chan struct{}
}

func (f *delayedFile) ReadAt(buf []byte, off int64) (int, error) {
	n, err := f.File.ReadAt(buf, off)
	if f.delay.CompareAndSwap(true, false) {
		close(f.arrived)
		<-f.release
	}
	return n, err
}

func testSuperseded(t *testing.T, f *os.File, m replaypack.Manifest) {
	file := &delayedFile{File: f, arrived: make(chan struct{}), release: make(chan struct{})}
	reader, err := replaypack.Open(t.Context(), file, m.Size)
	if err != nil {
		t.Fatal(err)
	}
	clock, err := New(reader, 0, m.LastMS)
	if err != nil {
		t.Fatal(err)
	}
	file.delay.Store(true)
	done := make(chan error, 1)
	go func() { _, err := clock.Apply(t.Context(), Command{Op: "seek", MS: m.LastMS}); done <- err }()
	select {
	case <-file.arrived:
	case <-time.After(15 * time.Second):
		close(file.release)
		t.Fatal("no pending disk read")
	}
	// Changing playback speed at the initial position requires no disk access.
	_, err = clock.Apply(t.Context(), Command{Op: "speed", Rate: "4"})
	close(file.release)
	if err != nil {
		t.Fatal(err)
	}
	if err := <-done; !errors.Is(err, ErrSuperseded) {
		t.Fatalf("late read: %v", err)
	}
	if got := apply(t, clock, Command{Op: "pause"}); got.MS != 0 || got.Rate != "4" {
		t.Fatal("stale cursor")
	}
}
