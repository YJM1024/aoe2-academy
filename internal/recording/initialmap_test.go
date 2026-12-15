package recording

import (
	"bytes"
	"compress/flate"
	"io"
	"os"
	"slices"
	"testing"
)

// Non-square, asymmetric synthetic terrain. Each tile includes a restore ID
// different from the active terrain and unrelated layer/mask values.
func terrainFixture() []byte {
	b := words(0xdeaddead, 3, 3, 2, 1)
	counts := make([]byte, 512*4)
	copy(counts, words(2, 4))
	b = append(b, counts...)
	b = append(b, 0, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0)
	b = append(b, words(6, 0, 0, 0, 0, 0, 0, 2)...)
	b = append(b, 0, 1)
	for j, id := range []byte{3, 0, 5, 2, 1, 4} {
		b = append(b, id, 255, id, byte(j), 255, 255, 8, 0, 8, 0)
	}
	b = append(b, words(2, 4, 7, 9, 1, 11, 12, 0, 3, 2)...)
	return append(b, make([]byte, 6*8)...)
}

func wrapTerrain(t *testing.T, build, save uint32, data []byte) []byte {
	t.Helper()
	b := fixtureWithSave(t, build, save, 39, words(2, 123))
	n := u32(b)
	var buf bytes.Buffer
	z, err := flate.NewWriter(&buf, flate.BestSpeed)
	if err != nil {
		t.Fatal(err)
	}
	r := flate.NewReader(bytes.NewReader(b[8:n]))
	defer r.Close()
	if _, err := io.Copy(z, r); err != nil {
		t.Fatal(err)
	}
	if _, err := z.Write(data); err != nil {
		t.Fatal(err)
	}
	if err := z.Close(); err != nil {
		t.Fatal(err)
	}
	head := append(words(uint32(buf.Len()+8), 0), buf.Bytes()...)
	return append(head, b[n:]...)
}

func TestInitialTerrain(t *testing.T) {
	grid, err := InitialTerrain(bytes.NewReader(wrapTerrain(t, 188329, 0x44e666, terrainFixture())))
	if err != nil || grid.Width != 3 || grid.Height != 2 ||
		!slices.Equal(grid.Terrain, []uint16{3, 0, 5, 2, 1, 4}) ||
		!slices.Equal(grid.Elevation, []uint16{0, 1, 2, 3, 4, 5}) {
		t.Fatalf("unexpected synthetic terrain %+v, %v", grid, err)
	}
	for _, b := range [][]byte{
		nil, words(1<<30, 0),
		wrapTerrain(t, 188329, 0x44e667, terrainFixture()),
		wrapTerrain(t, 188330, 0x44e666, terrainFixture()),
		wrapTerrain(t, 188329, 0x44e666, nil),
		wrapTerrain(t, 188329, 0x44e666, bytes.Repeat(terrainFixture(), 2)),
	} {
		if v, err := InitialTerrain(bytes.NewReader(b)); v != nil || err == nil {
			t.Fatal("unexpected terrain for unsupported input")
		}
	}
}

func TestInitialMapCorruption(t *testing.T) {
	good := terrainFixture()
	for i := range good {
		if v, err := decodeInitialMap(good[:i]); err == nil || v != nil {
			t.Fatalf("accepted truncated map at %d", i)
		}
	}
	const (
		zoneIDs      = 20 + 512*4
		restrictions = zoneIDs + 12
		flags        = restrictions + 32
		tiles        = flags + 2
		umv          = tiles + 60
	)
	for _, offset := range []int{
		0, 4, 8, 12, 16, 20, zoneIDs, restrictions, flags - 4, flags,
		tiles, tiles + 2, umv, umv + 16, umv + 28, umv + 32, umv + 36,
	} {
		b := bytes.Clone(good)
		copy(b[offset:], words(0xffffffff))
		if v, err := decodeInitialMap(b); err == nil || v != nil {
			t.Fatalf("accepted corruption at %d", offset)
		}
	}
}

// Optional local comparison using a second traversal that skips the zone
// payloads by their declared lengths, then checks each (x,y) independently.
// Never log match identifiers, coordinates, contents or file paths.
func TestLocalInitialTerrain(t *testing.T) {
	path := os.Getenv("AOE2_NEW_RECORDING")
	if path == "" {
		t.Skip("set AOE2_NEW_RECORDING to a local build 188329 recording")
	}
	f, err := os.Open(path)
	if err != nil {
		t.Fatal("cannot open local recording")
	}
	defer f.Close()
	b, err := io.ReadAll(io.LimitReader(f, maxFile+1))
	if err != nil || len(b) > maxFile {
		t.Fatal("cannot read local recording")
	}
	g, err := InitialTerrain(bytes.NewReader(b))
	if err != nil {
		t.Fatal("local terrain rejected")
	}
	r := flate.NewReader(bytes.NewReader(b[8:u32(b)]))
	defer r.Close()
	h, err := io.ReadAll(io.LimitReader(r, maxHeader+1))
	if err != nil {
		t.Fatal("cannot inflate local save")
	}
	start := bytes.Index(h, words(0xdeaddead, 3, uint32(g.Width), uint32(g.Height)))
	if start < 0 {
		t.Fatal("local map dimensions disagree")
	}
	p := start + 20
	for range u32(h[start+16:]) {
		p += 2048 + 2*g.Width*g.Height
		p += 8 + 4*int(u32(h[p:]))
	}
	p += 2
	for y := range g.Height {
		for x := range g.Width {
			i := y*g.Width + x
			if g.Terrain[i] != uint16(h[p+2]) || g.Elevation[i] != uint16(h[p+3]) {
				t.Fatal("local terrain differs from save")
			}
			p += 10
		}
	}
}
