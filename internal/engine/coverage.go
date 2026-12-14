package engine

import "slices"

// Check describes detector coverage. A no-hit is local to the imported tracks.
// It is never a claim that the tactic did not happen in the match.
type CheckResult struct {
	Topic, Status, Reason string
	Hits                  int
}

func coverage(x *Facts, counts map[string]int) []CheckResult {
	var out []CheckResult
	add := func(topic, missing string, tracks ...string) {
		c := CheckResult{Topic: topic, Status: "no_hit", Hits: counts[topic], Reason: "仅在可用记录中未命中本规则"}
		for _, key := range tracks {
			if x.Tracks[key] == 0 {
				missing = "缺少可用轨道 " + key
				break
			}
		}
		if missing != "" {
			c.Status = "unknown"
			c.Reason = missing
		}
		if c.Hits > 0 {
			c.Status = "observed"
			c.Reason = "记录满足判据，尚未证实战术意图"
		}
		out = append(out, c)
	}
	if x.Source == "recording" {
		for _, topic := range []string{"build_order", "research_order"} {
			why := ""
			if !slices.ContainsFunc(x.Events, func(e Event) bool { return e.Kind != "unknown" }) {
				why = "未解析出可识别的动作布局"
			}
			add(topic, why, "commands")
		}
	}
	for _, topic := range []string{"dual_range", "tower_observed"} {
		add(topic, "", "entities", "world")
	}
	add("garrison", "", "events")
	missing := ""
	if !slices.ContainsFunc(x.Events, func(e Event) bool { return e.Source == "commands" && e.Side > 0 }) {
		missing = "无法确认下令方"
	}
	add("cancel_build", missing, "commands", "events", "entities")
	for _, topic := range []string{"wood_low", "maxpop_zero", "military_drop"} {
		why := ""
		usable := slices.ContainsFunc(x.Frames, func(f Frame) bool {
			switch topic {
			case "wood_low":
				return f.Wood != nil && *f.Wood >= 0
			case "maxpop_zero":
				return f.MaxPopRaw != nil && f.Population != nil
			default:
				return f.Military != nil
			}
		})
		if !usable {
			why = "没有有效字段"
		}
		add(topic, why, "players", "world")
	}
	add("unclassified", "", "commands")
	add("player_decision", "没有按观察者核实的可见性与消息送达信息")
	add("population_block", "maxPop 语义未核实，不用于判定卡人口")
	out = append(out, CheckResult{Topic: "resource_denial", Status: "not_implemented", Reason: "未验证资源点控制和采集替代关系"})
	return out
}
