package recording

import (
	"bytes"
	"compress/flate"
	"encoding/binary"
	"encoding/json"
	"math"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func words(values ...uint32) []byte {
	var p []byte
	for _, v := range values {
		p = binary.LittleEndian.AppendUint32(p, v)
	}
	return p
}

// Minimal synthetic DE envelope, without any game assets.
func fixture(t testing.TB, build uint32, padding int, parts ...[]byte) []byte {
	t.Helper()
	return fixtureWithSave(t, build, 0x429999, padding, parts...)
}

func fixtureWithSave(t testing.TB, build, save uint32, padding int, parts ...[]byte) []byte {
	t.Helper()
	h := make([]byte, 40+77)
	copy(h, "VER 9.4")
	copy(h[8:], words(0xbf800000, save, build))
	for _, i := range []int{40, 44, 73} {
		copy(h[40+i:], words(0x25fa3))
	}
	copy(h[100:], words(2))
	var compressed bytes.Buffer
	z, err := flate.NewWriter(&compressed, flate.BestSpeed)
	if err != nil {
		t.Fatal(err)
	}
	z.Write(h)
	var block [32768]byte
	for padding > 0 {
		n := min(len(block), padding)
		z.Write(block[:n])
		padding -= n
	}
	if err := z.Close(); err != nil {
		t.Fatal(err)
	}
	b := append(words(uint32(compressed.Len()+8), 0), compressed.Bytes()...)
	b = append(b, words(5, 500, 1, 1, 2, 0, 0, 0)...)
	for _, part := range parts {
		b = append(b, part...)
	}
	return b
}

func action(id byte, ms uint32, p []byte) []byte {
	b := words(1, uint32(len(p))+4)
	b = append(b, id, 2, byte(len(p)), byte(len(p)>>8))
	b = append(b, p...)
	return append(b, words(ms)...)
}

func TestPrefixAndGaps(t *testing.T) {
	// One verified sync followed by chat, camera, same-tick commands,
	// then an unknown operation. Never scan beyond the lost framing.
	check := make([]byte, 360)
	copy(check[16:], words(1))
	copy(check[356:], words(806))
	build := words(1, math.Float32bits(0), math.Float32bits(15.5), 70, 0, 0, 0, 42)
	b := fixture(t, 158041, 1, words(2, 806), check, words(4, 0, 6), []byte("secret"), words(3, 0, 0, 1),
		action(102, 806, build), action(254, 806, nil), action(11, 806, []byte{0}),
		words(9876, 2, 999), action(11, 1805, []byte{0}))
	r, err := Parse(bytes.NewReader(b))
	if err != nil {
		t.Fatal(err)
	}
	if r.Build != 158041 || r.SaveVersion != 66.6 || r.ClockMS != 806 || r.ClockChecks != 1 || r.Postgame || len(r.Timeline) != 3 || len(r.Gaps) != 3 {
		t.Fatalf("%+v", r)
	}
	c, u, last := r.Timeline[0], r.Timeline[1], r.Timeline[2]
	if c.TimeMS != 806 || c.Kind != "build" || c.Slot != 2 || c.BuildingID == nil || *c.BuildingID != 70 || c.Position == nil || *c.Position != [2]float32{0, 15.5} {
		t.Fatalf("%+v", c)
	}
	if u.Kind != "unknown" || u.Slot != 0 || u.Code != 254 || last.Kind != "resign" || c.Offset+c.Length != u.Offset || u.Offset+u.Length != last.Offset || r.Gaps[1].Start != u.Offset || r.Gaps[2].Start != last.Offset+last.Length || r.Gaps[2].End != len(b) {
		t.Fatalf("%+v", r)
	}
	j, err := json.Marshal(r)
	if err != nil || bytes.Contains(j, []byte("secret")) {
		t.Fatal("invalid or unsanitized report")
	}
}

func TestConservativeFallback(t *testing.T) {
	move := words(0, 0x7fc00000, 0, 0, 0) // NaN
	for _, build := range []uint32{158041, 158042} {
		b := fixture(t, build, 1, words(2, 100), action(3, 100, move))
		r, err := Parse(bytes.NewReader(b))
		if err != nil {
			t.Fatal(err)
		}
		if build == 158042 {
			if len(r.Timeline) != 0 || r.Syncs != 0 || len(r.Capabilities) != 1 || r.Gaps[1].Reason != "unverified_build_or_save" {
				t.Fatalf("%+v", r)
			}
		} else if len(r.Timeline) != 1 || r.Timeline[0].Kind != "unknown" || r.Timeline[0].Position != nil || r.Gaps[2].Reason != "eof_without_postgame" {
			t.Fatalf("%+v", r)
		}
	}
}

func TestMalformed(t *testing.T) {
	b := fixture(t, 158041, 1, words(2, 100))
	badMeta := bytes.Clone(b)
	badMeta[u32(b)] = 9
	invalid := map[string][]byte{
		"empty": nil, "plain": []byte("not a recording"), "bad header offset": words(0xffffffff, 0),
		"bad deflate": make([]byte, 60), "meta": badMeta, "truncated first sync": b[:len(b)-1],
	}
	invalid["bad deflate"][0] = 12
	for name, tail := range map[string][]byte{
		"partial opcode": {1}, "action length": words(1, 0xffffffff, 0, 0),
		"envelope length": words(1, 4, 0x00010203, 100), "action clock": action(11, 11, []byte{0}),
		"chat": words(4, 0, 999), "view": words(3, 1), "sync": words(2),
		"checkpoint": words(0, 1), "overflow": words(2, math.MaxUint32),
		"postgame": words(6, 100, 4, 1, 1, 1, 1, 1),
	} {
		invalid[name] = append(bytes.Clone(b), tail...)
	}
	for name, data := range invalid {
		t.Run(name, func(t *testing.T) {
			if _, err := Parse(bytes.NewReader(data)); err == nil {
				t.Error("accepted malformed input")
			}
		})
	}
}

func TestExpansionLimit(t *testing.T) {
	b := fixture(t, 158041, maxHeader, words(2, 1))
	if _, err := Parse(bytes.NewReader(b)); err == nil || !strings.Contains(err.Error(), "inflated header") {
		t.Fatal(err)
	}
}

func TestClockIntegrity(t *testing.T) {
	check := make([]byte, 360)
	copy(check[16:], words(1))
	copy(check[356:], words(100))
	final := words(6, 100, 4, 1, 1, 1, 0xb159a4ce, 0x437bdb05)
	b := fixture(t, 158041, 1, words(2, 100), check, final)
	r, err := Parse(bytes.NewReader(b))
	if err != nil || !r.Postgame || r.ClockMS != 100 || r.ClockChecks != 1 {
		t.Fatalf("unexpected clock result %+v, %v", r, err)
	}
	// Each mutation leaves the surrounding framing intact.
	end := len(b) - len(final)
	for _, off := range []int{end - 4, end + 4, end + 8, len(b) - 1} {
		changed := bytes.Clone(b)
		changed[off] ^= 1
		if _, err := Parse(bytes.NewReader(changed)); err == nil {
			t.Errorf("accepted mutated clock or footer at %d", off)
		}
	}
}

func TestBuildSpecificQueue(t *testing.T) {
	// The old payload has 12 fixed bytes plus one object ID. In the newer
	// layout the same bytes cannot prove a queue action.
	packet := action(129, 104, words(1, 109<<16, 1<<16|83, 2403))
	for _, build := range []uint32{79888, 158041} {
		c := Command{Code: 129}
		ok := c.decode(packet[8:len(packet)-4], build)
		if build == 79888 {
			if !ok || c.Kind != "queue" || c.UnitID == nil || *c.UnitID != 83 {
				t.Fatalf("expected queue: %+v", c)
			}
		} else if ok || c.UnitID != nil {
			t.Fatal("accepted foreign queue layout")
		}
	}
}

// Public recordings are opt-in and never bundled. The expected timestamps
// also appear in the action trailers and the postgame world-time block.
func TestPublic(t *testing.T) {
	dir := os.Getenv("AOE2_RECORDINGS")
	if dir == "" {
		t.Skip("set AOE2_RECORDINGS to the public fixture directory")
	}
	for _, tc := range []struct {
		file, hash                                           string
		build, ms                                            uint32
		syncs, checks, actions, unknown, builds, firstOffset int
		firstMS                                              uint32
	}{
		{"de-50.2.aoe2record", "6b069b7c87a4b7d2a1a19c9b9320a43a68aeb60e74d1e909cd964f0e95403aee", 79888, 2870715, 217364, 434, 5904, 344, 320, 225047, 1768},
		{"de-61.5.aoe2record", "edb313d7cd5fcc2c575e5d2c8359eee89fbd29b8acaef9b10f2173c277b18623", 107882, 1674855, 128667, 257, 6508, 309, 136, 316261, 1560},
		{"de-66.6.aoe2record", "dc1a630ea33b197703f70fab0386b476d02b5bdd43916ec012f971ef580d3985", 158041, 2220129, 162366, 324, 3333, 297, 135, 519373, 1560},
	} {
		t.Run(tc.file, func(t *testing.T) {
			f, err := os.Open(filepath.Join(dir, tc.file))
			if err != nil {
				t.Fatal(err)
			}
			defer f.Close()
			r, err := Parse(f)
			if err != nil {
				t.Fatal(err)
			}
			n := map[string]int{}
			for _, c := range r.Timeline {
				if c.Kind == "build" && n[c.Kind] == 0 && (c.Offset != tc.firstOffset || c.TimeMS != tc.firstMS || c.BuildingID == nil || *c.BuildingID != 70) {
					t.Fatalf("first build: %+v", c)
				}
				n[c.Kind]++
			}
			t.Log(r.Build, r.ClockMS, r.Syncs, r.ClockChecks, len(r.Timeline), n)
			if r.SourceSHA256 != tc.hash || r.Build != tc.build || r.Players != 2 || !r.Postgame || r.ClockMS != tc.ms || r.Syncs != tc.syncs || r.ClockChecks != tc.checks || len(r.Timeline) != tc.actions || n["unknown"] != tc.unknown || n["build"] != tc.builds {
				t.Fatal("public fixture mismatch")
			}
			if _, err := json.Marshal(r); err != nil {
				t.Fatal(err)
			}
		})
	}
}
