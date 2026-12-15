// Package capability describes the tracks actually read from one material.
// The caller verifies the current grant and the stored result digest before
// Match. A key selects an existing result and never grants access to it.
package capability

import (
	"encoding/hex"
	"errors"
	"fmt"

	"github.com/YJM1024/aoe2-academy/internal/recording"
)

var (
	ErrMismatch  = errors.New("查询条件与已核对的材料不符，请核对版本、规则、视角和来源")
	ErrUntrusted = errors.New("能力记录来源或结构未通过核对，请重新解析已授权的材料")
)

// Zero numeric values and "unknown" strings mean the source did not establish
// that dimension. Neither is a wildcard. SaveCode is the raw fixed-point word.
type Key struct {
	Build    uint32 `json:"build"`
	SaveCode uint32 `json:"save_code"`
	Rules    string `json:"rules"`
	Mod      string `json:"mod"`
	Mode     string `json:"mode"`
	View     string `json:"view"`
	Source   string `json:"source"`
	Platform string `json:"platform"`
	Format   string `json:"format"`
	Protocol string `json:"protocol"`
}

// Segment contains the first and last actual sample, inclusive. Neither
// equally spaced samples nor continuous coverage between them are implied.
type Segment struct {
	FirstMS int64 `json:"first_ms"`
	LastMS  int64 `json:"last_ms"`
	Samples int64 `json:"samples"`
}

// Missing times and window indices are -1. Row is one-based, 0 if unknown.
// Raw byte ranges are half-open. A suffix can have a known starting clock
// without a known end, including when EOF follows the last readable packet.
type Gap struct {
	Reason    string `json:"reason"`
	Code      string `json:"code,omitempty"`
	FirstMS   int64  `json:"first_ms"`
	LastMS    int64  `json:"last_ms"`
	Window    int    `json:"window"`
	Row       int    `json:"row,omitempty"`
	ByteStart int    `json:"byte_start,omitempty"`
	ByteEnd   int    `json:"byte_end,omitempty"`
}

type Track struct {
	Name          string    `json:"name"`
	Label         string    `json:"label"`
	Source        string    `json:"source"`
	Provider      string    `json:"provider"`
	Precision     string    `json:"precision"`
	Samples       int64     `json:"samples"`
	FirstMS       int64     `json:"first_ms"`
	LastMS        int64     `json:"last_ms"`
	MinIntervalMS int64     `json:"min_interval_ms"`
	MaxIntervalMS int64     `json:"max_interval_ms"`
	Segments      []Segment `json:"segments"`
	Gaps          []Gap     `json:"gaps"`
	Readable      bool      `json:"readable"`
	Replayable    bool      `json:"replayable"`
	Resumable     bool      `json:"resumable"`
	Reasons       []string  `json:"reasons"`
}

type Report struct {
	Key                   Key      `json:"key"`
	SaveCodeHex           string   `json:"save_code_hex"`
	Clock                 string   `json:"clock"`
	PostgameClockVerified bool     `json:"postgame_clock_verified"`
	Readable              bool     `json:"readable"`
	Replayable            bool     `json:"replayable"`
	Resumable             bool     `json:"resumable"`
	Tracks                []Track  `json:"tracks"`
	Reasons               []string `json:"reasons"`
}

const (
	unknown     = "unknown"
	rawReader   = "recording/1"
	stateReader = "sage/1"
)

// Only the post-match spectator scope is supported. This describes the
// permitted use of the evidence, not a player's in-game knowledge.
func newKey(source, format string) Key {
	return Key{Source: source, Format: format, Protocol: "support/1", View: "spectator",
		Rules: unknown, Mod: unknown, Mode: unknown, Platform: unknown}
}

func saveHex(code uint32) string {
	if code == 0 {
		return unknown
	}
	return fmt.Sprintf("0x%06x", code)
}

func newReport(k Key) Report {
	return Report{Key: k, SaveCodeHex: saveHex(k.SaveCode), Clock: "game_ms",
		Reasons: []string{
			"仅供已获授权的赛后旁观复核。规则、模组、模式或平台未核实时标为 unknown。",
			"时段列出首末实读点。时间或窗口为 -1 表示未知或不适用，间隔为 0 表示没有可算的正间隔。",
			"没有通过同局独立核验的原件重演，也没有经过验证的可续演状态。",
		}}
}

func newTrack(name, label, source, provider, precision string) Track {
	return Track{Name: name, Label: label, Source: source, Provider: provider,
		Precision: precision, FirstMS: -1, LastMS: -1,
		Segments: []Segment{}, Gaps: []Gap{}, Reasons: []string{}}
}

func (r *Report) add(t Track) {
	t.Readable = t.Samples > 0
	if !t.Readable {
		if len(t.Reasons) == 0 {
			t.Reasons = append(t.Reasons, "没有可核对的实读记录。")
		}
		if len(t.Gaps) == 0 {
			t.Gaps = append(t.Gaps, Gap{Reason: t.Reasons[0], FirstMS: -1, LastMS: -1, Window: -1})
		}
	}
	r.Readable = r.Readable || t.Readable
	r.Tracks = append(r.Tracks, t)
}

func validDigest(s string) bool {
	if len(s) != 64 {
		return false
	}
	_, err := hex.DecodeString(s)
	return err == nil
}

// Match only accepts server-produced reports from the two importers. There is
// no registration path for replay providers or user-supplied capability sets.
// The booleans are independent. No approved engine exists in this revision.
func Match(r Report, requested Key) (Report, error) {
	if !r.Readable || r.Replayable || r.Resumable || r.Clock != "game_ms" ||
		r.SaveCodeHex != saveHex(r.Key.SaveCode) || len(r.Reasons) == 0 {
		return Report{}, ErrUntrusted
	}
	var expected Key
	switch r.Key.Source {
	case "recording":
		expected = newKey("recording", "aoe2record")
		expected.Build, expected.SaveCode = r.Key.Build, r.Key.SaveCode
		if expected.Build == 0 || expected.SaveCode == 0 {
			return Report{}, ErrUntrusted
		}
	case "sage":
		expected = newKey("sage", "sage")
		if r.PostgameClockVerified {
			return Report{}, ErrUntrusted
		}
	default:
		return Report{}, ErrUntrusted
	}
	if r.Key != expected || !validTracks(r) {
		return Report{}, ErrUntrusted
	}
	if r.Key != requested {
		return Report{}, ErrMismatch
	}
	return r, nil
}

func validTracks(r Report) bool {
	raw := r.Key.Source == "recording"
	stream := raw && recording.SupportsStream(r.Key.Build, r.Key.SaveCode)
	if !stream && r.PostgameClockVerified {
		return false
	}
	seen := make(map[string]bool, len(r.Tracks))
	for _, t := range r.Tracks {
		if _, duplicate := seen[t.Name]; duplicate || t.Precision == "" || t.Label == "" ||
			t.Replayable || t.Resumable || !validSamples(t) {
			return false
		}
		seen[t.Name] = t.Readable
		if raw {
			if t.Provider != rawReader || t.Source != "recording" {
				return false
			}
			switch t.Name {
			case "de_header":
				if t.Samples != 1 {
					return false
				}
			case "stream_clock_ms", "command_packets", "commands", "command_target":
				if t.Readable && !stream {
					return false
				}
			case "terrain":
				if t.Readable && (r.Key.Build != 188329 || r.Key.SaveCode != 0x44e666) {
					return false
				}
			default:
				if t.Readable || stateSources[t.Name] == "" {
					return false
				}
			}
		} else if t.Provider != stateReader || t.Source == "" || stateSources[t.Name] != t.Source ||
			(t.Name == "visibility" && t.Readable) {
			return false
		}
	}
	if raw {
		return len(seen) == len(stateSources)+3 && seen["de_header"] &&
			(!seen["commands"] || seen["command_packets"]) && (!seen["command_target"] || seen["commands"])
	}
	return len(seen) == len(stateSources) && seen["world"]
}

func validSamples(t Track) bool {
	if t.Samples < 0 || t.Readable != (t.Samples > 0) || t.FirstMS < -1 ||
		t.LastMS < t.FirstMS || t.MinIntervalMS < 0 || t.MaxIntervalMS < t.MinIntervalMS {
		return false
	}
	if !t.Readable {
		return t.FirstMS == -1 && t.LastMS == -1 && len(t.Segments) == 0 &&
			len(t.Reasons) > 0 && len(t.Gaps) > 0 && t.MaxIntervalMS == 0
	}
	if t.Name == "de_header" || t.Name == "terrain" {
		return t.FirstMS == -1 && t.LastMS == -1 && t.MaxIntervalMS == 0
	}
	if t.FirstMS < 0 || len(t.Segments) == 0 {
		return false
	}
	left, prev := t.Samples, t.FirstMS
	for _, s := range t.Segments {
		if s.FirstMS < prev || s.LastMS < s.FirstMS || s.Samples <= 0 || s.Samples > left {
			return false
		}
		left -= s.Samples
		prev = s.LastMS
	}
	return t.Segments[0].FirstMS == t.FirstMS && prev == t.LastMS && left == 0
}
