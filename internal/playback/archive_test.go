package playback

import (
	"bytes"
	"compress/zlib"
	"crypto/sha256"
	"encoding/binary"
	"encoding/hex"
	"errors"
	"io"
	"math"
	"math/rand/v2"
	"os"
	"reflect"
	"slices"
	"strings"
	"sync"
	"testing"
)

const archiveTestSHA = "ea027082719b3775857753e519dd6a09dc43e62559c48bfc78405aaa556ee67e"

// Produced independently with Python struct, zlib and hashlib. The second
// frame copies the first frame's one foundation. Keep this v1 input stable.
func TestArchiveV1Compatibility(t *testing.T) {
	const wire = "534147454f425331000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f01000100020000000e02" +
		"789c4b6160606004e26420fe0f046e0c6060cfc0d060c7c4c4900d9506e206903800ce8d06f9" +
		"640000006b000000260000002f000000024773f16adb8617ede6d5053254001c79822b97eea2ba789968662218fd14ac" +
		"eb78cffc82d601e21a6f77e109d362b908a4765f776d8a589e59a83f0cf9991e"
	data, err := hex.DecodeString(wire)
	if err != nil {
		t.Fatal(err)
	}
	a := readTestArchive(t, data)
	want := Entity{ID: 99, MasterID: -1, RefMasterID: 70, X: 0.5, Y: 0.25, OwnerID: 2, Model: "BuildingEntity"}
	info := a.Info()
	if info.Width != 1 || info.Height != 1 || info.Terrain[0] != 14 || info.Elevation[0] != 2 || info.Frames != 2 {
		t.Fatal(info)
	}
	for w, ms := range []int64{100, 107} {
		f, ok, err := a.At(ms)
		if err != nil || !ok || f.Window != w || f.AtMS != ms || len(f.Entities) != 1 || f.Entities[0] != want {
			t.Fatalf("v1 frame %d: %+v, %v", w, f, err)
		}
	}
}

func archiveTimeline(n int) *Timeline {
	t := &Timeline{
		info: Info{Width: 2, Height: 1, Terrain: []uint16{0, 255}, Elevation: []uint16{2, 7}, Frames: n},
		objects: []Entity{
			{ID: 10, Model: "BuildingEntity", OwnerID: 8, MasterID: -1, RefMasterID: math.MinInt32, Y: 0.5},
			{ID: 7, Model: "Entity", MasterID: 66, State: 3, X: 1.5},
			{ID: 20, Model: "CombatEntity", OwnerID: 2, MasterID: 12, State: 2, X: 0.25},
			{ID: 20, Model: "CombatEntity", OwnerID: 1, MasterID: 12, State: 2, X: 1.125},
		},
	}
	// Unchanged runs, reordering, disappearance, return, and changed data
	// under a stable entity ID. All orders refer to Timeline.objects.
	orders := [][]uint32{{0, 1, 2}, {0, 1, 3}, {3, 0, 1}, {3}, {2, 0}}
	for i := range n {
		t.clock = append(t.clock, 4946+int64(i*1000+i%7))
		t.windows = append(t.windows, orders[i%len(orders)])
	}
	t.info.FirstMS, t.info.LastMS = t.clock[0], t.clock[n-1]
	return t
}

func encodeTestArchive(t *testing.T, tl *Timeline) []byte {
	t.Helper()
	var buf bytes.Buffer
	if err := tl.WriteArchive(&buf, strings.ToUpper(archiveTestSHA)); err != nil {
		t.Fatal(err)
	}
	return buf.Bytes()
}

func readTestArchive(t *testing.T, data []byte) *Archive {
	t.Helper()
	a, err := ReadArchive(bytes.NewReader(data), int64(len(data)))
	if err != nil {
		t.Fatal(err)
	}
	return a
}

func compareArchiveAt(t *testing.T, tl *Timeline, a *Archive, ms int64) {
	t.Helper()
	want, exists := tl.At(ms)
	f, ok, err := a.At(ms)
	if err != nil || ok != exists || f.AtMS > ms && ok || f.Window != want.Window ||
		f.AtMS != want.AtMS || !slices.Equal(f.Entities, want.Entities) {
		t.Errorf("query %d: want window %d at %d (%d entities, %t), got %d at %d (%d, %t), err=%v",
			ms, want.Window, want.AtMS, len(want.Entities), exists, f.Window, f.AtMS, len(f.Entities), ok, err)
	}
}

func TestArchiveSeek(t *testing.T) {
	for _, n := range []int{1, archiveWindows, archiveWindows*2 + 1} {
		tl := archiveTimeline(n)
		data := encodeTestArchive(t, tl)
		a := readTestArchive(t, data)
		if a.SourceSHA256() != archiveTestSHA || !reflect.DeepEqual(a.Info(), tl.Info()) {
			t.Fatal("metadata mismatch")
		}
		info := a.Info()
		info.Terrain[0], info.Elevation[1] = 1, 3
		if !reflect.DeepEqual(a.Info(), tl.Info()) {
			t.Fatal("mutable map")
		}
		for _, ms := range tl.clock {
			compareArchiveAt(t, tl, a, ms-1)
			compareArchiveAt(t, tl, a, ms)
		}
		for i := len(tl.clock) - 1; i >= 0; i-- {
			compareArchiveAt(t, tl, a, tl.clock[i]+1)
		}
		for _, i := range rand.New(rand.NewPCG(42, 7)).Perm(n) {
			compareArchiveAt(t, tl, a, tl.clock[i])
		}
		compareArchiveAt(t, tl, a, math.MinInt64)
		compareArchiveAt(t, tl, a, math.MaxInt64)
	}
}

func TestArchiveConcurrent(t *testing.T) {
	tl := archiveTimeline(archiveWindows*3 + 4)
	a := readTestArchive(t, encodeTestArchive(t, tl))
	var wg sync.WaitGroup
	for k := range 8 {
		wg.Go(func() {
			for i := range 25 {
				ms := tl.clock[(i*19+k)%len(tl.clock)]
				f, ok, err := a.At(ms)
				if err != nil || !ok {
					t.Errorf("query failed at %d: %v", ms, err)
					return
				}
				f.Entities[0].X = 500
				compareArchiveAt(t, tl, a, ms)
			}
		})
	}
	wg.Wait()
}

type archiveMeter struct {
	*bytes.Reader
	total int
}

func (r *archiveMeter) ReadAt(p []byte, offset int64) (int, error) {
	n, err := r.Reader.ReadAt(p, offset)
	r.total += n
	return n, err
}

func TestArchiveLazyReadAndDamage(t *testing.T) {
	tl := archiveTimeline(2*archiveWindows + 1)
	data := encodeTestArchive(t, tl)
	pos := readTestArchive(t, data).offsets[1]
	data[pos] ^= 1
	meter := &archiveMeter{Reader: bytes.NewReader(data)}
	a, err := ReadArchive(meter, int64(len(data)))
	if err != nil {
		t.Fatal(err)
	}
	meta := len(data)
	for _, e := range a.index {
		meta -= int(e.Packed)
	}
	compareArchiveAt(t, tl, a, tl.clock[0]-1)
	if meter.total != meta {
		t.Fatal("read a payload before the first in-range query")
	}
	compareArchiveAt(t, tl, a, tl.info.LastMS)
	compareArchiveAt(t, tl, a, tl.info.LastMS+1)
	if meter.total != meta+int(a.index[2].Packed) {
		t.Fatal("did not reuse the independently decoded last block")
	}
	if _, ok, err := a.At(tl.clock[archiveWindows]); err == nil || ok {
		t.Fatal("corrupt payload accepted")
	}
	compareArchiveAt(t, tl, a, tl.clock[archiveWindows]-1)
}

func TestArchiveInvalidMetadata(t *testing.T) {
	data := encodeTestArchive(t, archiveTimeline(archiveWindows+1))
	for _, size := range []int64{-1, 0, 48, int64(len(data) - 1), int64(len(data) + 1), math.MaxInt64} {
		if _, err := ReadArchive(bytes.NewReader(data), size); err == nil {
			t.Errorf("accepted invalid size %d", size)
		}
	}
	start := int(readTestArchive(t, data).offsets[0])
	end := len(data) - sha256.Size
	index := end - 2*binary.Size(archiveEntry{})
	for _, pos := range []int{0, 17, 48, index, end} {
		bad := bytes.Clone(data)
		bad[pos] ^= 4
		if _, err := ReadArchive(bytes.NewReader(bad), int64(len(bad))); err == nil {
			t.Errorf("accepted damaged metadata at byte %d", pos)
		}
	}
	for _, tc := range []struct {
		pos   int
		value uint32
	}{
		{40, 0}, {44, 1_000_001}, {index + 4, 0}, {index + 8, 0}, {index + 8, archiveMaxPacked + 1},
		{index + 12, 0}, {index + 12, archiveMaxRaw + 1}, {index + 48, 0}, {index + 48 + 8, 1},
	} {
		bad := bytes.Clone(data)
		binary.LittleEndian.PutUint32(bad[tc.pos:], tc.value)
		// An intact checksum cannot substitute for structural validation.
		hash := sha256.Sum256(append(slices.Clone(bad[:start]), bad[index:end]...))
		copy(bad[end:], hash[:])
		if _, err := ReadArchive(bytes.NewReader(bad), int64(len(bad))); err == nil {
			t.Errorf("accepted invalid metadata at byte %d", tc.pos)
		}
	}
}

func TestArchiveInvalidBlock(t *testing.T) {
	tl := archiveTimeline(2)
	raw, err := tl.encodeBlock(0, 2)
	if err != nil {
		t.Fatal(err)
	}
	// The second frame starts with a run of two, then one changed literal.
	second := 8 + 3*archiveLiteral
	if len(raw) != second+8+8+archiveLiteral || binary.LittleEndian.Uint32(raw[second+8:]) != archiveCopy|2 {
		t.Fatal("expected a delta after the independent keyframe")
	}
	entry := archiveEntry{First: uint32(tl.clock[0]), Last: uint32(tl.clock[1])}
	for _, tc := range []struct {
		field string
		pos   int
		value uint32
	}{
		{"first time", 0, 0}, {"empty frame", 4, 0}, {"huge count", 4, math.MaxUint32},
		{"copy in first frame", 8, archiveCopy | 1}, {"duplicate id", 8 + archiveLiteral, 10},
		{"NaN", 8 + 12, math.Float32bits(float32(math.NaN()))}, {"out of bounds", 8 + 16, math.Float32bits(1)},
		{"bad model", 8 + 20, 0xff00}, {"bad owner", 8 + 20, 9}, {"bad state", 8 + 20, 0x40000},
		{"clock mismatch", second, 4946}, {"empty run", second + 8, archiveCopy},
		{"long run", second + 8, math.MaxUint32}, {"bad position", second + 12, math.MaxUint32},
		{"duplicate copied ID", second + 16, 10},
	} {
		bad := bytes.Clone(raw)
		binary.LittleEndian.PutUint32(bad[tc.pos:], tc.value)
		if _, err := decodeArchiveBlock(bad, tl.info, entry, 2); err == nil {
			t.Errorf("accepted %s", tc.field)
		}
	}
	for _, bad := range [][]byte{raw[:7], raw[:second+9], raw[:len(raw)-1], append(raw, 0)} {
		if _, err := decodeArchiveBlock(bad, tl.info, entry, 2); err == nil {
			t.Errorf("accepted %d-byte block", len(bad))
		}
	}
}

func TestArchiveZlibBoundaries(t *testing.T) {
	tl := archiveTimeline(1)
	data := encodeTestArchive(t, tl)
	a := readTestArchive(t, data)
	start, entry := a.offsets[0], a.index[0]
	packed := data[start : start+int64(entry.Packed)]
	var extra bytes.Buffer
	z := zlib.NewWriter(&extra)
	if err := z.Close(); err != nil {
		t.Fatal(err)
	}
	for _, tc := range []struct {
		stream []byte
		raw    uint32
	}{
		{packed[:len(packed)-1], entry.Raw}, {append(bytes.Clone(packed), extra.Bytes()...), entry.Raw},
		{packed, entry.Raw - 1}, {packed, entry.Raw + 1}, {[]byte("not zlib"), entry.Raw},
	} {
		a.reader, a.offsets[0] = bytes.NewReader(tc.stream), 0
		a.index[0].Packed, a.index[0].Raw = uint32(len(tc.stream)), tc.raw
		a.index[0].Digest = sha256.Sum256(tc.stream)
		if _, ok, err := a.At(tl.clock[0]); err == nil || ok {
			t.Error("accepted invalid compressed length or stream")
		}
	}
}

type archiveShortWriter struct{}

func (archiveShortWriter) Write(p []byte) (int, error) { return len(p) - 1, nil }

func TestArchiveWriteErrors(t *testing.T) {
	tl := archiveTimeline(2)
	for _, source := range []string{"", "aa", strings.Repeat("z", 64), strings.Repeat("a", 65)} {
		if err := tl.WriteArchive(io.Discard, source); err == nil {
			t.Error("accepted bad source hash")
		}
	}
	if err := tl.WriteArchive(archiveShortWriter{}, archiveTestSHA); !errors.Is(err, io.ErrShortWrite) {
		t.Errorf("short write: %v", err)
	}
	tl.clock[1] = tl.clock[0]
	if err := tl.WriteArchive(io.Discard, archiveTestSHA); err == nil {
		t.Error("accepted non-increasing times")
	}
}

func TestArchiveKotD4(t *testing.T) {
	dir := os.Getenv("AOE_PLAYBACK_KOTD4")
	if dir == "" {
		t.Skip("set AOE_PLAYBACK_KOTD4 to the SAGE KotD4-GF S01G1 export")
	}
	tl, err := Open(dir)
	if err != nil {
		t.Fatal(err)
	}
	data := encodeTestArchive(t, tl)
	a := readTestArchive(t, data)
	if a.Info().Frames != 1893 || !reflect.DeepEqual(a.Info(), tl.Info()) {
		t.Fatal("unexpected KotD4 archive")
	}
	var observations int
	for i, ms := range tl.clock {
		compareArchiveAt(t, tl, a, ms)
		observations += len(tl.windows[i])
	}
	t.Logf("%d frames, %d observed entities, %d blocks, %d archive bytes", len(tl.clock), observations, len(a.index), len(data))
}
