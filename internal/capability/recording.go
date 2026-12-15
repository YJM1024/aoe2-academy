package capability

import (
	"fmt"
	"slices"
	"strings"

	"github.com/YJM1024/aoe2-academy/internal/observation"
	"github.com/YJM1024/aoe2-academy/internal/recording"
)

func rawTrack(name, label, precision string) Track {
	return newTrack(name, label, "recording", rawReader, precision)
}

// FromRecording consumes an actual DE parse result. It never guesses the
// stream layout from the rounded save version or from a nearby build.
func FromRecording(rec recording.Report) Report {
	if !validDigest(rec.SourceSHA256) || rec.LogVersion != 5 || rec.HeaderBytes <= 8 ||
		rec.Build == 0 || rec.SaveCode == 0 {
		return Report{}
	}
	stream := recording.SupportsStream(rec.Build, rec.SaveCode)
	expected := []string{"de_header"}
	if stream {
		expected = append(expected, "stream_clock_ms")
		if len(rec.Timeline) > 0 {
			expected = append(expected, "command_packets")
		}
	}
	if !slices.Equal(rec.Capabilities, expected) ||
		(!stream && (rec.Syncs != 0 || rec.ClockMS != 0 || rec.Postgame || len(rec.Timeline) > 0)) {
		return Report{}
	}
	k := newKey("recording", "aoe2record")
	k.Build, k.SaveCode = rec.Build, rec.SaveCode
	r := newReport(k)
	r.PostgameClockVerified = rec.Postgame
	r.Reasons = append(r.Reasons, "普通录像仅核对已读内容。下令目标不证明到达、动作或结果，时钟核对不证明终局状态。")
	header := rawTrack("de_header", "录像头", "原始构建号与定点存档码，未作版本取整")
	header.Samples = 1
	r.add(header)
	clock := rawTrack("stream_clock_ms", "指令流时钟", "同步记录的游戏毫秒增量，首段从零点起算")
	if rec.Syncs > 0 {
		clock.Samples, clock.FirstMS, clock.LastMS = int64(rec.Syncs), 0, int64(rec.ClockMS)
		clock.MinIntervalMS, clock.MaxIntervalMS = int64(rec.MinIntervalMS), int64(rec.MaxIntervalMS)
		clock.Segments = append(clock.Segments, Segment{0, clock.LastMS, clock.Samples})
	}
	packets := rawTrack("command_packets", "原始指令包", "含未知指令，每包保留游戏毫秒与原件字节位置")
	commands := rawTrack("commands", "已读指令", "按已识别布局和原始顺序逐条计数，间隔为游戏毫秒")
	targets := rawTrack("command_target", "指令落点", "指令中的二维浮点目标坐标，时间为游戏毫秒")
	// Unknown packets split interpreted segments, including same-tick ties.
	var packetPoints, commandPoints, targetPoints observation.Track
	var splitCommands, splitTargets bool
	for i, c := range rec.Timeline {
		at := int64(c.TimeMS)
		if c.TimeMS > rec.ClockMS || at < packetPoints.LastMS || c.Offset < rec.HeaderBytes || c.Length <= 0 || c.Kind == "" {
			return Report{}
		}
		packetPoints.Add(at, false)
		if c.Kind == "unknown" {
			g := Gap{FirstMS: at, LastMS: at, Window: -1, Row: i + 1, ByteStart: c.Offset,
				ByteEnd: c.Offset + c.Length, Code: "unknown_action_or_layout", Reason: "指令或布局未知，保留原包。"}
			commands.Gaps = append(commands.Gaps, g)
			targets.Gaps = append(targets.Gaps, g)
			splitCommands, splitTargets = true, true
			continue
		}
		commandPoints.Add(at, splitCommands)
		splitCommands = false
		if c.Position != nil {
			targetPoints.Add(at, splitTargets)
			splitTargets = false
		}
	}
	packets.setSamples(packetPoints)
	commands.setSamples(commandPoints)
	targets.setSamples(targetPoints)
	if targets.Samples > 0 {
		targets.Reasons = append(targets.Reasons, "指令落点不能用于确定单位的实际位置。")
	} else if stream {
		targets.Reasons = append(targets.Reasons, "已读指令中没有可核对的落点。")
	}
	if len(commands.Gaps) > 0 {
		reason := fmt.Sprintf("有 %d 个指令包无法解释，详见各时刻和字节范围。", len(commands.Gaps))
		commands.Reasons = append(commands.Reasons, reason)
		targets.Reasons = append(targets.Reasons, reason)
	}
	if !rec.Postgame {
		g := prefixGap(rec, stream)
		r.Reasons = append(r.Reasons, g.Reason)
		for _, t := range []*Track{&clock, &packets, &commands, &targets} {
			t.Gaps = append(t.Gaps, g)
			t.Reasons = append(t.Reasons, g.Reason)
		}
	}
	r.add(clock)
	r.add(packets)
	for _, spec := range stateTracks {
		switch spec.name {
		case "commands":
			r.add(commands)
		case "command_target":
			r.add(targets)
		case "terrain":
			t := rawTrack(spec.name, spec.label, "仅章首地形编号与高度，每格一条")
			if m := rec.InitialMap; m != nil && m.Width > 0 && m.Height > 0 {
				t.Samples = int64(m.Width) * int64(m.Height)
				t.Reasons = append(t.Reasons, "仅核对初始地形，后续地图变化未知。")
			} else {
				t.Reasons = append(t.Reasons, "未能独立核对初始地形。")
			}
			r.add(t)
		default:
			t := rawTrack(spec.name, spec.label, "未知")
			const reason = "当前录像解析器没有读取这项世界状态。"
			t.Reasons = append(t.Reasons, reason)
			if clock.Samples > 0 {
				t.Gaps = append(t.Gaps, Gap{Code: "no_state_observation", Reason: reason,
					FirstMS: clock.FirstMS, LastMS: clock.LastMS, Window: -1})
			}
			r.add(t)
		}
	}
	if !validTracks(r) {
		return Report{}
	}
	return r
}

func prefixGap(rec recording.Report, stream bool) Gap {
	g := Gap{Window: -1, FirstMS: int64(rec.ClockMS), LastMS: -1,
		Code: "eof_without_postgame", Reason: "未核对终局时钟，记录仅覆盖已读前缀。"}
	if !stream {
		g.FirstMS, g.Code, g.Reason = -1, "unverified_build_or_save", "构建与原始存档码组合未验证，仅可读录像头。"
	}
	for _, raw := range rec.Gaps {
		if stream && strings.HasPrefix(raw.Reason, "unsupported_operation_") {
			g.Code, g.Reason = raw.Reason, "遇到长度未知的记录，已停止解析，后续时段未知。"
		}
		if raw.Reason == g.Code {
			g.ByteStart, g.ByteEnd = raw.Start, raw.End
			break
		}
	}
	return g
}
