package replaypack

import (
	"bytes"
	"compress/zlib"
	"context"
	"encoding/binary"
	"encoding/json"
	"errors"
	"io"
	"math"
	"reflect"
	"slices"
	"testing"
	"time"

	"github.com/YJM1024/aoe2-academy/internal/observation"
	"github.com/YJM1024/aoe2-academy/internal/playback"
	"github.com/YJM1024/aoe2-academy/internal/statefeed"
)

// Small protocol vectors only. Corpus coverage uses untouched input tables
// through Build in TestRealPackage and the existing v1 writer separately.
func vector(t *testing.T) ([]byte, Manifest, []statefeed.Frame) {
	t.Helper()
	h := statefeed.Header{Digest: checksum([]byte("protocol example")), Map: playback.Info{Width: 1, Height: 1, Terrain: []uint16{1}, Elevation: []uint16{0}, Frames: 19, FirstMS: 100, LastMS: 1900}}
	h.Report.Format = originSage
	h.Report.Tracks = map[string]observation.Track{}
	for name, source := range trackSources {
		samples := map[string]int64{"terrain": 1, "world": 19, "entities": 17, "commands": 40, "fow_mask": 19, "position": 17, "action": 17, "action_start": 17, "interruption": 17}[name]
		tr := observation.Track{Source: source, Precision: "test", FirstMS: -1, LastMS: -1}
		if name == "terrain" {
			tr.Samples = samples
		} else if samples > 0 {
			tr.AddSamples(100, samples-1, false)
			tr.Add(1900, false)
		}
		h.Report.Tracks[name] = tr
	}
	event := func(at int64, row int) statefeed.Event {
		return statefeed.Event{AtMS: at, Row: row, Source: "commands", Kind: "order", Record: observation.Record{Manifest: h.Digest, Source: "commands", AtMS: at, Row: row, Values: map[string]any{"missing": nil, "empty": []any{}, "list": []any{nil, 1, false, uint32(0), float32(0), "x"}}}}
	}
	frames := make([]statefeed.Frame, 0, 20)
	for i := 0; i < 19; i++ {
		ms := int64((i + 1) * 100)
		e := statefeed.Entity{ID: -4, Generation: 1, Row: i*3 + 1, OwnerID: 2, X: new(math.Float32frombits(1 << 31)), Y: new(float32(0)), LastSeen: []*uint32{nil, new(uint32(0))}, Action: &statefeed.Action{Type: new(0), StartTime: new(float32(2.5)), Interrupted: new(false)}}
		f := statefeed.Frame{Window: i, AtMS: ms, Entities: []statefeed.Entity{e}, Events: []statefeed.Event{event(ms-20, 2*i+1), event(ms, 2*i+2)}, Fog: []statefeed.Fog{{AtMS: ms, Row: i + 1, Mask: 3}}}
		if i == 4 {
			f.Entities = nil
		}
		if i == 5 {
			f.Entities = []statefeed.Entity{}
		}
		if i >= 6 {
			f.Entities[0].Generation = 2
		}
		if i == 8 {
			f.Events = append(f.Events, event(ms, 1024))
		}
		frames = append(frames, f)
	}
	frames = append(frames, statefeed.Frame{Window: -1, AtMS: 1910, Events: []statefeed.Event{event(1910, 2000)}})
	var buf bytes.Buffer
	m, err := writePackage(t.Context(), originSage, &buf, func(begin func(statefeed.Header) error, emit func(statefeed.Frame) error) error {
		if err := begin(h); err != nil {
			return err
		}
		for _, f := range frames {
			if err := emit(f); err != nil {
				return err
			}
		}
		return nil
	})
	if err != nil {
		t.Fatal(err)
	}
	return buf.Bytes(), m, frames
}

func TestPackageRoundTrip(t *testing.T) {
	p, m, frames := vector(t)
	ctx := t.Context()
	r, err := Open(ctx, bytes.NewReader(p), int64(len(p)))
	if err != nil || !reflect.DeepEqual(r.Manifest(), m) || m.Size != m.IndexBytes+m.PackedBytes+48 {
		t.Fatal("directory", err)
	}
	if err := r.Verify(ctx); err != nil {
		t.Fatal(err)
	}
	count := 0
	if err := r.Read(ctx, 0, m.LastMS, func(f statefeed.Frame) error {
		if field := statefeed.FirstDifference(frames[count], f); field != "" {
			t.Fatal("wrong frame", count, field)
		}
		count++
		return nil
	}); err != nil || count != len(frames) {
		t.Fatal("stream", err, count)
	}
	for _, ms := range []int64{0, 80, 99, 100, 101, 899, 900, 901, 800, 799, 801, 1900, 1910, 880, 1700, 400, 1500} {
		f, err := r.Seek(ctx, ms)
		if err != nil {
			t.Fatal(err)
		}
		win := min(18, int(ms/100)-1)
		if f.Window != win || f.AtMS > ms {
			t.Fatal("future or wrong state", ms, f.Window)
		}
		if win >= 0 {
			expected := frames[win]
			expected.Events = nil
			actual := f
			actual.Events = nil
			if field := statefeed.FirstDifference(expected, actual); field != "" {
				t.Fatal("wrong restored field", field)
			}
		}
		for _, e := range f.Events {
			if e.AtMS != ms {
				t.Fatal("wrong event time")
			}
		}
	}
	a, _ := r.Seek(ctx, 900)
	*a.Entities[0].Action.Type = 99
	a.Events[0].Record.Values["list"].([]any)[0] = "corrupt"
	a.Fog[0].Mask = 0
	b, _ := r.Seek(ctx, 900)
	if *b.Entities[0].Action.Type != 0 || b.Events[0].Record.Values["list"].([]any)[0] != nil || b.Fog[0].Mask != 3 {
		t.Fatal("cache aliases caller")
	}
	if v, err := r.PrevEvent(ctx, 901); err != nil || v.Row != 1024 {
		t.Fatal("same tick", err)
	}
	if _, e := r.PrevEvent(ctx, 80); e != io.EOF {
		t.Fatal("before first")
	}
	if err := r.Events(ctx, 880, 900, func(e statefeed.Event) error { return io.ErrClosedPipe }); err != io.ErrClosedPipe {
		t.Fatal("callback error lost")
	}
	var tail []statefeed.Frame
	if err := r.Read(ctx, 780, 880, func(f statefeed.Frame) error { tail = append(tail, f); return nil }); err != nil || len(tail) != 2 || tail[1].Window != -1 || tail[1].Events[0].AtMS != 880 {
		t.Fatal("partial interval", err)
	}
	if _, err = r.Seek(ctx, m.LastMS+1); !errors.Is(err, ErrRange) {
		t.Fatal("range")
	}
	if err = r.Read(ctx, 1, 0, func(statefeed.Frame) error { return nil }); !errors.Is(err, ErrRange) {
		t.Fatal("reversed range")
	}
	if err = r.Prefetch(ctx, 100); err != nil {
		t.Fatal(err)
	}
	before := r.Stats()
	if _, err = r.Seek(ctx, 100); err != nil || r.Stats().Hits <= before.Hits {
		t.Fatal("prefetch cache miss")
	}
}

func reseal(t *testing.T, p []byte, m Manifest, change func(*directory)) []byte {
	t.Helper()
	var d directory
	start := 8 + m.PackedBytes
	if err := json.Unmarshal(p[start:len(p)-40], &d); err != nil {
		t.Fatal(err)
	}
	change(&d)
	index, err := json.Marshal(d)
	if err != nil {
		t.Fatal(err)
	}
	n := binary.LittleEndian.AppendUint64(nil, uint64(len(index)))
	out := append(bytes.Clone(p[:start]), index...)
	out = append(out, n...)
	return append(out, rootSum(index, n)...)
}

func TestPackageCorruption(t *testing.T) {
	ctx := t.Context()
	p, m, _ := vector(t)
	reject := func(data []byte) {
		t.Helper()
		if _, err := Open(ctx, bytes.NewReader(data), int64(len(data))); !errors.Is(err, ErrInvalid) {
			t.Fatal("directory accepted", err)
		}
	}
	reject(nil)
	reject(p[:len(p)-1])
	reject(append(bytes.Clone(p), 0))
	for _, off := range []int{0, 7, len(p) - 1, len(p) - 42, len(p) - 40} {
		q := bytes.Clone(p)
		q[off] ^= 1
		reject(q)
	}
	for _, edit := range []func(*directory){
		func(d *directory) { d.Blocks[1].Offset-- },
		func(d *directory) { d.Blocks[0].RawBytes = maxRaw + 1 },
		func(d *directory) { d.Blocks[1].FirstMS = d.Blocks[0].LastMS },
		func(d *directory) { d.Blocks[1], d.Blocks[2] = d.Blocks[2], d.Blocks[1] },
		func(d *directory) { d.Header.Map.Width = math.MaxInt },
		func(d *directory) { d.View = "player" },
		func(d *directory) { delete(d.Header.Report.Tracks, "commands") },
		func(d *directory) { d.Header.Report.Format = originLegacy },
		func(d *directory) { d.Origin = originLegacy },
	} {
		reject(reseal(t, p, m, edit))
	}
	b := m.Blocks[1]
	q := bytes.Clone(p)
	q[b.Offset] ^= 1
	r, err := Open(ctx, bytes.NewReader(q), m.Size)
	if err != nil {
		t.Fatal(err)
	}
	var bad *BlockError
	if err := r.Verify(ctx); !errors.As(err, &bad) || bad.ID != b.ID || bad.FirstMS != m.Blocks[b.ID-1].LastMS+1 || bad.LastMS != b.LastMS {
		t.Fatal("missing location", err)
	}
	if err := r.Events(ctx, 880, 880, func(statefeed.Event) error { t.Fatal("leaked corrupt event"); return nil }); !errors.As(err, &bad) || bad.FirstMS > 880 || bad.LastMS < 880 {
		t.Fatal("bad inter-window damage range", err)
	}
	if _, err := r.Seek(ctx, b.FirstMS); !errors.Is(err, ErrInvalid) {
		t.Fatal("silent fallback")
	}
	if _, err := r.Seek(ctx, m.Blocks[2].FirstMS); err != nil {
		t.Fatal("next intact block", err)
	}
	// A valid checksum cannot make an out-of-range copy reference valid.
	first := m.Blocks[0]
	z, err := zlib.NewReader(bytes.NewReader(p[first.Offset : first.Offset+first.PackedBytes]))
	if err != nil {
		t.Fatal(err)
	}
	raw, err := io.ReadAll(z)
	if err != nil {
		t.Fatal(err)
	}
	z.Close()
	d := decoder{p: raw}
	v := d.frame(nil, -1, 0, r.header, false)
	if d.bad || len(v.refs) != 1 {
		t.Fatal("unexpected reference")
	}
	offset := len(raw) - len(d.p) - len(v.refs[0].data) - 4
	binary.LittleEndian.PutUint32(raw[offset:], 0)
	var patch bytes.Buffer
	zw := zlib.NewWriter(&patch)
	if _, err := zw.Write(raw); err != nil {
		t.Fatal(err)
	}
	if err := zw.Close(); err != nil {
		t.Fatal(err)
	}
	delta := int64(patch.Len()) - first.PackedBytes
	mutated := append(bytes.Clone(p[:first.Offset]), patch.Bytes()...)
	mutated = append(mutated, p[first.Offset+first.PackedBytes:]...)
	changed := m
	changed.PackedBytes += delta
	mutated = reseal(t, mutated, changed, func(d *directory) {
		d.Blocks[0].SHA256 = checksum(patch.Bytes())
		d.Blocks[0].PackedBytes += delta
		for i := 1; i < len(d.Blocks); i++ {
			d.Blocks[i].Offset += delta
		}
	})
	forged, err := Open(ctx, bytes.NewReader(mutated), int64(len(mutated)))
	if err != nil {
		t.Fatal("mutation did not reach payload", err)
	}
	if err = forged.Verify(ctx); !errors.As(err, &bad) || bad.ID != 0 || bad.FirstMS != 0 {
		t.Fatal("copy from nonexistent frame accepted", err)
	}
	q = reseal(t, p, m, func(d *directory) {
		v := d.Header.Report.Tracks["commands"]
		v.Samples++
		v.Segments[0].Samples++
		d.Header.Report.Tracks["commands"] = v
	})
	r, err = Open(ctx, bytes.NewReader(q), int64(len(q)))
	if err != nil || !errors.Is(r.Verify(ctx), ErrInvalid) {
		t.Fatal("false track count accepted", err)
	}
	q = reseal(t, p, m, func(d *directory) { d.Blocks[0].RawBytes-- })
	r, err = Open(ctx, bytes.NewReader(q), int64(len(q)))
	if err != nil || !errors.Is(r.Verify(ctx), ErrInvalid) {
		t.Fatal("overlong compressed data")
	}
}

// Gate only completion of a real ReadAt. Authorization invalidation and
// navigation race the actual parser, checksum and decompression paths.
type gatedRead struct {
	io.ReaderAt
	offset           int64
	started, release chan struct{}
}

func (g gatedRead) ReadAt(p []byte, off int64) (int, error) {
	n, err := g.ReaderAt.ReadAt(p, off)
	if off == g.offset {
		close(g.started)
		<-g.release
	}
	return n, err
}
func lateRead(t *testing.T, source io.ReaderAt, m Manifest) {
	t.Helper()
	ctx := t.Context()
	for mode := 0; mode < 3; mode++ {
		g := gatedRead{source, m.Blocks[1].Offset, make(chan struct{}), make(chan struct{})}
		r, err := Open(ctx, g, m.Size)
		if err != nil {
			t.Fatal(err)
		}
		pending, cancel := context.WithCancel(ctx)
		done := make(chan error, 1)
		go func() { done <- r.Prefetch(pending, m.Blocks[1].FirstMS) }()
		select {
		case <-g.started:
		case <-time.After(15 * time.Second):
			cancel()
			close(g.release)
			t.Fatal("prefetch not running")
		}
		want := ErrStale
		switch mode {
		case 0:
			if _, err := r.Seek(ctx, m.Blocks[2].FirstMS); err != nil {
				t.Fatal(err)
			}
		case 1:
			r.Invalidate()
		case 2:
			cancel()
			want = context.Canceled
		}
		close(g.release)
		err = <-done
		cancel()
		if !errors.Is(err, want) || r.Stats().Discarded != 1 {
			t.Fatal("late completion", err)
		}
		if slices.ContainsFunc(r.cache[:], func(c *chunk) bool { return c != nil && c.id == 1 }) {
			t.Fatal("late prefetch cached")
		}
	}
}
func TestPrefetchSuperseded(t *testing.T) {
	p, m, _ := vector(t)
	lateRead(t, bytes.NewReader(p), m)
}
