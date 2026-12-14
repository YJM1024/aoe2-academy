package engine

import (
	"cmp"
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"slices"
	"sort"
)

const Rules = "de-observations-v4"

type Summary struct {
	Match, Rules, View string
	Start, End         int64
	Tracks             map[string]int64
	Limits             []string
	Players            []Player
	CandidateCounts    map[string]int
	Coverage           []CheckResult
	Audit              Audit
}
type Player struct {
	Side, Frames, Commands, Buildings, CompletedTechs int
	Phases                                            []Phase
}
type Phase struct {
	Age                                                     int
	Start, End                                              int64
	Observations                                            int
	Food, Wood, Gold, Stone, Population, Civilian, Military *float32
}
type Report struct {
	Summary    Summary
	Candidates []Candidate
	Samples    []Sample
}
type Ref struct {
	Source string
	Row    int // One-based source row, or zero-based world window for "frame".
	At     int64
}
type Candidate struct {
	ID, Kind, Path string
	Side           int
	Start, End     int64 // First and last observed evidence, not inferred continuous duration.
	Priority       int
	Note           string
	Entities       []int `json:",omitempty"`
	Evidence       []Ref
}

func row(e Event) Ref   { return Ref{e.Source, e.Row, e.At} }
func frame(f Frame) Ref { return Ref{"frame", f.Window, f.At} }
func (r *Report) add(c Candidate) {
	c.ID = ""
	identity, _ := json.Marshal([]any{r.Summary.Match, c.Kind, c.Side, c.Start, c.Entities, c.Evidence[0]})
	c.ID = fmt.Sprintf("%x", sha256.Sum256(identity))[:24]
	r.Candidates = append(r.Candidates, c)
	r.Summary.CandidateCounts[c.Kind]++
}
func Analyze(x *Facts) (*Report, error) {
	return AnalyzeCached(x, nil)
}

func AnalyzeCached(x *Facts, cache PartCache) (*Report, error) {
	x, err := x.Ordered()
	if err != nil {
		return nil, err
	}
	a := clockAudit(x.Clock)
	a.Observations = len(x.Frames)
	a.Events = len(x.Events)
	r := &Report{Summary: Summary{Match: x.ID, Rules: Rules, View: "spectator", End: x.CommandEnd, Tracks: x.Tracks, Limits: slices.Clone(x.Gaps), CandidateCounts: map[string]int{}, Audit: a}}
	if len(x.Clock) > 0 {
		r.Summary.Start = x.Clock[0]
		r.Summary.End = x.Clock[len(x.Clock)-1]
	}
	if x.Source == "recording" {
		counts := map[int]int{}
		for _, e := range x.Events {
			counts[e.Side]++
		}
		for side := 1; side <= 8; side++ {
			if counts[side] > 0 {
				r.Summary.Players = append(r.Summary.Players, Player{Side: side, Commands: counts[side]})
			}
		}
	}
	if len(x.Events) > 0 {
		r.Summary.End = max(r.Summary.End, x.Events[len(x.Events)-1].At)
	}
	limit := gapLimit(a)
	err = deriveParts(x, r, cache, limit)
	if err != nil {
		return nil, err
	}
	r.Summary.Audit.Retained = len(r.Samples)
	r.Summary.Coverage = coverage(x, r.Summary.CandidateCounts)
	slices.SortFunc(r.Candidates, func(a, b Candidate) int {
		return cmp.Or(cmp.Compare(a.Start, b.Start), cmp.Compare(a.Side, b.Side), cmp.Compare(a.ID, b.ID))
	})
	if _, err := Verify(x, r); err != nil {
		return nil, err
	}
	if len(r.Summary.Audit.AdaptiveMissed) > 0 {
		return nil, fmt.Errorf("sampling lost a protected boundary")
	}
	return r, nil
}

func deriveParts(x *Facts, r *Report, cache PartCache, limit int64) error {
	events, err := resolve(cache, x.ID, "events", eventVersion, []any{x.Source, x.Clock, x.Events, x.Transients}, func(p *Part) {
		p.Focus = map[int][]int64{}
		p.Output.analyzeEvents(x, p.Focus)
	})
	if err != nil {
		return err
	}
	r.merge(events)
	for i := 0; i < len(x.Frames); {
		side := x.Frames[i].Side
		j := i + 1
		for j < len(x.Frames) && x.Frames[j].Side == side {
			j++
		}
		var deps []Event
		if cache != nil {
			deps = playerDependencies(x.Frames[i:j], x.Events)
		}
		part, err := resolve(cache, x.ID, fmt.Sprintf("player/%d", side), playerVersion,
			[]any{limit, x.Tracks["entities"] > 0, x.Frames[i:j], events.Focus[side], deps}, func(p *Part) {
				p.Output.analyzePlayer(x, x.Frames[i:j], slices.Clone(events.Focus[side]), limit)
			})
		if err != nil {
			return err
		}
		r.merge(part)
		i = j
	}
	return nil
}

func (r *Report) analyzePlayer(x *Facts, fs []Frame, focus []int64, limit int64) {
	p := Player{Side: fs[0].Side, Frames: len(fs)}
	for _, e := range x.Events {
		if e.Side != p.Side {
			continue
		}
		switch {
		case e.Source == "commands":
			p.Commands++
		case e.Kind == "lifeCycle" && e.Tag == "constructed":
			p.Buildings++
		case e.Kind == "techStatus" && e.Tag == "completed":
			p.CompletedTechs++
		}
	}
	s := make([]signals, len(fs))
	towers := map[int]bool{}
	for i, f := range fs {
		s[i] = measure(f, x.Tracks["entities"] > 0)
		split := i > 0 && gap(fs[i-1], f, limit)
		if split {
			r.Summary.Audit.Gaps++
		}
		if i == 0 || s[i].Stage != s[i-1].Stage || split {
			p.Phases = append(p.Phases, Phase{Start: f.At, Age: s[i].Stage})
		}
		phase := &p.Phases[len(p.Phases)-1]
		phase.Observations++
		phase.End = f.At
		phase.Food, phase.Wood, phase.Gold, phase.Stone = f.Food, f.Wood, f.Gold, f.Stone
		phase.Population, phase.Civilian, phase.Military = f.Population, f.Civilian, f.Military
		for _, b := range f.Sites {
			if b.Master == 79 && !towers[b.ID] {
				towers[b.ID] = true
				r.add(Candidate{Side: f.Side, Kind: "tower_observed", Path: "rule", Priority: 55, Start: f.At, End: f.At, Note: "首次观察到已建成的 79 号类型建筑。仅凭位置不能判断压制或防守。", Entities: []int{b.ID}, Evidence: []Ref{frame(f), {"entities", b.Row, f.At}}})
				focus = append(focus, f.At)
			}
		}
		if i > 0 && !split {
			prev := fs[i-1]
			if f.Military != nil && prev.Military != nil && *prev.Military-*f.Military >= 3 {
				r.add(Candidate{Side: f.Side, Kind: "military_drop", Path: "change", Priority: 75, Start: prev.At, End: f.At, Note: "相邻观测的军事人口下降至少 3，原因待核实。", Evidence: []Ref{frame(prev), frame(f)}})
				focus = append(focus, f.At)
			}
		}
	}
	segments := map[string][]span{
		"dual_range":  runs(fs, s, func(v signals) flag { return v.Pair }, limit),
		"wood_low":    runs(fs, s, func(v signals) flag { return v.Wood }, limit),
		"maxpop_zero": runs(fs, s, func(v signals) flag { return v.Space }, limit),
	}
	for name, spans := range segments {
		for j, u := range spans {
			f, end := fs[u.start], fs[u.end]
			c := Candidate{Kind: name, Path: "change", Side: f.Side, Start: f.At, End: end.At, Priority: 30, Evidence: []Ref{frame(f)}}
			if u.end != u.start {
				c.Evidence = append(c.Evidence, frame(end))
			}
			switch name {
			case "wood_low":
				c.Note = fmt.Sprintf("首条观测木材 %.1f，低于 25；连续命中 %d 条观测。库存不能证明采集不足。", *f.Wood, u.end-u.start+1)
			case "maxpop_zero":
				c.Note = "观测到 maxPop 原值为零，人口余量语义待核实。"
				c.Path = "opportunity"
			case "dual_range":
				c.Note = fmt.Sprintf("同一时刻有 %d 座已建成靶场出现弓兵或散兵任务。", len(f.Ranges()))
				c.Path = "rule"
				c.Priority = 65
				if j == 0 {
					c.Priority = 90
				}
				for _, b := range f.Ranges() {
					c.Entities = append(c.Entities, b.ID)
					c.Evidence = append(c.Evidence, Ref{"entities", b.Row, f.At})
					if j == 0 {
						for _, ev := range construction(x.Events, b.ID, f.Side, f.At) {
							c.Evidence = append(c.Evidence, row(ev))
							if ev.Tag == "constructed" {
								c.Note += fmt.Sprintf("建筑 %d 在 %d ms 完工，到首次同时观测相隔 %d ms。", b.ID, ev.At, f.At-ev.At)
							}
						}
					}
				}
				if u.start > 0 && !gap(fs[u.start-1], f, limit) {
					c.Evidence = append(c.Evidence, frame(fs[u.start-1]))
				}
				if u.start+1 < u.end {
					c.Evidence = append(c.Evidence, frame(fs[u.start+1]))
				}
				if u.start < u.end {
					next := fs[u.start+1]
					progressed := 0
					for _, before := range f.Ranges() {
						for _, after := range next.Ranges() {
							if before.ID == after.ID && before.Task == after.Task && *after.Work > *before.Work {
								progressed++
							}
						}
					}
					if progressed >= 2 {
						c.Note += fmt.Sprintf("到 %d ms，%d 座同类任务的进度读数上升。", next.At, progressed)
					}
				}
				c.Note += "观测间隔不能当作空转时长，出兵和战果还需其他证据。"
			}
			r.add(c)
		}
	}
	r.Summary.Players = append(r.Summary.Players, p)
	kept := sample(fs, s, focus, limit)
	auditRuns(&r.Summary.Audit, fs, kept, segments)
	r.Samples = append(r.Samples, kept...)
}

// Stop at the most recent birth or death to avoid attaching an old object's history.
func construction(events []Event, id, side int, at int64) []Event {
	var refs []Event
	for i := sort.Search(len(events), func(i int) bool { return events[i].At > at }) - 1; i >= 0; i-- {
		e := events[i]
		if e.Entity != id || e.Kind != "lifeCycle" {
			continue
		}
		if e.Side != side || e.Tag == "died" {
			break
		}
		if e.Tag == "constructed" || e.Tag == "underConstruction" {
			refs = append(refs, e)
		}
		if e.Tag == "underConstruction" || e.Tag == "created" {
			break
		}
	}
	slices.Reverse(refs)
	return refs
}
func (r *Report) analyzeEvents(x *Facts, focus map[int][]int64) {
	type bucket struct {
		side int
		bin  int64
	}
	other := map[bucket][]Event{}
	entries := map[int][]Event{}
	starts := map[[2]int64][]Event{}
	cancel := map[int][]Event{}
	for _, e := range x.Events {
		switch {
		case e.Source == "events" && e.Kind == "garrison":
			if e.Entity >= 0 {
				entries[e.Entity] = append(entries[e.Entity], e)
			}
		case e.Kind == "lifeCycle" && e.Tag == "underConstruction":
			k := [2]int64{int64(e.Entity), e.At}
			starts[k] = append(starts[k], e)
		case e.Source == "commands":
			if x.Source == "recording" && (e.Kind == "build" || e.Kind == "research") {
				r.add(Candidate{Kind: e.Kind + "_order", Path: "rule", Side: e.Side, Start: e.At, End: e.At, Priority: 45, Note: "已读取指令，执行结果与完成时间未知。", Evidence: []Ref{row(e)}})
				continue
			}
			if e.Kind == "cancelbuild" {
				for _, id := range e.Units {
					cancel[id] = append(cancel[id], e)
				}
			}
			k := bucket{e.Side, e.At / 30000}
			other[k] = append(other[k], e)
		}
	}
	matched := map[int]bool{}
	for _, v := range x.Transients {
		hits := starts[[2]int64{int64(v.ID), v.Created}]
		if len(hits) != 1 || (hits[0].Side > 0 && hits[0].Side != v.Side) {
			continue
		}
		for _, e := range cancel[v.ID] {
			if e.Side != v.Side || e.At < v.Created || e.At > v.Deleted || matched[e.Row] {
				continue
			}
			matched[e.Row] = true
			r.add(Candidate{Kind: "cancel_build", Path: "rule", Side: v.Side, Start: v.Created, End: v.Deleted, Priority: 80, Note: fmt.Sprintf("对象 %d 开工后 %d ms 收到取消指令，再过 %d ms 被移除。原因与建筑类型未判定。", v.ID, e.At-v.Created, v.Deleted-e.At), Entities: []int{v.ID}, Evidence: []Ref{row(hits[0]), row(e), {"entities", v.Row, v.Deleted}}})
			focus[v.Side] = append(focus[v.Side], v.Created, v.Deleted)
		}
	}
	for _, group := range entries {
		for i := 1; i < len(group); i++ {
			a, b := group[i-1], group[i]
			if a.Tag != "garrisoned" || b.Tag != "ungarrisoned" || a.Object < 0 || a.Object != b.Object || a.At >= b.At || i >= 2 && group[i-2].At == a.At || i+1 < len(group) && group[i+1].At == b.At {
				continue
			}
			k := sort.Search(len(x.Clock), func(i int) bool { return x.Clock[i] >= a.At })
			r.Summary.Audit.GarrisonPairs++
			if k > 0 && k < len(x.Clock) && x.Clock[k-1] < a.At && x.Clock[k] > b.At {
				r.Summary.Audit.BetweenFrames++
			}
			r.add(Candidate{Kind: "garrison", Path: "rule", Side: a.Side, Start: a.At, End: b.At, Priority: 25, Note: "同一单位相邻进入和离开同一建筑，动机未知。", Entities: []int{a.Entity, a.Object}, Evidence: []Ref{row(a), row(b)}})
		}
	}
	for k, group := range other {
		var refs []Ref
		for _, e := range group {
			if !matched[e.Row] {
				refs = append(refs, row(e))
			}
		}
		if len(refs) == 0 {
			continue
		}
		r.add(Candidate{Kind: "unclassified", Path: "residual", Side: k.side, Start: refs[0].At, End: refs[len(refs)-1].At, Priority: 10, Note: "30 秒窗口内尚未命名的指令集合，供检索与后续抽检。", Evidence: refs})
	}
}
