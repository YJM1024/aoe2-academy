package academy

import (
	"errors"
	"fmt"
	"io"
	"os"
	"slices"

	"github.com/YJM1024/aoe2-academy/internal/ingest"
	"github.com/YJM1024/aoe2-academy/internal/playback"
	"github.com/YJM1024/aoe2-academy/internal/recording"
)

// ViewerArchiveLimit bounds a compressed snapshot retained by the local viewer.
const ViewerArchiveLimit = 128 << 20

// SourceReport describes what was read, without assuming a command was executed.
// The digest identifies the import file set. RecordingSHA256 identifies only the
// raw recording, so the two must never be used interchangeably for pairing.
type SourceReport struct {
	Kind            string   `json:"kind"`
	Digest          string   `json:"source_set_sha256"`
	RecordingSHA256 string   `json:"recording_sha256,omitempty"`
	Build           uint32   `json:"build,omitempty"`
	SaveCode        string   `json:"save_code,omitempty"`
	Log             uint32   `json:"log_version,omitempty"`
	Capabilities    []string `json:"capabilities"`
	FirstMS         int64    `json:"first_ms"`
	LastMS          int64    `json:"last_ms"`
	EndVerified     bool     `json:"postgame_clock_verified"`
	Commands        *int     `json:"commands,omitempty"`
	Unknown         *int     `json:"unknown_commands,omitempty"`
	Windows         int      `json:"observed_windows"`
	Width           int      `json:"width"`
	Height          int      `json:"height"`
	Limitations     []string `json:"limitations"`
}

// Observations probes one immutable snapshot. Only SAGE inputs that actually
// decode into map, time and object observations may generate an archive.
func Observations(path string, dst io.Writer) (SourceReport, error) {
	s, err := ingest.Open(path)
	if err != nil {
		return SourceReport{}, err
	}
	defer s.Close()
	out := SourceReport{Kind: s.Format, Digest: s.Digest}
	if s.Format == "recording" {
		if dst != nil {
			return SourceReport{}, errors.New("普通录像没有可导出的实体观测轨道，使用 inspect 检查指令能力")
		}
		f, err := os.Open(s.Files["match.aoe2record"])
		if err != nil {
			return SourceReport{}, err
		}
		defer f.Close()
		rec, err := recording.Parse(f)
		if err != nil {
			return SourceReport{}, err
		}
		out.RecordingSHA256, out.Log, out.Build = rec.SourceSHA256, rec.LogVersion, rec.Build
		out.SaveCode = fmt.Sprintf("0x%06x", rec.SaveCode)
		out.Capabilities = slices.Clone(rec.Capabilities)
		out.LastMS, out.EndVerified = int64(rec.ClockMS), rec.Postgame
		count, unknown := len(rec.Timeline), 0
		for _, c := range rec.Timeline {
			if c.Kind == "unknown" {
				unknown++
			}
		}
		if slices.Contains(rec.Capabilities, "stream_clock_ms") {
			out.Commands, out.Unknown = &count, &unknown
		}
		out.Limitations = []string{"没有重演。指令坐标仅为目标，无法确认到达、动作或结果。"}
		if !rec.Postgame {
			out.Limitations = append(out.Limitations, "末时刻只表示已读取的范围，未核对终局。")
		}
		if !slices.Contains(rec.Capabilities, "stream_clock_ms") {
			out.Limitations = append(out.Limitations, "未识别可用的指令时钟。")
		}
		if _, err := f.Seek(0, io.SeekStart); err != nil {
			return SourceReport{}, err
		}
		if g, e := recording.InitialTerrain(f); e == nil {
			out.Width, out.Height = g.Width, g.Height
			out.Capabilities = append(out.Capabilities, "initial_terrain")
		} else {
			out.Limitations = append(out.Limitations, "无法独立核验开局地形。")
		}
		return out, nil
	}
	t, err := playback.Open(s.Root)
	if err != nil {
		return SourceReport{}, err
	}
	i := t.Info()
	out.Width, out.Height, out.Windows = i.Width, i.Height, i.Frames
	out.FirstMS, out.LastMS = i.FirstMS, i.LastMS
	out.Capabilities = []string{"terrain", "spectator_entity_observations"}
	out.Limitations = []string{"仅核对 SAGE 地图、时钟和旁观实体。未检查指令和经济，窗口之间的动作未知。"}
	if dst != nil {
		if err := t.WriteArchive(dst, s.Digest); err != nil {
			return SourceReport{}, err
		}
	}
	return out, nil
}
