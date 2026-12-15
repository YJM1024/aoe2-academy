// Package compat checks an authorized recording archive against its original.
// It emits evidence about command transcription only, never engine state.
package compat

import (
	"bytes"
	"compress/flate"
	"context"
	"encoding/binary"
	"errors"
	"fmt"
	"io"
	"math"

	"github.com/YJM1024/aoe2-academy/internal/capability"
	"github.com/YJM1024/aoe2-academy/internal/recording"
)

var ErrIdentity = errors.New("须用同一原件的授权归档与实读参考核验")

type Reference struct {
	Method       string `json:"method"`
	Packets      int    `json:"packets"`
	Unknown      int    `json:"unknown"`
	Unattributed int    `json:"unattributed"`
	// Keys are raw issuing slots, never inferred player identities.
	UnknownSlots map[byte]int `json:"unknown_slots"`
	ClockMS      uint32       `json:"clock_ms"`
	Syncs        int          `json:"syncs"`
	Checks       int          `json:"checks"`
	Postgame     bool         `json:"postgame"`
}

type Evidence struct {
	Support  capability.Report `json:"support"`
	Revision string            `json:"revision"`
	key      capability.Key
	rec      recording.Report
	ref      *Reference
}

func Inspect(rec recording.Report, requested capability.Key) (Evidence, error) {
	support, err := capability.Match(capability.FromRecording(rec), requested)
	if err != nil {
		return Evidence{}, err
	}
	return Evidence{Support: support, Revision: "recording/1", key: requested, rec: rec}, nil
}

func Reparse(ctx context.Context, raw io.Reader, requested capability.Key) (Evidence, error) {
	if raw == nil {
		return Evidence{}, ErrIdentity
	}
	// Keep exactly the bytes admitted by the bounded, cancellable importer.
	var b bytes.Buffer
	parsed, err := recording.ParseContext(ctx, io.TeeReader(raw, &b))
	if err != nil {
		return Evidence{}, err
	}
	r, ref, err := scan(ctx, b.Bytes(), parsed)
	if err != nil {
		return Evidence{}, err
	}
	e, err := Inspect(r, requested)
	if err != nil {
		return Evidence{}, err
	}
	if ctx.Err() != nil {
		return Evidence{}, ctx.Err()
	}
	e.ref = &ref
	e.Revision = ref.Method
	return e, nil
}

var le = binary.LittleEndian

// scan walks the inner uint16 payload length, counts scheduled checks and
// reads the world-time block forwards. The importer already verified DEFLATE,
// the outer framing and the trailer. Terrain dimensions use the importer.
func scan(ctx context.Context, b []byte, parsed recording.Report) (recording.Report, Reference, error) {
	bad := func() (recording.Report, Reference, error) {
		return recording.Report{}, Reference{}, capability.ErrUntrusted
	}
	h := int(le.Uint32(b))
	z := flate.NewReader(bytes.NewReader(b[8:h]))
	defer z.Close()
	var head [40]byte
	if _, err := io.ReadFull(z, head[:]); err != nil {
		return bad()
	}
	var settings [64]byte
	if _, err := io.CopyN(io.Discard, z, int64(le.Uint32(head[36:]))*4); err != nil {
		return bad()
	}
	if _, err := io.ReadFull(z, settings[:]); err != nil {
		return bad()
	}
	r := recording.Report{
		SourceSHA256: parsed.SourceSHA256, HeaderBytes: h, Build: le.Uint32(head[16:]), SaveCode: le.Uint32(head[12:]),
		MapID: le.Uint32(settings[12:]), Players: le.Uint32(settings[60:]), LogVersion: le.Uint32(b[h:]),
		InitialMap: parsed.InitialMap, Capabilities: []string{"de_header"},
		Gaps: []recording.Gap{{Start: 0, End: len(b), Reason: "commands_only_no_state_replay_or_player_vision"}},
	}
	r.SaveVersion = math.Round(float64(r.SaveCode)*100/65536) / 100
	ref := Reference{Method: "de-header/1", UnknownSlots: map[byte]int{}}
	gap := func(i, j int, why string) { r.Gaps = append(r.Gaps, recording.Gap{Start: i, End: j, Reason: why}) }
	if !recording.SupportsStream(r.Build, r.SaveCode) {
		gap(h, len(b), "unverified_build_or_save")
		return r, ref, nil
	}
	ref.Method = "de-inner-length/1"
	r.Capabilities = append(r.Capabilities, "stream_clock_ms")
	i := h + 32
stream:
	for i < len(b) {
		if ctx.Err() != nil {
			return recording.Report{}, Reference{}, ctx.Err()
		}
		p := b[i:]
		if len(p) < 4 {
			return bad()
		}
		switch op := le.Uint32(p); op {
		case 1:
			if len(p) < 16 {
				return bad()
			}
			n := 16 + int(le.Uint16(p[10:]))
			if n > len(p) || int(le.Uint32(p[4:])) != n-12 || le.Uint32(p[n-4:]) != r.ClockMS {
				return bad()
			}
			c := recording.Command{Offset: i, Length: n, TimeMS: r.ClockMS, Code: p[8], Kind: "unknown"}
			if p[9] == 0 || uint32(p[9]) > r.Players {
				ref.Unattributed++
			} else {
				fields(&c, p[9], p[12:n-4], r.Build)
			}
			if c.Kind == "unknown" {
				ref.Unknown++
				ref.UnknownSlots[p[9]]++
				gap(i, i+n, "unknown_action_or_layout")
			}
			r.Timeline = append(r.Timeline, c)
			i += n
		case 2:
			if len(p) < 8 {
				return bad()
			}
			d := le.Uint32(p[4:])
			if d > 0 && (r.MinIntervalMS == 0 || d < r.MinIntervalMS) {
				r.MinIntervalMS = d
			}
			r.MaxIntervalMS = max(d, r.MaxIntervalMS)
			r.ClockMS += d
			r.Syncs++
			i += 8
			if r.Syncs%500 == 0 || (len(p) >= 12 && le.Uint32(p[8:]) == 0) {
				if len(p) < 368 || le.Uint32(p[8:]) != 0 || le.Uint32(p[364:]) != r.ClockMS {
					return bad()
				}
				i += 360
				r.ClockChecks++
			}
		case 3:
			i += 16
		case 4:
			if len(p) < 12 {
				return bad()
			}
			i += 12 + int(le.Uint32(p[8:]))
		case 6:
			if len(p) < 16 || le.Uint32(p[4:]) != r.ClockMS || le.Uint32(p[8:]) != 4 || le.Uint32(p[12:]) != 1 {
				return bad()
			}
			r.Postgame = true
			break stream
		default:
			gap(i, len(b), fmt.Sprintf("unsupported_operation_%d", op))
			break stream
		}
	}
	if i > len(b) {
		return bad()
	}
	if i == len(b) {
		gap(i, i, "eof_without_postgame")
	}
	if len(r.Timeline) > 0 {
		r.Capabilities = append(r.Capabilities, "command_packets")
	}
	ref.Packets, ref.ClockMS, ref.Syncs, ref.Checks, ref.Postgame = len(r.Timeline), r.ClockMS, r.Syncs, r.ClockChecks, r.Postgame
	return r, ref, nil
}

var names = map[byte]string{0: "order", 1: "stop", 3: "move", 11: "resign", 18: "stance", 23: "formation", 101: "research", 102: "build", 106: "delete", 120: "gather_point", 122: "sell", 123: "buy", 128: "back_to_work", 129: "queue"}

// Check the number of trailing selection words against the payload's
// declared count. Invalid layouts retain only their envelope.
func fields(c *recording.Command, slot byte, p []byte, build uint32) {
	base := map[byte]int{0: 20, 1: 4, 3: 20, 11: 1, 18: 8, 23: 8, 101: 13, 102: 28, 106: 4, 120: 20, 122: 8, 123: 8, 128: 4, 129: 12}[c.Code]
	if build == 79888 && (c.Code == 0 || c.Code == 3) {
		base = 18
	}
	if build == 188329 || build == 158041 {
		if c.Code == 120 {
			base++
		}
		if c.Code == 129 {
			base += 4
		}
	}
	extra := len(p) - base
	if base == 0 || extra < 0 || extra%4 != 0 {
		return
	}
	count := 0
	switch c.Code {
	case 0, 3:
		n := le.Uint16(p[12:])
		if n != 65535 {
			if n > 32767 {
				return
			}
			count = int(n)
		}
	case 1, 18, 23:
		count = int(le.Uint32(p))
	case 101:
		count = int(le.Uint16(p[4:]))
	case 102, 120, 129:
		count = int(le.Uint16(p))
	}
	if count != extra/4 {
		return
	}
	switch c.Code {
	case 0, 3, 102, 120:
		var pos [2]float32
		for i := range pos {
			bits := le.Uint32(p[4+4*i:])
			if bits&0x7f800000 == 0x7f800000 {
				return
			}
			pos[i] = math.Float32frombits(bits)
		}
		c.Position = &pos
		if c.Code == 102 {
			id := le.Uint32(p[12:])
			c.BuildingID = &id
		}
	case 101:
		id := le.Uint16(p[6:])
		c.TechID = &id
	case 129:
		id := le.Uint16(p[8:])
		c.UnitID = &id
	}
	c.Kind, c.Slot = names[c.Code], slot
}
