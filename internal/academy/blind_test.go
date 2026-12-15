package academy

import (
	"cmp"
	"os"
	"reflect"
	"slices"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

// Reconstruct each entire track from core intervals, ignoring padded context.
// Keep source order for observations at the same time.
func verifyBlindTrack[T any](t *testing.T, p engine.BlindPacket, input []T, rows func(engine.BlindWindow) []T, at func(T) int64) {
	t.Helper()
	expected := slices.Clone(input)
	slices.SortStableFunc(expected, func(a, b T) int { return cmp.Compare(at(a), at(b)) })
	i := 0
	for _, w := range p.Windows {
		for _, v := range rows(w) {
			if at(v) < w.From || at(v) > w.To {
				t.Fatal("row outside context")
			}
			if at(v) < w.Start || at(v) > w.End {
				continue
			}
			if i >= len(expected) || !reflect.DeepEqual(expected[i], v) {
				t.Fatalf("first difference at %T row %d", v, i)
			}
			i++
		}
	}
	if i != len(input) {
		t.Fatalf("read %d of %d observations", i, len(input))
	}
}

func TestBlindCorpus(t *testing.T) {
	path := os.Getenv("ACADEMY_STUDY_STORE")
	if path == "" {
		t.Skip("requires imported corpus")
	}
	s, err := Open(path)
	if err != nil {
		t.Fatal(err)
	}
	defer s.Close()
	matches, err := s.List()
	if err != nil || len(matches) == 0 {
		t.Fatal("empty corpus", err)
	}
	var windows, events, frames, clock, transients int
	for _, m := range matches {
		x, err := s.Facts(m.ID)
		if err != nil {
			t.Fatal(err)
		}
		config := engine.BlindSpec{Seed: "coverage-v1", Count: 256, Width: 30000, Pad: 5000, Kind: "dual_range", Side: 1}
		if x.Source == "recording" {
			config.Kind = "build_order"
		}
		p, err := engine.BlindWindows(x, config)
		if err != nil {
			t.Fatal(err)
		}
		if p.Population != int64(len(p.Windows)) {
			t.Fatal("corpus check needs all windows; use games up to 128 minutes")
		}
		for i, w := range p.Windows {
			if w.Start != int64(i)*config.Width || i > 0 && w.Start != p.Windows[i-1].End+1 {
				t.Fatal("invalid core boundary")
			}
		}
		verifyBlindTrack(t, p, x.Events, func(w engine.BlindWindow) []engine.Event { return w.Events }, func(e engine.Event) int64 { return e.At })
		verifyBlindTrack(t, p, x.Frames, func(w engine.BlindWindow) []engine.Frame { return w.Frames }, func(f engine.Frame) int64 { return f.At })
		verifyBlindTrack(t, p, x.Clock, func(w engine.BlindWindow) []int64 { return w.Clock }, func(at int64) int64 { return at })
		verifyBlindTrack(t, p, x.Transients, func(w engine.BlindWindow) []engine.Life { return w.Transients }, func(v engine.Life) int64 { return v.Deleted })
		windows += len(p.Windows)
		events += len(x.Events)
		frames += len(x.Frames)
		clock += len(x.Clock)
		transients += len(x.Transients)
	}
	t.Logf("checked %d matches, %d core windows, %d events, %d frames, %d times and %d transients", len(matches), windows, events, frames, clock, transients)
}
