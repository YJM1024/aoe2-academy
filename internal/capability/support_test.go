package capability_test

import (
	"bytes"
	"compress/flate"
	"encoding/binary"
	"encoding/json"
	"errors"
	"reflect"
	"slices"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/capability"
	"github.com/YJM1024/aoe2-academy/internal/recording"
)

func track(t testing.TB, r capability.Report, name string) capability.Track {
	t.Helper()
	for _, tr := range r.Tracks {
		if tr.Name == name {
			return tr
		}
	}
	t.Fatalf("no entry for %s", name)
	return capability.Track{}
}

func stored(t testing.TB, r capability.Report) capability.Report {
	t.Helper()
	p, err := json.Marshal(r)
	if err != nil {
		t.Fatal("cannot encode capabilities")
	}
	var out capability.Report
	if json.Unmarshal(p, &out) != nil {
		t.Fatal("cannot restore capabilities")
	}
	return out
}

func verifyReadOnly(t testing.TB, r capability.Report) {
	t.Helper()
	got, err := capability.Match(stored(t, r), r.Key)
	if err != nil || !reflect.DeepEqual(got, r) || !r.Readable || r.Replayable || r.Resumable {
		t.Fatal("expected a persisted, read-only capability report")
	}
	for _, tr := range r.Tracks {
		if tr.Replayable || tr.Resumable || tr.Source == "" || tr.Provider == "" || tr.Precision == "" ||
			(!tr.Readable && (len(tr.Gaps) == 0 || len(tr.Reasons) == 0)) {
			t.Fatalf("unsafe or unexplained track %s", tr.Name)
		}
	}
}

func words(v ...uint32) []byte {
	var out []byte
	for _, n := range v {
		out = binary.LittleEndian.AppendUint32(out, n)
	}
	return out
}

// Minimal DE envelopes exercise the ordinary parser, including its exact
// version and packet-framing checks. No capabilities are injected.
func envelope(t *testing.T, build, save uint32, parts ...[]byte) []byte {
	t.Helper()
	h := make([]byte, 118)
	copy(h, "VER 9.4")
	copy(h[8:], words(0xbf800000, save, build))
	copy(h[100:], words(2))
	for _, i := range []int{80, 84, 113} {
		copy(h[i:], words(0x25fa3))
	}
	var z bytes.Buffer
	w, err := flate.NewWriter(&z, flate.BestSpeed)
	if err != nil {
		t.Fatal(err)
	}
	if _, err = w.Write(h); err != nil || w.Close() != nil {
		t.Fatal("cannot encode header")
	}
	out := append(words(uint32(8+z.Len()), 0), z.Bytes()...)
	out = append(out, words(5, 500, 1, 1, 2, 0, 0, 0)...)
	return append(out, bytes.Join(parts, nil)...)
}

func parse(t *testing.T, input []byte) capability.Report {
	t.Helper()
	rec, err := recording.Parse(bytes.NewReader(input))
	if err != nil {
		t.Fatal(err)
	}
	r := capability.FromRecording(rec)
	verifyReadOnly(t, r)
	return r
}

func TestRecordingGapsAndPrecision(t *testing.T) {
	// Three orders at the same time with an unknown packet between two
	// recognizable commands. The later unknown operation ends framing.
	move := func(at uint32) []byte {
		return words(1, 24, 3|2<<8|20<<16, 0, 0, 0, 0xffff, 0, at)
	}
	unknown := words(1, 4, 255|2<<8, 37)
	data := envelope(t, 188329, 0x44e666, words(2, 37), move(37), unknown, move(37),
		words(2, 13), move(50), words(2, 60), move(110), words(9898, 2, 100))
	r := parse(t, data)
	clock := track(t, r, "stream_clock_ms")
	if r.PostgameClockVerified || clock.MinIntervalMS != 13 || clock.MaxIntervalMS != 60 ||
		clock.LastMS != 110 || len(clock.Gaps) != 1 || clock.Gaps[0].LastMS != -1 {
		t.Fatal("lost prefix clock or unknown suffix")
	}
	if track(t, r, "command_packets").Samples != 5 || track(t, r, "position").Readable {
		t.Fatal("packet count or command-target isolation failed")
	}
	for _, name := range []string{"commands", "command_target"} {
		tr := track(t, r, name)
		if tr.Samples != 4 || tr.MinIntervalMS != 13 || tr.MaxIntervalMS != 60 ||
			!slices.Equal(tr.Segments, []capability.Segment{
				{FirstMS: 37, LastMS: 37, Samples: 1}, {FirstMS: 37, LastMS: 110, Samples: 3}}) {
			t.Fatalf("wrong actual points on %s", name)
		}
		if len(tr.Gaps) != 2 || tr.Gaps[0].Row != 2 || tr.Gaps[0].FirstMS != 37 || tr.Gaps[0].LastMS != 37 ||
			!bytes.Equal(data[tr.Gaps[0].ByteStart:tr.Gaps[0].ByteEnd], unknown) ||
			tr.Gaps[1].FirstMS != 110 || tr.Gaps[1].LastMS != -1 || tr.Gaps[1].ByteEnd != len(data) {
			t.Fatalf("lost unknown packet or tail location on %s", name)
		}
	}
	prefix := parse(t, envelope(t, 188329, 0x44e666, words(2, 37), unknown))
	if track(t, prefix, "commands").Readable || track(t, prefix, "command_target").Readable ||
		track(t, prefix, "stream_clock_ms").Gaps[0].Code != "eof_without_postgame" {
		t.Fatal("unknown-only prefix reported as understood")
	}
	bad, err := recording.Parse(bytes.NewReader(data[:len(data)-13]))
	if err == nil || capability.FromRecording(bad).Readable {
		t.Fatal("truncated packet became readable")
	}
}

func TestNeighborAndUnknownCombinations(t *testing.T) {
	for _, pair := range [][2]uint32{{188329, 0x44e665}, {188329, 0x44e667}, {188330, 0x44e666}, {999999, 0x429999}} {
		r := parse(t, envelope(t, pair[0], pair[1], words(2, 42)))
		for _, tr := range r.Tracks {
			if tr.Readable != (tr.Name == "de_header") {
				t.Fatalf("unexpected track on unverified combination: %s", tr.Name)
			}
		}
		if track(t, r, "stream_clock_ms").Gaps[0].Code != "unverified_build_or_save" {
			t.Fatal("missing version downgrade")
		}
	}
}

func TestExactQueryAndIntegrity(t *testing.T) {
	data := envelope(t, 188329, 0x44e666, words(2, 42))
	r := parse(t, data)
	rec, err := recording.Parse(bytes.NewReader(data))
	if err != nil {
		t.Fatal(err)
	}
	rec.Capabilities = append(rec.Capabilities, "test_provider")
	if capability.FromRecording(rec).Readable {
		t.Fatal("unrecognized capability declaration admitted")
	}
	for _, change := range []func(*capability.Key){
		func(k *capability.Key) { k.Build++ },
		func(k *capability.Key) { k.SaveCode++ },
		func(k *capability.Key) { k.Rules = "standard" },
		func(k *capability.Key) { k.Mod = "standard" },
		func(k *capability.Key) { k.Mode = "1v1" },
		func(k *capability.Key) { k.View = "player" },
		func(k *capability.Key) { k.Source = "sage" },
		func(k *capability.Key) { k.Platform = "pc" },
		func(k *capability.Key) { k.Format = "sage" },
		func(k *capability.Key) { k.Protocol = "" },
	} {
		key := r.Key
		change(&key)
		got, err := capability.Match(r, key)
		if !errors.Is(err, capability.ErrMismatch) || !reflect.DeepEqual(got, capability.Report{}) {
			t.Fatal("mismatched selector disclosed results")
		}
	}
	for _, change := range []func(*capability.Report){
		func(r *capability.Report) { r.Key.Source = "fake" },
		func(r *capability.Report) { r.Key.View = "player" },
		func(r *capability.Report) { r.Key.Rules = "standard" },
		func(r *capability.Report) { r.Replayable = true },
		func(r *capability.Report) { r.Resumable = true },
		func(r *capability.Report) { r.Tracks[0].Provider = "mock" },
		func(r *capability.Report) { r.Tracks[0].Source = "stub" },
		func(r *capability.Report) { r.Tracks[1].Replayable = true },
		func(r *capability.Report) { r.Tracks[1].Resumable = true },
		func(r *capability.Report) { r.Tracks[1].Segments = nil },
		func(r *capability.Report) { r.Tracks = append(r.Tracks, r.Tracks[0]) },
		func(r *capability.Report) { r.Tracks = r.Tracks[:1] },
	} {
		modified := stored(t, r)
		change(&modified)
		got, err := capability.Match(modified, modified.Key)
		if !errors.Is(err, capability.ErrUntrusted) || !reflect.DeepEqual(got, capability.Report{}) {
			t.Fatal("untrusted declaration reached support table")
		}
	}
}
