package engine

import "sort"

// Signals are three-valued. A missing measurement must end a run, not extend it.
type flag int8

const (
	unknown flag = -1
	off     flag = 0
	on      flag = 1
)

func test(v bool) flag {
	if v {
		return on
	}
	return off
}

type signals struct {
	Pair, Wood, Space flag
	Stage             int
	Task, Cycle       int
}

func measure(f Frame, entities bool) signals {
	s := signals{Pair: unknown, Wood: unknown, Space: unknown, Stage: -1}
	if entities {
		s.Pair = test(len(f.Ranges()) >= 2)
	}
	if f.Wood != nil && *f.Wood >= 0 {
		s.Wood = test(*f.Wood < 25)
	}
	if f.MaxPopRaw != nil && f.Population != nil && *f.Population > 0 {
		s.Space = test(*f.MaxPopRaw == 0)
	}
	if f.Age != nil {
		s.Stage = int(*f.Age)
	}
	return s
}

// SiteTrack uses the same adaptive clock as a player but only the selected
// building's evidence. Missing observations are gaps, never idle time.
type SiteSample struct {
	Sample
	Site Site
}

func (x *Facts) SiteTrack(side, id int) []SiteSample {
	var frames []Frame
	var states []signals
	byWindow := map[int]Site{}
	cycle := 0
	var previous *float32
	for _, f := range x.Frames {
		if f.Side != side {
			continue
		}
		for _, b := range f.Sites {
			if b.ID != id {
				continue
			}
			if previous != nil && b.Work != nil && *b.Work < *previous {
				cycle++
			}
			previous = b.Work
			byWindow[f.Window] = b
			frames = append(frames, Frame{Window: f.Window, At: f.At, Side: side})
			states = append(states, signals{Stage: b.Master, Task: b.Task, Cycle: cycle, Pair: test(b.Work != nil)})
			break
		}
	}
	var focus []int64
	for _, ev := range x.Events {
		if ev.Source == "events" && ev.Entity == id && ev.Side == side {
			focus = append(focus, ev.At)
		}
	}
	limit := gapLimit(clockAudit(x.Clock))
	out := []SiteSample{}
	for _, k := range sample(frames, states, focus, limit) {
		out = append(out, SiteSample{k, byWindow[k.Window]})
	}
	return out
}

// ObservationGapMS is the same discontinuity threshold used by analysis.
// Charts should never join observations across a break in the clock.
func ObservationGapMS(clock []int64) int64 { return gapLimit(clockAudit(clock)) }

func gapLimit(a Audit) int64 { return max(int64(150), min(int64(1500), a.MedianStepMS*3/2)) }

type Sample struct {
	Side, Window int
	At, TargetMS int64
	Reason       string
}
type Audit struct {
	Observations, Retained, Events, BetweenFrames, GarrisonPairs int
	MinStepMS, MedianStepMS, MaxStepMS                           int64
	Gaps                                                         int
	Fixed10Missed                                                map[string]int
	AdaptiveMissed                                               map[string]int
}

func clockAudit(clock []int64) Audit {
	a := Audit{Fixed10Missed: map[string]int{}, AdaptiveMissed: map[string]int{}}
	if len(clock) < 2 {
		return a
	}
	var deltas []int64
	for i := 1; i < len(clock); i++ {
		deltas = append(deltas, clock[i]-clock[i-1])
	}
	sort.Slice(deltas, func(i, j int) bool { return deltas[i] < deltas[j] })
	a.MinStepMS = deltas[0]
	a.MaxStepMS = deltas[len(deltas)-1]
	a.MedianStepMS = deltas[len(deltas)/2]
	return a
}
func gap(a, b Frame, limit int64) bool { return b.Window != a.Window+1 || b.At-a.At > limit }

// sample operates on one player's trajectory after full-resolution discovery.
// Events never go through the thinning path. Protect both sides of transitions,
// plus a short lookback and a longer tail near exact evidence.
func sample(frames []Frame, s []signals, focus []int64, limit int64) []Sample {
	if len(frames) == 0 {
		return nil
	}
	marks := make([]string, len(frames))
	for i := 1; i < len(s); i++ {
		why := ""
		if s[i] != s[i-1] {
			why = "transition"
		}
		if gap(frames[i-1], frames[i], limit) {
			why = "gap"
		}
		if why != "" {
			marks[i-1] = why
			marks[i] = why
			focus = append(focus, frames[i].At)
		}
	}
	marks[0] = "first"
	marks[len(marks)-1] = "last"
	sort.Slice(focus, func(i, j int) bool { return focus[i] < focus[j] })
	var last int64
	var keep []Sample
	for i, f := range frames {
		k := sort.Search(len(focus), func(j int) bool { return focus[j] > f.At })
		elapsed := int64(1 << 60)
		if k > 0 {
			elapsed = f.At - focus[k-1]
		}
		step := int64(10000)
		switch {
		case (k < len(focus) && focus[k]-f.At <= 1000) || elapsed <= 1000:
			step = 100
		case elapsed <= 3000:
			step = 500
		case elapsed <= 5000:
			step = 1000
		case elapsed <= 10000 || s[i].Pair == on || s[i].Space == on:
			step = 2000
		case elapsed <= 20000 || len(f.Ranges()) > 0 || s[i].Wood == on:
			step = 5000
		}
		why := marks[i]
		if why == "" && f.At-last < step {
			continue
		}
		if why == "" {
			why = "interval"
		}
		keep = append(keep, Sample{f.Side, f.Window, f.At, step, why})
		last = f.At
	}
	return keep
}

type span struct{ start, end int }

func runs(frames []Frame, s []signals, check func(signals) flag, limit int64) []span {
	var out []span
	for i, v := range s {
		if check(v) != on {
			continue
		}
		if i == 0 || check(s[i-1]) != on || gap(frames[i-1], frames[i], limit) {
			out = append(out, span{i, i})
		} else {
			out[len(out)-1].end = i
		}
	}
	return out
}

func auditRuns(a *Audit, frames []Frame, selected []Sample, segments map[string][]span) {
	fixed := map[int64]int{}
	keep := map[int]bool{}
	for _, f := range frames {
		fixed[f.At/10000] = f.Window
	}
	for _, k := range selected {
		keep[k.Window] = true
	}
	for kind, spans := range segments {
		for _, r := range spans {
			seen := false
			for _, f := range frames[r.start : r.end+1] {
				if fixed[f.At/10000] == f.Window {
					seen = true
					break
				}
			}
			if !seen {
				a.Fixed10Missed[kind]++
			}
			if !keep[frames[r.start].Window] || !keep[frames[r.end].Window] {
				a.AdaptiveMissed[kind]++
			}
		}
	}
}
