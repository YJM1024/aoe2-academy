// Package recording reads a bounded subset of DE command logs. It never
// simulates game state. See SOURCES.md for the supported wire layouts.
package recording

import (
	"bytes"
	"compress/flate"
	"crypto/sha256"
	"encoding/binary"
	"errors"
	"fmt"
	"io"
	"math"
)

const (
	maxFile    = 64 << 20
	maxHeader  = 32 << 20 // inflated bytes
	maxActions = 200_000
	syncPeriod = 500 // supported log v5 preamble, in sync operations
)

type Report struct {
	SourceSHA256 string    `json:"source_sha256"`
	Build        uint32    `json:"build"`
	SaveVersion  float64   `json:"save_version"`
	SaveCode     uint32    `json:"save_code"`
	LogVersion   uint32    `json:"log_version"`
	Players      uint32    `json:"player_count"`
	MapID        uint32    `json:"rms_map_id"`
	HeaderBytes  int       `json:"header_bytes"`
	ClockMS      uint32    `json:"clock_ms"` // observed stream prefix, not necessarily duration
	Syncs        int       `json:"syncs"`
	ClockChecks  int       `json:"clock_checks"`
	Postgame     bool      `json:"postgame_clock_verified"`
	Capabilities []string  `json:"capabilities"`
	Gaps         []Gap     `json:"gaps"`
	Timeline     []Command `json:"timeline"` // in file order, including ties
}

// Gap describes a half-open byte range. File-wide limitations cover [0, size).
type Gap struct {
	Start  int    `json:"start"`
	End    int    `json:"end"`
	Reason string `json:"reason"`
}

// Command identifies a packet, never the outcome of a player's action.
// Slot is the raw issuing slot. Position is a requested location.
type Command struct {
	TimeMS     uint32      `json:"time_ms"`
	Offset     int         `json:"offset"`
	Length     int         `json:"length"`
	Code       byte        `json:"code"`
	Kind       string      `json:"kind"`
	Slot       byte        `json:"slot,omitempty"`
	Position   *[2]float32 `json:"position,omitempty"`
	BuildingID *uint32     `json:"building_type_id,omitempty"`
	UnitID     *uint16     `json:"unit_type_id,omitempty"`
	TechID     *uint16     `json:"technology_id,omitempty"`
}

func u32(p []byte) uint32 { return binary.LittleEndian.Uint32(p) }
func u16(p []byte) uint16 { return binary.LittleEndian.Uint16(p) }

// SupportsStream checks the exact build and raw fixed-point save code.
// Parse must still validate the header, preamble and stream itself.
func SupportsStream(build, save uint32) bool {
	switch [2]uint32{build, save} {
	case [2]uint32{79888, 0x323333}, [2]uint32{107882, 0x3d8000},
		[2]uint32{158041, 0x429999}, [2]uint32{188329, 0x44e666}:
		return true
	}
	return false
}

// Parse accepts an unwrapped .aoe2record. Malformed framing fails closed.
// Unrecognized operations with no trustworthy length end the usable prefix.
func Parse(r io.Reader) (Report, error) {
	if r == nil {
		return Report{}, errors.New("recording: nil reader")
	}
	b, err := io.ReadAll(io.LimitReader(r, maxFile+1))
	if err != nil {
		return Report{}, err
	}
	if len(b) > maxFile {
		return Report{}, errors.New("recording: file exceeds 64 MiB")
	}
	var out Report
	if err := out.header(b); err != nil {
		return Report{}, err
	}
	out.SourceSHA256 = fmt.Sprintf("%x", sha256.Sum256(b))
	out.Capabilities = []string{"de_header"}
	out.Timeline = []Command{}
	out.Gaps = []Gap{{0, len(b), "commands_only_no_state_replay_or_player_vision"}}
	if !SupportsStream(out.Build, out.SaveCode) {
		out.Gaps = append(out.Gaps, Gap{out.HeaderBytes, len(b), "unverified_build_or_save"})
		return out, nil
	}
	if err := out.stream(b); err != nil {
		return Report{}, err
	}
	out.Capabilities = append(out.Capabilities, "stream_clock_ms")
	if len(out.Timeline) > 0 {
		out.Capabilities = append(out.Capabilities, "command_packets")
	}
	return out, nil
}

func (out *Report) header(b []byte) error {
	bad := errors.New("recording: unsupported or invalid DE header")
	if len(b) < 8 || u32(b) <= 8 || u32(b) > 16<<20 || int(u32(b))+40 > len(b) || u32(b[4:]) != 0 {
		return bad
	}
	out.HeaderBytes = int(u32(b))
	src := bytes.NewReader(b[8:out.HeaderBytes])
	z := flate.NewReader(src)
	defer z.Close()
	// Keep only the header prefix. Drain through the DEFLATE end marker
	// to reject truncation, extra compressed bytes and oversized expansion.
	r := &io.LimitedReader{R: z, N: maxHeader + 1}
	var prefix [40]byte
	if _, err := io.ReadFull(r, prefix[:]); err != nil || string(prefix[:8]) != "VER 9.4\x00" || u32(prefix[8:]) != 0xbf800000 {
		return bad
	}
	out.SaveCode = u32(prefix[12:])
	out.SaveVersion = math.Round(float64(out.SaveCode)*100/65536) / 100
	out.Build = u32(prefix[16:])
	dlc := u32(prefix[36:])
	if out.SaveCode < 50<<16 || out.Build < 71094 || dlc > 256 {
		return bad
	}
	if _, err := io.CopyN(io.Discard, r, 4*int64(dlc)); err != nil {
		return bad
	}
	var settings [77]byte
	if _, err := io.ReadFull(r, settings[:]); err != nil {
		return bad
	}
	// The extra byte precedes the third DE separator in the later layouts.
	last := 72
	if out.SaveCode >= 0x3d8000 {
		last++
	}
	for _, i := range []int{40, 44, last} {
		if u32(settings[i:]) != 0x25fa3 {
			return bad
		}
	}
	out.MapID = u32(settings[12:])
	out.Players = u32(settings[60:])
	if out.Players < 1 || out.Players > 8 {
		return bad
	}
	n, err := io.Copy(io.Discard, r)
	if r.N == 0 {
		return errors.New("recording: inflated header exceeds 32 MiB")
	}
	if err != nil || n == 0 || src.Len() != 0 {
		return bad
	}
	meta := b[out.HeaderBytes:]
	out.LogVersion = u32(meta)
	if out.LogVersion != 5 || u32(meta[4:]) != syncPeriod || u32(meta[8:]) > 1 || u32(meta[24:]) != 0 || u32(meta[28:]) != 0 || u32(meta[32:]) != 2 {
		return errors.New("recording: unsupported DE log preamble")
	}
	return nil
}

func (out *Report) stream(b []byte) error {
	for off := out.HeaderBytes + 32; off < len(b); {
		p := b[off:]
		if len(p) < 4 {
			return io.ErrUnexpectedEOF
		}
		switch u32(p) {
		case 1: // length-prefixed action and trailing stream timestamp
			if len(p) < 16 || u32(p[4:]) != 4+uint32(u16(p[10:])) || u32(p[4:]) > uint32(len(p)-12) {
				return fmt.Errorf("recording: invalid action length at %d", off)
			}
			if len(out.Timeline) >= maxActions {
				return errors.New("recording: action limit exceeded")
			}
			size := 12 + int(u32(p[4:]))
			if u32(p[size-4:]) != out.ClockMS {
				return fmt.Errorf("recording: action clock mismatch at %d", off)
			}
			c := Command{TimeMS: out.ClockMS, Offset: off, Length: size, Code: p[8], Kind: "unknown"}
			// Sparse or out-of-range issuing slots cannot be attributed
			// from the player count alone. Keep the packet as evidence.
			if uint32(p[9]) > out.Players || !c.decode(p[8:size-4], out.Build) {
				out.Gaps = append(out.Gaps, Gap{off, off + size, "unknown_action_or_layout"})
			}
			out.Timeline = append(out.Timeline, c)
			off += size
		case 2: // increment, optionally followed by a DE synchronization block
			if len(p) < 8 {
				return io.ErrUnexpectedEOF
			}
			if u32(p[4:]) > math.MaxUint32-out.ClockMS {
				return fmt.Errorf("recording: clock overflow at %d", off)
			}
			out.ClockMS += u32(p[4:])
			out.Syncs++
			off += 8
			// A whole missing block would otherwise leave the next opcode
			// aligned and even the final clock could still match.
			hasCheck := len(p) >= 12 && u32(p[8:]) == 0
			if out.Syncs%syncPeriod == 0 && !hasCheck {
				return fmt.Errorf("recording: missing DE checkpoint at %d", off)
			}
			if hasCheck {
				if len(p) < 368 {
					return io.ErrUnexpectedEOF
				}
				if u32(p[24:]) == 0 || u32(p[364:]) != out.ClockMS {
					return fmt.Errorf("recording: invalid DE sync at %d", off-8)
				}
				out.ClockChecks++
				off += 360
			}
		case 3: // view lock, not player visibility
			if len(p) < 16 {
				return io.ErrUnexpectedEOF
			}
			off += 16
		case 4: // skip chat without exposing the text
			if len(p) < 12 || u32(p[8:]) > uint32(len(p)-12) {
				return io.ErrUnexpectedEOF
			}
			off += 12 + int(u32(p[8:]))
		case 6:
			if !postgame(p[4:], out.ClockMS) {
				return fmt.Errorf("recording: invalid postgame at %d", off)
			}
			out.Postgame = true
			return nil
		default:
			out.Gaps = append(out.Gaps, Gap{off, len(b), fmt.Sprintf("unsupported_operation_%d", u32(p))})
			return nil
		}
	}
	out.Gaps = append(out.Gaps, Gap{len(b), len(b), "eof_without_postgame"})
	return nil
}

// DE stores block lengths after the payload. Walk backwards without
// interpreting leaderboard contents. Require exactly one world-time block.
func postgame(p []byte, clock uint32) bool {
	if len(p) < 16 || u32(p[len(p)-12:]) != 1 || string(p[len(p)-8:]) != "\xce\xa4\x59\xb1\x05\xdb\x7b\x43" {
		return false
	}
	count := u32(p[len(p)-16:])
	p = p[:len(p)-16]
	found := false
	for ; count > 0; count-- {
		n := len(p)
		if n < 8 || u32(p[n-8:]) > uint32(n-8) {
			return false
		}
		size := int(u32(p[n-8:]))
		if u32(p[n-4:]) == 1 {
			if found || size != 4 || u32(p[n-12:]) != clock {
				return false
			}
			found = true
		}
		p = p[:n-8-size]
	}
	return found && len(p) == 0
}
