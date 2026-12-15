package capability

import "github.com/YJM1024/aoe2-academy/internal/observation"

// Stable order keeps the terminal and JSON inventories comparable. The same
// names are used for explicitly missing state tracks on command-only logs.
var stateTracks = []struct{ name, label, source string }{
	{"world", "世界时钟", "world"},
	{"players", "玩家状态", "players"},
	{"commands", "已读指令", "commands"},
	{"command_target", "指令落点", "commands"},
	{"events", "事件", "events"},
	{"entities", "实体记录", "entities"},
	{"position", "实际位置观测", "entities"},
	{"facing", "朝向观测", "entities"},
	{"action", "动作观测", "entities"},
	{"action_start", "动作开始", "entities"},
	{"action_stop", "动作停止", "entities"},
	{"interruption", "动作中断", "entities"},
	{"terrain", "静态地形", "map"},
	{"fow_mask", "地块掩码", "fow"},
	{"visibility", "玩家视野", "fow"},
}

var stateSources = func() map[string]string {
	sources := make(map[string]string, len(stateTracks))
	for _, track := range stateTracks {
		sources[track.name] = track.source
	}
	return sources
}()

// Keep the importers' discrete timing semantics when projecting their data
// into the support protocol. Do not share mutable slices with a decoder.
func (t *Track) setSamples(s observation.Track) {
	if s.Samples == 0 {
		return
	}
	t.Samples, t.FirstMS, t.LastMS = s.Samples, s.FirstMS, s.LastMS
	t.MinIntervalMS, t.MaxIntervalMS = s.MinIntervalMS, s.MaxIntervalMS
	t.Segments = make([]Segment, len(s.Segments))
	for i, seg := range s.Segments {
		t.Segments[i] = Segment(seg)
	}
}

// FromState accepts a freshly observed SAGE inventory with its in-memory
// projection. A serialized inventory alone cannot stand in for that read.
// The current export schema supplies no verified game-version or rule binding.
func FromState(o *observation.Report) Report {
	if o == nil || o.Format != "sage" || o.Facts == nil || o.Facts.Source != "sage" ||
		!validDigest(o.Facts.ID) || len(o.Facts.Clock) == 0 || o.Build != 0 || o.SaveCode != 0 ||
		o.Mode != "" || o.Mod != "" || o.Platform != "" || o.Rules != "" {
		return Report{}
	}
	for name, t := range o.Tracks {
		if t.Source == "" || t.Source != stateSources[name] || t.Samples < 0 || t.Samples > o.Facts.Tracks[t.Source] {
			return Report{}
		}
	}
	world := o.Tracks["world"]
	clock := o.Facts.Clock
	if world.Samples != int64(len(clock)) || world.FirstMS != clock[0] || world.LastMS != clock[len(clock)-1] {
		return Report{}
	}
	gaps := make(map[string][]Gap)
	for _, g := range o.Gaps {
		if stateSources[g.Track] == "" || g.Reason == "" {
			return Report{}
		}
		gaps[g.Track] = append(gaps[g.Track], Gap{Reason: g.Reason, FirstMS: g.FirstMS,
			LastMS: g.LastMS, Window: g.Window, Row: g.Row})
	}
	r := newReport(newKey("sage", "sage"))
	r.Reasons = append(r.Reasons, "第三方导出表只证明已读取的离散观测。构建与存档码均未核实，窗口间的变化未知。")
	for _, spec := range stateTracks {
		t := newTrack(spec.name, spec.label, spec.source, stateReader, "未知")
		if s, ok := o.Tracks[spec.name]; ok {
			t.setSamples(s)
			if s.Precision != "" {
				t.Precision = s.Precision
			}
		}
		if len(gaps[t.Name]) > 0 {
			t.Gaps = gaps[t.Name]
			t.Reasons = append(t.Reasons, t.Gaps[0].Reason)
		}
		switch t.Name {
		case "command_target":
			t.Reasons = append(t.Reasons, "落点只表示下令目标，不能证明到达。")
		case "visibility", "fow_mask":
			t.Reasons = append(t.Reasons, "地块掩码不足以核对玩家在当时实际看到的信息。")
		}
		r.add(t)
	}
	if !validTracks(r) {
		return Report{}
	}
	return r
}
