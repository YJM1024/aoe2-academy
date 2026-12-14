package engine

import (
	"cmp"
	"crypto/sha256"
	"encoding/json"
	"errors"
	"fmt"
	"slices"
)

// A layer in the spectator study is a projection, never a new source of facts.
// Action and Pattern IDs are scoped to the match. Candidate IDs remain usable
// by the existing clip and point-explanation commands.
const StudyVersion = "study/1"

type Finding struct {
	ID, Layer, Kind, Status, Text string
	Side                          int
	Start, End                    int64
	Inputs                        []string
	Priority                      int
}
type Hierarchy struct {
	Match, Version, View, Provider    string
	Mock                              bool
	Findings                          []Finding
	Counts                            map[string]int
	ReviewedPatterns, UnlinkedActions int
	Limits                            []string
}

func findingID(match string, n Finding) string {
	data, _ := json.Marshal([]any{match, n.Layer, n.Kind, n.Side, n.Start, n.End, n.Inputs})
	return fmt.Sprintf("%x", sha256.Sum256(data))[:24]
}

func byMoment(a, b Finding) int {
	return cmp.Or(cmp.Compare(a.Start, b.Start), cmp.Compare(a.Side, b.Side), cmp.Compare(a.ID, b.ID))
}

// A mock disposition records every pattern, including singletons and unclear
// cases. A matching rule is a lead, never a claim of intent.
func reviewPattern(p Pattern) (string, string, int) {
	switch p.Kind {
	case "repeat_build", "repeat_queue", "repeat_trade", "repeat_research", "repeat_rally":
		return "candidate", "连续下达至少三条同类指令，相邻间隔不超过五秒。执行情况待核。", 35
	case "parallel_production", "parallel_progress":
		return "candidate", "多处生产任务出现重叠，需核对任务类型、实际产出和持续时间。", 65
	case "synchronized_garrison":
		return "candidate", "多个驻扎行为时间接近，尚不能判断动机。", 55
	case "cancel_build":
		return "candidate", "出现施工取消证据，需结合当时限制判断原因。", 60
	case "task_reset":
		return "candidate", "生产进度发生变化，需核对是否更换任务或完成生产。", 40
	default:
		return "unresolved", "保留行为与来源，暂无可核实的战术解释。", 10
	}
}

func aggregate(match, layer, kind, note string, group []Finding) Finding {
	n := Finding{Layer: layer, Kind: kind, Text: note, Status: "hypothesis", Start: group[0].Start, Side: group[0].Side}
	for _, c := range group {
		n.Inputs = append(n.Inputs, c.ID)
		n.End = max(n.End, c.End)
		n.Priority = max(n.Priority, c.Priority)
	}
	n.ID = findingID(match, n)
	return n
}

// Consecutive windows may overlap; they express proximity only. Use a running
// maximum so nested, short actions do not split one long episode.
func episodes(match string, points []Finding) []Finding {
	var result []Finding
	for i := 0; i < len(points); {
		j, end := i+1, points[i].End
		for j < len(points) && points[j].Start-end <= 15000 {
			end = max(end, points[j].End)
			j++
		}
		if j-i > 1 {
			result = append(result, aggregate(match, "L4", "nearby", "同方线索重叠或相隔不超过 15 秒，是否配合待核。", points[i:j]))
		}
		i = j
	}
	return result
}

func MockHierarchy(r *Report, b BehaviorSet) (Hierarchy, error) {
	if r == nil || r.Summary.View != "spectator" {
		return Hierarchy{}, errors.New("expected spectator report")
	}
	h := Hierarchy{Match: r.Summary.Match, Version: StudyVersion, View: "spectator", Provider: "offline-study-v1", Mock: true,
		Counts: map[string]int{"L0": r.Summary.Audit.Events, "L1": len(b.Actions), "L2": len(b.Patterns), "L3": 0, "L4": 0, "L5": 0, "L6": 0, "L7": 0},
		Limits: append(slices.Clone(r.Summary.Limits), b.Limits...)}
	h.Limits = append(h.Limits, "L0 仅统计事件和指令。上层为离线模拟，时间邻近、重复出现均不能证明因果、意图或胜负。")
	players := map[int][]Phase{}
	for _, p := range r.Summary.Players {
		players[p.Side] = p.Phases
	}
	var points []Finding
	for _, c := range r.Candidates {
		status := "candidate"
		if c.Kind == "unclassified" {
			status = "unresolved"
		}
		points = append(points, Finding{ID: "point/" + c.ID, Layer: "L3", Kind: c.Kind, Status: status, Side: c.Side, Start: c.Start, End: c.End, Text: c.Note, Inputs: []string{"evidence/" + c.ID}, Priority: c.Priority})
	}
	actionUse := map[string]bool{}
	for _, p := range b.Patterns {
		status, msg, score := reviewPattern(p)
		n := Finding{Layer: "L3", Kind: p.Kind, Status: status, Text: msg, Side: p.Side, Start: p.Start, End: p.End, Priority: score, Inputs: []string{"pattern/" + p.ID}}
		n.ID = findingID(h.Match, n)
		points = append(points, n)
		h.ReviewedPatterns++
		for _, id := range p.ActionIDs {
			actionUse[id] = true
		}
	}
	h.UnlinkedActions = len(b.Actions) - len(actionUse)
	slices.SortFunc(points, byMoment)
	eligible := map[int][]Finding{}
	type moment struct {
		side       int
		kind       string
		start, end int64
	}
	seen := map[moment]bool{}
	for _, n := range points {
		if n.Side <= 0 || n.Side > 8 {
			continue
		}
		if _, ok := players[n.Side]; !ok {
			players[n.Side] = nil
		}
		k := moment{n.Side, n.Kind, n.Start, n.End}
		if n.Status == "candidate" && !seen[k] {
			seen[k] = true
			eligible[n.Side] = append(eligible[n.Side], n)
		}
	}
	h.Findings = points
	for side := 1; side <= 8; side++ {
		phases, ok := players[side]
		if !ok {
			continue
		}
		group := eligible[side]
		combos := episodes(h.Match, group)
		h.Findings = append(h.Findings, combos...)
		// Group repeated episode types, not raw button presses.
		repeated := map[string][]Finding{}
		types := map[string]string{}
		for _, p := range group {
			types[p.ID] = p.Kind
		}
		for _, n := range combos {
			seen := map[string]bool{}
			for _, id := range n.Inputs {
				k := types[id]
				if !seen[k] {
					repeated[k] = append(repeated[k], n)
					seen[k] = true
				}
			}
		}
		var advanced []Finding
		for k, seq := range repeated {
			if len(seq) < 2 {
				continue
			}
			advanced = append(advanced, aggregate(h.Match, "L5", "repeated/"+k, fmt.Sprintf("%d 组时间分离的行动含有相同线索，可能存在重复投入。", len(seq)), seq))
		}
		slices.SortFunc(advanced, byMoment)
		h.Findings = append(h.Findings, advanced...)
		var stageNodes []Finding
		if len(phases) == 0 {
			phases = []Phase{{Age: -1, Start: r.Summary.Start, End: r.Summary.End}}
		}
		for _, p := range phases {
			stage := Finding{Layer: "L6", Kind: fmt.Sprintf("age/%d", p.Age), Side: side, Start: p.Start, End: p.End, Status: "unknown", Text: "缺少可归纳的阶段证据。"}
			for _, list := range [][]Finding{group, combos, advanced} {
				for _, n := range list {
					if n.End >= p.Start && n.End <= p.End {
						stage.Inputs = append(stage.Inputs, n.ID)
						if n.Priority > stage.Priority {
							stage.Priority = n.Priority
							stage.Text = "本段优先复查 " + n.Kind + "，目标和其他可行选择尚待判断。"
							stage.Status = "hypothesis"
						}
					}
				}
			}
			stage.ID = findingID(h.Match, stage)
			stageNodes = append(stageNodes, stage)
		}
		h.Findings = append(h.Findings, stageNodes...)
		overall := aggregate(h.Match, "L7", "review", fmt.Sprintf("按 %d 段观测整理，%d 条有名线索、%d 组邻近行动、%d 种重复组合。未推定胜因。", len(stageNodes), len(group), len(combos), len(advanced)), stageNodes)
		if len(group) == 0 {
			overall.Status = "unknown"
		}
		h.Findings = append(h.Findings, overall)
	}
	for _, n := range h.Findings {
		h.Counts[n.Layer]++
	}
	return h, VerifyHierarchy(r, b, h)
}

func VerifyHierarchy(r *Report, b BehaviorSet, h Hierarchy) error {
	if r == nil || r.Summary.View != "spectator" || h.Match != r.Summary.Match || !h.Mock || h.View != "spectator" || h.Provider != "offline-study-v1" || h.Version != StudyVersion {
		return errors.New("untrusted study identity")
	}
	counts := map[string]int{"L0": r.Summary.Audit.Events, "L1": len(b.Actions), "L2": len(b.Patterns), "L3": 0, "L4": 0, "L5": 0, "L6": 0, "L7": 0}
	final := map[int]int{}
	for _, p := range r.Summary.Players {
		final[p.Side] = 0
	}
	actions := map[string]int{}
	used := map[string]bool{}
	for _, a := range b.Actions {
		if _, dup := actions[a.ID]; a.ID == "" || dup || len(a.Evidence) == 0 {
			return errors.New("duplicate action")
		}
		actions[a.ID] = a.Side
	}
	sources := map[string]Finding{}
	for _, p := range b.Patterns {
		key := "pattern/" + p.ID
		if len(p.ActionIDs) == 0 || len(p.Evidence) == 0 || p.ID == "" || sources[key].ID != "" {
			return errors.New("duplicate pattern")
		}
		for _, id := range p.ActionIDs {
			used[id] = true
			if side, ok := actions[id]; !ok || side != p.Side {
				return errors.New("dangling action reference")
			}
		}
		sources[key] = Finding{ID: key, Layer: "L2", Kind: p.Kind, Side: p.Side, Start: p.Start, End: p.End}
	}
	for _, c := range r.Candidates {
		key := "evidence/" + c.ID
		sources[key] = Finding{ID: key, Layer: "L2", Kind: c.Kind, Side: c.Side, Start: c.Start, End: c.End}
	}
	required := len(sources)
	for _, n := range h.Findings {
		if n.ID == "" || sources[n.ID].ID != "" || n.Start < 0 || n.End < n.Start || !slices.Contains([]string{"L3", "L4", "L5", "L6", "L7"}, n.Layer) {
			return fmt.Errorf("bad node %s", n.ID)
		}
		if len(n.Inputs) == 0 && !(n.Layer == "L6" && n.Status == "unknown") {
			return errors.New("missing evidence")
		}
		counts[n.Layer]++
		if n.Layer == "L3" && n.Side >= 1 && n.Side <= 8 {
			final[n.Side] += 0
		}
		if n.Layer == "L7" {
			if _, ok := final[n.Side]; !ok {
				return errors.New("unknown player")
			}
			final[n.Side]++
		}
		seen := map[string]bool{}
		for _, id := range n.Inputs {
			if seen[id] {
				return errors.New("duplicate evidence")
			}
			seen[id] = true
			src, ok := sources[id]
			if !ok || src.Side != n.Side || src.End > n.End || src.Layer >= n.Layer {
				return fmt.Errorf("invalid input %s → %s", id, n.ID)
			}
			if n.Layer == "L3" {
				if len(n.Inputs) != 1 || src.Layer != "L2" || src.Kind != n.Kind || src.Start != n.Start || src.End != n.End {
					return errors.New("inconsistent first pass")
				}
				delete(sources, id)
				required--
			} else if src.Layer == "L2" {
				return errors.New("unchecked input")
			}
		}
		sources[n.ID] = n
	}
	for _, n := range final {
		if n != 1 {
			return errors.New("missing or duplicate review")
		}
	}
	for k, n := range counts {
		if got, ok := h.Counts[k]; !ok || got != n {
			return errors.New("inconsistent layer count")
		}
	}
	if len(h.Counts) != len(counts) || len(actions)-len(used) != h.UnlinkedActions || required != 0 || h.ReviewedPatterns != len(b.Patterns) {
		return errors.New("incomplete review coverage")
	}
	return nil
}
