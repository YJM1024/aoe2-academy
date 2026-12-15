package sage

import (
	"fmt"
	"maps"
	"slices"

	"github.com/YJM1024/aoe2-academy/internal/observation"
)

const maxGaps = 10_000

// Use independent clocks for event streams and fog tiles. Empty tracks are
// deliberately reported, including fields absent throughout an export.
var tracks = []struct{ name, source, precision string }{
	{"world", "world", "世界观察点，游戏毫秒"},
	{"players", "players", "世界窗，玩家原始数值"},
	{"events", "events", "事件原刻，游戏毫秒"},
	{"commands", "commands", "下令原刻，游戏毫秒"},
	{"command_target", "commands", "下令坐标 location1X/Y，float32"},
	{"entities", "entities", "世界窗及对象生命周期时刻，游戏毫秒"},
	{"position", "entities", "世界窗坐标 worldX/Y，float32"},
	{"facing", "entities", "世界窗朝向原值，float32"},
	{"action", "entities", "世界窗 currentAction.type 原码"},
	{"action_start", "entities", "观察窗与 currentAction.startTime 原值，单位未核"},
	{"action_stop", "entities", "观察窗与 currentAction.stopTime 原值，单位未核"},
	{"interruption", "entities", "观察窗与 currentAction.interrupted 原值"},
	{"terrain", "map", "静态地块原码"},
	{"fow_mask", "fow", "独立游戏毫秒，地块掩码原值"},
	{"visibility", "fow", "玩家可见范围未验证"},
}

type hit struct {
	at          int64
	window, row int
	count       int64
}
type series struct{ points []hit }

func (d *decoder) hit(name string) {
	s := d.series[name]
	n := len(s.points)
	if n == 0 || s.points[n-1].at != d.at {
		s.points = append(s.points, hit{d.at, d.win, d.row, 1})
		d.pointCount++
	} else {
		s.points[n-1].count++
	}
}

func (d *decoder) gap(track, reason string) {
	d.report.Gaps = append(d.report.Gaps, observation.Gap{Track: track, Reason: reason, Window: d.win, Row: d.row, FirstMS: d.at, LastMS: d.at})
}

// Another player's row, or a frame created from an entity, supplies no
// evidence about this player's resources. Report only the missing windows.
func (d *decoder) playerGap(side, first, last int) {
	d.missingWindows("players", fmt.Sprintf("玩家 %d ", side), first, last)
}

func (d *decoder) missingWindows(track, prefix string, first, last int) {
	if first > last {
		return
	}
	d.report.Gaps = append(d.report.Gaps, observation.Gap{
		Track: track, Reason: fmt.Sprintf("%s在世界窗 %d..%d 无实测点", prefix, first, last),
		FirstMS: d.facts.Clock[first], LastMS: d.facts.Clock[last], Window: first,
	})
}

func (d *decoder) fullGap(track, reason string) {
	g := observation.Gap{Track: track, Reason: reason, Window: -1, FirstMS: -1, LastMS: -1}
	if t := d.series[track].points; len(t) > 0 {
		g.FirstMS, g.LastMS = t[0].at, t[len(t)-1].at
	} else if len(d.facts.Clock) > 0 {
		g.FirstMS, g.LastMS = d.facts.Clock[0], d.facts.Clock[len(d.facts.Clock)-1]
	}
	d.report.Gaps = append(d.report.Gaps, g)
}

func (d *decoder) columnGaps() {
	for _, i := range d.missing {
		switch key := d.names[i]; key {
		case "insideObjId":
			d.fullGap("position", "缺少 insideObjId，无法核实装载状态")
		case "built", "currentProductionQueueAction.objId", "currentProductionQueueAction.workDone", "state", "worldZ", "lastSeen.list.element":
			d.fullGap("entities", "缺少 "+key+" 列")
		case "currentAction.state", "currentAction.targetId", "currentAction.targetX", "currentAction.targetY", "currentAction.targetZ", "currentAction.timer", "currentAction.sage:modelType":
			d.fullGap("action", "缺少 "+key+" 列")
		case "facing":
			d.fullGap("facing", "缺少 facing 列，不能从位移推定朝向")
		case "currentAction.type":
			d.fullGap("action", "缺少 currentAction.type 列")
		case "currentAction.startTime":
			d.fullGap("action_start", "缺少 currentAction.startTime 列")
		case "currentAction.stopTime":
			d.fullGap("action_stop", "缺少 currentAction.stopTime 列")
		case "currentAction.interrupted":
			d.fullGap("interruption", "缺少 currentAction.interrupted 列，改令执行情况未知")
		case "location2X", "location2Y", "extend", "reset", "action", "orderType", "sequence", "humanOrder", "controlHeld", "instant", "targetIds.list.element", "waypoints.list.element":
			d.fullGap("commands", "缺少 "+key+" 列")
		}
	}
}

// A step greater than twice the lower median of observed positive clock
// differences flags a *possible* break. No nominal rate is assumed. Event
// and command silence is never treated as a missing periodic observation.
func cadence(points []hit) int64 {
	if len(points) < 2 {
		return 0
	}
	steps := make([]int64, 0, len(points)-1)
	for i, p := range points[1:] {
		steps = append(steps, p.at-points[i].at)
	}
	slices.Sort(steps)
	return steps[(len(steps)-1)/2]
}

func (d *decoder) summarize() error {
	for _, side := range slices.Sorted(maps.Keys(d.lastPlayerWindow)) {
		d.playerGap(side, d.lastPlayerWindow[side]+1, len(d.facts.Clock)-1)
		if len(d.report.Gaps) > maxGaps {
			return &observation.Issue{Table: "players", Window: -1, EndWindow: -1, FirstMS: -1, LastMS: -1, Reason: "too many gaps"}
		}
	}
	worldStep := cadence(d.series["world"].points)
	for _, spec := range tracks {
		t := observation.Track{Source: spec.source, Precision: spec.precision, FirstMS: -1, LastMS: -1}
		points := d.series[spec.name].points
		if spec.source == "entities" && len(points) > 0 {
			// A track may cover only part of the world clock. The absence of
			// an action observation does not establish that an object was idle.
			d.missingWindows(spec.name, "", 0, points[0].window-1)
			d.missingWindows(spec.name, "", points[len(points)-1].window+1, len(d.facts.Clock)-1)
		}
		if len(points) == 0 && !slices.ContainsFunc(d.report.Gaps, func(g observation.Gap) bool { return g.Track == spec.name }) {
			reason := "原表无可核实的观测点"
			if d.src.Files[spec.source+".parquet"] == "" {
				reason = "缺少 " + spec.source + " 表"
			}
			if spec.name == "visibility" {
				reason = "地块掩码和 lastSeen 不能确认玩家当时可见范围"
			}
			if spec.name == "interruption" {
				reason = "无动作中断或改令执行证据，下令记录独立保留"
			}
			d.fullGap(spec.name, reason)
		}
		step := worldStep
		switch spec.source {
		case "fow":
			step = cadence(points)
		case "commands", "events":
			step = 0
		}
		for i, p := range points {
			if spec.name == "terrain" {
				t.Samples = p.count
				continue
			}
			split := false
			if i > 0 {
				prev := points[i-1]
				gap := observation.Gap{Track: spec.name, FirstMS: prev.at, LastMS: p.at, Window: p.window, Row: p.row}
				switch {
				case (spec.source == "entities" || spec.source == "players") && p.window > prev.window+1:
					gap.Window = prev.window + 1
					gap.Reason = "中间世界窗无该轨实测点"
				case step > 0 && p.at-prev.at > 2*step:
					gap.Reason = "相邻实测间隔超过时钟正间隔下中位数的两倍，标为可疑断段"
				}
				if gap.Reason != "" {
					split = true
					d.report.Gaps = append(d.report.Gaps, gap)
				}
			}
			if spec.name == "fow_mask" && d.facts.Tracks["map"] > 0 && p.count != d.facts.Tracks["map"] {
				d.report.Gaps = append(d.report.Gaps, observation.Gap{Track: spec.name, Reason: "同刻掩码行数与地图地块数不一致", FirstMS: p.at, LastMS: p.at, Window: -1, Row: p.row})
			}
			if len(d.report.Gaps) > maxGaps {
				return &observation.Issue{Table: spec.source, Row: p.row, Window: p.window, EndWindow: p.window, FirstMS: p.at, LastMS: p.at, Reason: "too many gaps"}
			}
			t.AddSamples(p.at, p.count, split)
		}
		d.report.Tracks[spec.name] = t
	}
	return nil
}
