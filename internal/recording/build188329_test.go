package recording

import (
	"bytes"
	"io"
	"math"
	"os"
	"reflect"
	"testing"
)

func TestExactBuildAndSave(t *testing.T) {
	for _, pair := range [][2]uint32{
		{188329, 0x44e665}, {188329, 0x44e667}, // both display as 68.90
		{188328, 0x44e666}, {188330, 0x44e666},
		{158041, 0x44e666}, {188329, 0x429999},
	} {
		b := fixtureWithSave(t, pair[0], pair[1], 1, words(2, 100), action(11, 100, []byte{0}))
		r, err := Parse(bytes.NewReader(b))
		if err != nil || SupportsStream(pair[0], pair[1]) || len(r.Timeline) != 0 || r.Syncs != 0 ||
			!reflect.DeepEqual(r.Capabilities, []string{"de_header"}) || len(r.Gaps) != 2 ||
			r.Gaps[1] != (Gap{r.HeaderBytes, len(b), "unverified_build_or_save"}) {
			t.Fatalf("unexpected stream for build/save %v", pair)
		}
	}
}

func TestBuild188329(t *testing.T) {
	// Exercise both fixed payloads and selection lists. Use an unaligned
	// gather-point selection and an extended queue with one object.
	x, y := math.Float32bits(12.5), math.Float32bits(18)
	gather := append(words(1, x, y, 0, 0), 0)
	valid := []struct {
		code byte
		data []byte
	}{
		{0, words(10, x, y, 1, 0, 42)}, {1, words(1, 42)},
		{3, words(0, x, y, 0xffff, 0)}, {11, []byte{0}},
		{18, words(1, 0, 42)}, {23, words(1, 0, 42)},
		{101, append(append(words(10, 101<<16|1, 0), 0), words(42)...)},
		{102, words(1, x, y, 70, 0, 0, 0, 42)}, {106, words(10)},
		{120, append(gather, words(42)...)}, {122, words(1, 0)}, {123, words(1, 0)},
		{128, words(10)}, {129, words(1, 109<<16, 1<<16|83, 0, 42)},
	}
	check := make([]byte, 360)
	copy(check[16:], words(1))
	copy(check[356:], words(500))
	parts := [][]byte{bytes.Repeat(words(2, 1), 500), check}
	for _, v := range valid {
		parts = append(parts, action(v.code, 500, v.data))
	}
	foreignSlot := action(102, 500, valid[7].data)
	foreignSlot[9] = 3 // header declares two players
	parts = append(parts, foreignSlot, action(254, 500, nil),
		action(120, 500, words(1, x, y, 0, 0, 42)),
		action(129, 500, words(1, 109<<16, 1<<16|83, 42)),
		words(6, 500, 4, 1, 1, 1, 0xb159a4ce, 0x437bdb05))
	b := fixtureWithSave(t, 188329, 0x44e666, 1, parts...)
	r, err := Parse(bytes.NewReader(b))
	if err != nil || !SupportsStream(188329, 0x44e666) || r.SaveVersion != 68.9 ||
		!r.Postgame || r.ClockChecks != 1 || len(r.Timeline) != len(valid)+4 || len(r.Gaps) != 5 {
		t.Fatalf("unexpected result %+v, %v", r, err)
	}
	for i, v := range valid {
		if r.Timeline[i].Kind != wireNames[v.code] || r.Timeline[i].Slot != 2 {
			t.Errorf("wrong command at index %d", i)
		}
	}
	checkRawLog(t, b, holdout{header: r.HeaderBytes, clock: 500, syncs: 500, packets: len(valid) + 4, builds: 1, unknown: 4}, r)
}

// Optional local cross-check on a complete recording. No private fixture
// identifiers, player data or expected match statistics are embedded here.
func TestLocalBuild188329(t *testing.T) {
	path := os.Getenv("AOE2_NEW_RECORDING")
	if path == "" {
		t.Skip("set AOE2_NEW_RECORDING to a complete build 188329 recording")
	}
	f, err := os.Open(path)
	if err != nil {
		t.Fatal("cannot open local recording")
	}
	defer f.Close()
	b, err := io.ReadAll(io.LimitReader(f, maxFile+1))
	if err != nil {
		t.Fatal("cannot read local recording")
	}
	r, err := Parse(bytes.NewReader(b))
	if err != nil || r.Build != 188329 || r.SaveCode != 0x44e666 || r.LogVersion != 5 ||
		!r.Postgame || r.ClockChecks == 0 || r.ClockChecks != r.Syncs/500 || len(r.Timeline) == 0 {
		t.Fatal("expected a complete supported log with checkpoints and actions")
	}
	tc := holdout{header: int(u32(b)), clock: r.ClockMS, syncs: r.Syncs, packets: len(r.Timeline), unknown: len(r.Gaps) - 1}
	known := 0
	for _, c := range r.Timeline {
		if c.Kind == "unknown" {
			continue
		}
		if c.Slot == 0 || uint32(c.Slot) > r.Players {
			t.Fatal("unexpected issuing slot")
		}
		known++
		if c.Kind == "build" {
			tc.builds++
		}
	}
	if known == 0 {
		t.Fatal("no recognized commands")
	}
	checkRawLog(t, b, tc, r)
}
