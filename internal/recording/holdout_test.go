package recording

import (
	"bytes"
	"compress/flate"
	"crypto/sha256"
	"encoding/binary"
	"fmt"
	"io"
	"math"
	"os"
	"path/filepath"
	"reflect"
	"testing"
)

// Runs in CI even when the external recordings are unavailable.
func TestMissingScheduledCheckpoint(t *testing.T) {
	ticks := bytes.Repeat(words(2, 1), 500)
	end := words(6, 500, 4, 1, 1, 1, 0xb159a4ce, 0x437bdb05)
	check := make([]byte, 360)
	copy(check[16:], words(1))
	copy(check[356:], words(500))
	good := fixture(t, 158041, 1, ticks, check, end)
	if got, err := Parse(bytes.NewReader(good)); err != nil || got.ClockChecks != 1 || !got.Postgame {
		t.Fatalf("valid checkpoint rejected: %+v %v", got, err)
	}
	missing := fixture(t, 158041, 1, ticks, end)
	if got, err := Parse(bytes.NewReader(missing)); err == nil || !reflect.DeepEqual(got, Report{}) {
		t.Fatal("accepted complete clocks with missing scheduled checkpoint")
	}
}

// Immutable recordings not used to develop the adapter. The last two
// counts are for Parse, not for a hypothetical replay of the match.
type holdout struct {
	name, sha              string
	build, players, clock  uint32
	header, syncs, packets int
	unknown, builds        int // -1 means the public API must stay header-only
}

func TestHoldout(t *testing.T) {
	dir := os.Getenv("AOE2_HOLDOUT")
	if dir == "" {
		t.Skip("set AOE2_HOLDOUT to the independent recordings directory")
	}
	for _, tc := range []holdout{
		{"test_recording", "9969401407160fc5b2285edc749187d680671e0e7ab7241bf5abefd9f8b8af27", 107882, 2, 1994193, 286016, 153201, 2674, 136, 122},
		{"427086205", "81c9b9581fa67cc77698809c0fdc12a38713605864fca014079d77b64b4b0855", 158041, 6, 2766308, 1134579, 54934, 9234, 261, 446},
		{"de-50.3", "16db208d0280c7303bf674fd534618f9e0a752770805ad10f0a7fa33400ae86c", 81058, 2, 1236105, 289703, 94917, 2286, -1, -1},
		{"de-50.4", "a93d92bf8d552809614878c4b62c00a9790247039e2c72aa61895f1ae55bd60f", 82587, 2, 1978795, 219894, 119672, 5317, -1, -1},
		{"de-62.0", "3fdf12d98c8a27c7cf552b1b63b50f5621476249613217a93345befa4a91bfbb", 118476, 2, 1087917, 289263, 74075, 1616, -1, -1},
		{"de-63.0", "dc9650a158641fcf02a248b04a561c0b933d16b63edd2cae6144b641fd378e26", 127161, 4, 1408873, 786631, 85823, 2337, -1, -1},
		{"de-64.3", "45435f9e0b73224967770068cf5c83dc3c90b88735cd9cc6e8c50fd408d49b8c", 141935, 2, 2662452, 464080, 204636, 3051, -1, -1},
		{"de-66.3", "ce0b3429f14a8a3eb2de5696dc9db4a21e9a9ebd9f6141db6506e90a2638c5f4", 153015, 2, 2875892, 455045, 198458, 9695, -1, -1},
		{"beargwyn_vs_kamlesh", "59eb14e83543a5749d2b79f6dbc5665eae59751d8cc7747673d00b2fcec51aed", 145651, 2, 2300282, 410165, 176339, 4225, -1, -1},
		{"MP11", "4067a334d6c95c6a15f44abba7935421f01da7cd2dede57cdde1c8542a9c71c2", 160062, 8, 2949953, 1549410, 49692, 5454, -1, -1},
		{"Fallingstar_vs_Eden_multichapter", "ea6e9c260ec34105bfa390369a75daf21b0a37a41e5a63b2bc8b42f9d9703bd5", 170934, 0, 0, 519854, 0, 0, -1, -1},
	} {
		t.Run(tc.name, func(t *testing.T) {
			b, err := os.ReadFile(filepath.Join(dir, tc.name+".aoe2record"))
			if err != nil {
				t.Fatal(err)
			}
			if fmt.Sprintf("%x", sha256.Sum256(b)) != tc.sha {
				t.Fatal("fixture SHA-256 mismatch")
			}
			z := flate.NewReader(bytes.NewReader(b[8:tc.header]))
			defer z.Close()
			var prefix [20]byte
			if _, err := io.ReadFull(z, prefix[:]); err != nil || binary.LittleEndian.Uint32(prefix[16:]) != tc.build {
				t.Fatal("unexpected fixture build")
			}
			r, err := Parse(bytes.NewReader(b))
			if tc.players == 0 {
				if binary.LittleEndian.Uint32(b[4:]) != 1797892 || err == nil || !reflect.DeepEqual(r, Report{}) {
					t.Fatal("expected rejection of multichapter recording")
				}
				return
			}
			if err != nil {
				t.Fatal(err)
			}
			if r.SourceSHA256 != tc.sha || r.Build != tc.build || r.Players != tc.players || r.HeaderBytes != tc.header {
				t.Fatal("header mismatch")
			}
			if tc.unknown < 0 {
				if !reflect.DeepEqual(r.Capabilities, []string{"de_header"}) || len(r.Timeline) != 0 ||
					r.ClockMS != 0 || r.Syncs != 0 || r.ClockChecks != 0 || r.Postgame ||
					len(r.Gaps) != 2 || r.Gaps[1] != (Gap{tc.header, len(b), "unverified_build_or_save"}) {
					t.Fatal("unverified build exposed a stream")
				}
			} else if !r.Postgame || r.ClockMS != tc.clock || r.Syncs != tc.syncs ||
				r.ClockChecks != tc.syncs/500 || len(r.Timeline) != tc.packets || len(r.Gaps) != tc.unknown+1 {
				t.Fatal("verified stream totals differ")
			}
			checkRawLog(t, b, tc, r)
		})
	}
}

// This fixture-only check walks by the inner uint16 rather than the outer
// packet length. Count syncs to find checkpoints instead of testing a marker.
// Read world time forwards, independently of the reverse footer decoder.
// On header-only builds, compare raw totals only. No adapter bypass.
func checkRawLog(t *testing.T, b []byte, tc holdout, r Report) {
	t.Helper()
	le := binary.LittleEndian
	buf := bytes.NewBuffer(b[tc.header:])
	take := func(n int) []byte {
		if n < 0 || n > buf.Len() {
			t.Fatalf("invalid read at %d", len(b)-buf.Len())
		}
		return buf.Next(n)
	}
	word := func() uint32 { return le.Uint32(take(4)) }
	meta := take(32)
	period := int(le.Uint32(meta[4:]))
	if period != 500 {
		t.Fatal("unexpected sync interval")
	}
	var ms uint64
	var syncs, packets, unknown, builds, checkpoint int
	for {
		at := len(b) - buf.Len()
		switch word() {
		case 1:
			head := take(8)
			payload := take(int(le.Uint16(head[6:])))
			stamp := word()
			size := len(b) - buf.Len() - at
			if uint64(stamp) != ms || int(le.Uint32(head))+12 != size {
				t.Fatalf("packet framing/clock mismatch at %d", at)
			}
			packets++
			if tc.unknown < 0 {
				continue
			}
			if packets > len(r.Timeline) {
				t.Fatal("missing command")
			}
			c := r.Timeline[packets-1]
			if c.Offset != at || c.Length != size || c.Code != head[4] || c.TimeMS != stamp {
				t.Fatalf("command %d differs at byte %d", packets, at)
			}
			if c.Kind == "unknown" {
				unknown++
				if unknown >= len(r.Gaps) || r.Gaps[unknown] != (Gap{at, at + size, "unknown_action_or_layout"}) ||
					c.Slot != 0 || c.Position != nil || c.BuildingID != nil || c.TechID != nil || c.UnitID != nil {
					t.Fatalf("unknown action exposed fields or lost range at %d", at)
				}
				continue
			}
			if c.Slot != head[5] || c.Kind != wireNames[head[4]] {
				t.Fatalf("action name or slot at %d", at)
			}
			switch c.Kind {
			case "build", "move", "order", "gather_point":
				if len(payload) < 12 || c.Position == nil ||
					math.Float32bits(c.Position[0]) != le.Uint32(payload[4:]) ||
					math.Float32bits(c.Position[1]) != le.Uint32(payload[8:]) {
					t.Fatalf("target coordinates at %d", at)
				}
				if c.Kind == "build" {
					builds++
					if len(payload) < 16 || c.BuildingID == nil || *c.BuildingID != le.Uint32(payload[12:]) {
						t.Fatalf("building type at %d", at)
					}
				}
			case "research":
				if len(payload) < 8 || c.TechID == nil || *c.TechID != le.Uint16(payload[6:]) {
					t.Fatalf("technology at %d", at)
				}
			case "queue":
				if len(payload) < 10 || c.UnitID == nil || *c.UnitID != le.Uint16(payload[8:]) {
					t.Fatalf("unit type at %d", at)
				}
			}
		case 2:
			ms += uint64(word())
			syncs++
			if syncs%period == 0 {
				if checkpoint == 0 {
					checkpoint = len(b) - buf.Len()
				}
				chunk := take(360)
				if uint64(le.Uint32(chunk[356:])) != ms {
					t.Fatalf("checkpoint clock at %d", at)
				}
			}
		case 3:
			take(12)
		case 4:
			take(4)
			take(int(word()))
		case 6:
			if word() != tc.clock || word() != 4 || word() != 1 || ms != uint64(tc.clock) || syncs != tc.syncs || packets != tc.packets {
				t.Fatalf("raw totals differ: %d ms, %d syncs, %d actions", ms, syncs, packets)
			}
			if tc.unknown >= 0 {
				if unknown != tc.unknown || builds != tc.builds {
					t.Fatalf("unknown %d builds %d", unknown, builds)
				}
				checkDamage(t, b, r, checkpoint, at)
			}
			t.Logf("build=%d raw_packets=%d returned=%d ms=%d checkpoints=%d", tc.build, packets, len(r.Timeline), ms, syncs/period)
			return
		default:
			t.Fatalf("unexpected fixture operation at %d", at)
		}
	}
}

var wireNames = map[byte]string{
	0: "order", 1: "stop", 3: "move", 11: "resign", 18: "stance", 23: "formation",
	101: "research", 102: "build", 106: "delete", 120: "gather_point",
	122: "sell", 123: "buy", 128: "back_to_work", 129: "queue",
}

func checkDamage(t *testing.T, b []byte, r Report, checkpoint, footer int) {
	t.Helper()
	// Deleting a whole checkpoint leaves all packet lengths and timestamps
	// consistent. The declared interval is the independent integrity signal.
	missing := append(bytes.Clone(b[:checkpoint]), b[checkpoint+360:]...)
	if got, err := Parse(bytes.NewReader(missing)); err == nil || !reflect.DeepEqual(got, Report{}) {
		t.Errorf("accepted missing checkpoint at %d (postgame=%v, checks=%d)", checkpoint, got.Postgame, got.ClockChecks)
	}
	i := len(r.Timeline) / 2
	c := r.Timeline[i]
	for _, at := range []int{c.Offset + 4, c.Offset + 10, c.Offset + c.Length - 4, checkpoint + 356, footer + 4, len(b) - 1} {
		bad := bytes.Clone(b)
		bad[at] ^= 1
		if got, err := Parse(bytes.NewReader(bad)); err == nil || !reflect.DeepEqual(got, Report{}) {
			t.Fatalf("accepted damage at %d", at)
		}
	}
	if _, err := Parse(bytes.NewReader(b[:c.Offset+c.Length-1])); err == nil {
		t.Fatal("accepted incomplete command")
	}
	bad := bytes.Clone(b)
	binary.LittleEndian.PutUint32(bad[c.Offset:], 9876)
	prefix, err := Parse(bytes.NewReader(bad))
	if err != nil || prefix.Postgame || !reflect.DeepEqual(prefix.Timeline, r.Timeline[:i]) ||
		len(prefix.Gaps) == 0 || prefix.Gaps[len(prefix.Gaps)-1] != (Gap{c.Offset, len(b), "unsupported_operation_9876"}) {
		t.Fatal("unknown operation did not isolate tail")
	}
	short, err := Parse(bytes.NewReader(b[:footer]))
	if err != nil || short.Postgame || !reflect.DeepEqual(short.Timeline, r.Timeline) ||
		len(short.Gaps) == 0 || short.Gaps[len(short.Gaps)-1] != (Gap{footer, footer, "eof_without_postgame"}) {
		t.Fatal("missing postgame not marked")
	}
}
