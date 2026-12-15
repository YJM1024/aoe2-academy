package recording

import (
	"bytes"
	"compress/flate"
	"context"
	"crypto/sha256"
	"encoding/binary"
	"errors"
	"fmt"
	"io"
	"math"
	"os"
	"reflect"
	"slices"
	"testing"
)

type cancelOnRead struct {
	io.Reader
	cancel context.CancelFunc
}

func (c cancelOnRead) Read(b []byte) (int, error) {
	n, err := c.Reader.Read(b)
	c.cancel()
	return n, err
}

func TestParseCancellation(t *testing.T) {
	raw := fixtureWithSave(t, 188329, 0x44e666, 1, words(2, 0, 2, 25, 2, 10, 2, 0, 2, 41))
	ctx, cancel := context.WithCancel(t.Context())
	defer cancel()
	got, err := ParseContext(ctx, cancelOnRead{bytes.NewReader(raw), cancel})
	if !errors.Is(err, context.Canceled) || !reflect.DeepEqual(got, Report{}) {
		t.Fatal("canceled parse leaked a result")
	}
	retry, err := ParseContext(t.Context(), bytes.NewReader(raw))
	if err != nil || retry.MinIntervalMS != 10 || retry.MaxIntervalMS != 41 || retry.ClockMS != 76 ||
		retry.Postgame || retry.InitialMap != nil {
		t.Fatal("invalid retry", err)
	}
}

// Independent classification of this sample profile. The production
// switch validates payloads while decoding them. Here the packet length,
// raw count field and a table of fixed spans determine recognition before
// the output command is examined.
func expectedKind(packet []byte, players uint32) string {
	code, slot := packet[8], packet[9]
	body := packet[12 : len(packet)-4]
	fixed, ok := map[byte]int{0: 20, 1: 4, 3: 20, 11: 1, 18: 8, 23: 8, 101: 13, 102: 28, 106: 4, 120: 21, 122: 8, 123: 8, 128: 4, 129: 16}[code]
	if !ok || len(body) < fixed || slot == 0 || uint32(slot) > players {
		return "unknown"
	}
	le := binary.LittleEndian
	var selections int64
	switch code {
	case 0, 3:
		selections = int64(int16(le.Uint16(body[12:])))
		if selections == -1 {
			selections = 0
		}
	case 1, 18, 23:
		selections = int64(le.Uint32(body))
	case 101:
		selections = int64(le.Uint16(body[4:]))
	case 102, 120, 129:
		selections = int64(le.Uint16(body))
	}
	if int64(len(body)-fixed) != 4*selections {
		return "unknown"
	}
	if code == 0 || code == 3 || code == 102 || code == 120 {
		for _, i := range []int{4, 8} {
			if le.Uint32(body[i:])&0x7f800000 == 0x7f800000 {
				return "unknown"
			}
		}
	}
	return wireNames[code]
}

func TestLocalPacketEvidence(t *testing.T) {
	path := os.Getenv("AOE2_NEW_RECORDING")
	if path == "" {
		t.Skip("set AOE2_NEW_RECORDING")
	}
	b, err := os.ReadFile(path)
	if err != nil || len(b) < 48 || len(b) > maxFile {
		t.Fatal("missing or invalid local recording")
	}
	le := binary.LittleEndian
	h := int(le.Uint32(b))
	if h <= 8 || h > len(b)-40 || le.Uint32(b[4:]) != 0 {
		t.Fatal("bad local envelope")
	}
	z := flate.NewReader(bytes.NewReader(b[8:h]))
	world, err := io.ReadAll(io.LimitReader(z, maxHeader+1))
	z.Close()
	if err != nil || len(world) < 120 || len(world) > maxHeader {
		t.Fatal("invalid local world header")
	}
	settings := 40 + 4*int(le.Uint32(world[36:]))
	if settings > len(world)-77 {
		t.Fatal("bad settings offset")
	}
	r, err := ParseContext(t.Context(), bytes.NewReader(b))
	if err != nil || r.SourceSHA256 != fmt.Sprintf("%x", sha256.Sum256(b)) ||
		r.HeaderBytes != h || r.Build != le.Uint32(world[16:]) || r.Build != 188329 ||
		r.SaveCode != le.Uint32(world[12:]) || r.SaveCode != 0x44e666 || r.SaveVersion != 68.9 ||
		r.Players != le.Uint32(world[settings+60:]) || r.MapID != le.Uint32(world[settings+12:]) ||
		r.LogVersion != le.Uint32(b[h:]) || r.LogVersion != 5 || r.InitialMap == nil || !r.Postgame {
		t.Fatal("raw header, map or terminal clock disagrees")
	}
	// Walk by the inner length, locating checks by period. Independently
	// derive packet counts, unknown spans, ties and positive clock extrema.
	var at, lo, hi uint32
	var rows, gaps, syncs, ties, builds int
	if len(r.Gaps) == 0 || r.Gaps[0] != (Gap{0, len(b), "commands_only_no_state_replay_or_player_vision"}) {
		t.Fatal("missing file-wide limitation")
	}
	period := int(le.Uint32(b[h+4:]))
	if period != 500 {
		t.Fatal("unsupported sync period")
	}
	for off := h + 32; ; {
		if off > len(b)-12 {
			t.Fatal("missing terminal operation")
		}
		p := b[off:]
		switch le.Uint32(p) {
		case 1:
			size := 16 + int(le.Uint16(p[10:]))
			if size > len(p) || rows >= len(r.Timeline) {
				t.Fatal("missing packet")
			}
			kind := expectedKind(p[:size], r.Players)
			c := r.Timeline[rows]
			if c.Kind != kind || c.Length != size || c.Offset != off || c.Code != p[8] || c.TimeMS != at {
				t.Fatalf("different classification or order at row %d", rows+1)
			}
			if rows > 0 && r.Timeline[rows-1].TimeMS == at {
				ties++
			}
			if kind == "unknown" {
				gaps++
				if gaps >= len(r.Gaps) || r.Gaps[gaps] != (Gap{off, off + size, "unknown_action_or_layout"}) {
					t.Fatal("unknown span differs")
				}
			}
			if kind == "build" {
				builds++
			}
			rows++
			off += size
		case 2:
			delta := le.Uint32(p[4:])
			if delta > math.MaxUint32-at {
				t.Fatal("clock overflow")
			}
			at += delta
			if delta > 0 && (lo == 0 || lo > delta) {
				lo = delta
			}
			hi = max(hi, delta)
			syncs++
			off += 8
			if syncs%period == 0 {
				off += 360
			}
		case 3:
			off += 16
		case 4:
			off += 12 + int(le.Uint32(p[8:]))
		case 6:
			if rows != len(r.Timeline) || gaps+1 != len(r.Gaps) || gaps == 0 || rows == gaps || ties == 0 ||
				syncs != r.Syncs || r.ClockChecks != syncs/period || at != r.ClockMS || at != le.Uint32(p[4:]) ||
				r.MinIntervalMS != lo || r.MaxIntervalMS != hi {
				t.Fatal("raw totals or timing differ")
			}
			// Check each known slot, coordinate and type, plus deliberate
			// corruption, unsupported operations and truncated postgame.
			checkRawLog(t, b, holdout{header: h, clock: at, syncs: syncs, packets: rows, unknown: gaps, builds: builds}, r)
			for _, pair := range [][2]uint32{{188329, 0x44e665}, {188329, 0x44e667}, {188330, 0x44e666}} {
				checkUnverifiedHeader(t, world, b[h:], pair)
			}
			return
		default:
			t.Fatal("unexpected operation in reference")
		}
	}
}

// Recompress only the altered header. The entire real log is unchanged.
func checkUnverifiedHeader(t *testing.T, world, log []byte, pair [2]uint32) {
	t.Helper()
	w := bytes.Clone(world)
	binary.LittleEndian.PutUint32(w[12:], pair[1])
	binary.LittleEndian.PutUint32(w[16:], pair[0])
	var packed bytes.Buffer
	z, err := flate.NewWriter(&packed, flate.BestSpeed)
	if err != nil {
		t.Fatal(err)
	}
	if _, err = z.Write(w); err != nil {
		t.Fatal(err)
	}
	if err = z.Close(); err != nil {
		t.Fatal(err)
	}
	offset := packed.Len() + 8
	b := append(words(uint32(offset), 0), packed.Bytes()...)
	b = append(b, log...)
	r, err := Parse(bytes.NewReader(b))
	if err != nil || r.Build != pair[0] || r.SaveCode != pair[1] || r.InitialMap != nil || r.Postgame ||
		r.ClockMS != 0 || r.MinIntervalMS != 0 || r.MaxIntervalMS != 0 || len(r.Timeline) != 0 ||
		!slices.Equal(r.Capabilities, []string{"de_header"}) || len(r.Gaps) != 2 ||
		r.Gaps[1] != (Gap{offset, len(b), "unverified_build_or_save"}) {
		t.Fatal("unverified pair inherited a track")
	}
}
