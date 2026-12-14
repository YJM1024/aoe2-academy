package engine

import (
	"maps"
	"math"
	"slices"
)

// Profile covers one side's player observations, not inferred play time.
// All windows are zero-based world indices. Endpoints are actual observations.
type Profile struct {
	Side, Observations     int
	ObservedMS, GapLimitMS int64
	Spans                  []ProfileSpan
	Resources              ProfileResources
	Ages                   []AgeProfile
	PopulationChanges      []PopulationChange
	Limits                 []string
}

type ProfileSpan struct {
	FirstWindow, LastWindow int
	StartMS, EndMS          int64
}

type ProfileResources struct {
	Food, Wood, Gold, Stone ProfileMetric
}

type ProfileValue struct {
	Window int
	At     int64
	Value  float32
}

type ProfileGap struct {
	ProfileSpan
	Reason string // missing/invalid windows, or clock_gap between two endpoints
}

type ProfileMetric struct {
	Observations, Missing, Invalid int
	ObservedMS                     int64
	First, Last, Min, Max          *ProfileValue
	SampleMean, TimeMean           *float64
	Gaps                           []ProfileGap
}

type AgeProfile struct {
	ProfileSpan
	Age                            int // -1 = unknown. Never carry an earlier age through a missing sample.
	Population, Civilian, Military ProfileMetric
	EntityRows                     []EntityRowRun
	Production                     []ProductionRun
}

// EntityRowRun compresses identical observed master counts, not live unit totals.
type EntityRowRun struct {
	ProfileSpan
	ByMaster map[int]int
}

// A run of observations of the same site/task, not necessarily the same queue item.
type ProductionRun struct {
	ProfileSpan
	SiteID, Master, Task int
	FirstRow, LastRow    int
	FirstWork, LastWork  float32
}

type PopulationChange struct {
	ProfileSpan
	CivilianDelta, MilitaryDelta *float64 // nil when either endpoint is unavailable
}

func profileValid(v *float32) bool {
	return v != nil && *v >= 0 && !math.IsInf(float64(*v), 0)
}

func profileAge(f *Frame) int {
	if profileValid(f.Age) && *f.Age == float32(int(*f.Age)) && int(*f.Age) >= 0 {
		return int(*f.Age)
	}
	return -1
}

func profilePlayer(f *Frame) bool {
	return f != nil && (profileAge(f) >= 0 || profileValid(f.Population) ||
		profileValid(f.Civilian) || profileValid(f.Military) || profileValid(f.Food) ||
		profileValid(f.Wood) || profileValid(f.Gold) || profileValid(f.Stone))
}

func profileSpan(clock []int64, i, j int) ProfileSpan {
	return ProfileSpan{FirstWindow: i, LastWindow: j, StartMS: clock[i], EndMS: clock[j]}
}

// Profiles reads Facts without sorting the input (Validate sorts it in place).
// A command alone provides no player state. Do not manufacture sides or time.
func Profiles(x *Facts) []Profile {
	if x == nil || len(x.Clock) == 0 {
		return nil
	}
	bySide := map[int][]*Frame{}
	// An ambiguous duplicate does not supply a usable observation.
	duplicate := &Frame{}
	for i := range x.Frames {
		f := &x.Frames[i]
		if f.Side <= 0 || f.Window < 0 || f.Window >= len(x.Clock) || f.At != x.Clock[f.Window] {
			continue
		}
		fs := bySide[f.Side]
		if fs == nil {
			fs = make([]*Frame, len(x.Clock))
			bySide[f.Side] = fs
		}
		if fs[f.Window] != nil {
			fs[f.Window] = duplicate
		} else {
			fs[f.Window] = f
		}
	}
	limit := gapLimit(clockAudit(x.Clock))
	var out []Profile
	for _, side := range slices.Sorted(maps.Keys(bySide)) {
		fs := bySide[side]
		for i, f := range fs {
			if f == duplicate {
				fs[i] = nil
			}
		}
		out = append(out, sideProfile(side, x.Clock, fs, limit))
	}
	return out
}

func sideProfile(side int, clock []int64, fs []*Frame, limit int64) Profile {
	p := Profile{Side: side, GapLimitMS: limit, Limits: []string{
		"总时长仅计两端均有有效选手字段的相邻间隔。每项另计覆盖，TimeMean 按左端读数和实际间隔加权，不代表连续实测。",
		"库存变化不能归因为采集或消费。军民人口和生产任务变化只提供投入线索，不代表支出、产出或意图。",
		"EntityRows 是 CombatEntity 原始类型记录，不能当作军队数量。maxPop 不用于判断人口上限。",
	}}
	metric := func(read func(*Frame) *float32) ProfileMetric {
		return profileMetric(clock, fs, 0, len(fs), limit, read)
	}
	p.Resources = ProfileResources{
		Food:  metric(func(f *Frame) *float32 { return f.Food }),
		Wood:  metric(func(f *Frame) *float32 { return f.Wood }),
		Gold:  metric(func(f *Frame) *float32 { return f.Gold }),
		Stone: metric(func(f *Frame) *float32 { return f.Stone }),
	}
	for i, f := range fs {
		if !profilePlayer(f) {
			continue
		}
		p.Observations++
		if i == 0 || !profilePlayer(fs[i-1]) || !profileAdjacent(clock, i, limit) {
			p.Spans = append(p.Spans, profileSpan(clock, i, i))
			continue
		}
		last := &p.Spans[len(p.Spans)-1]
		last.LastWindow, last.EndMS = i, f.At
		p.ObservedMS += f.At - clock[i-1]
		prev := fs[i-1]
		if populationChanged(prev.Civilian, f.Civilian) || populationChanged(prev.Military, f.Military) {
			p.PopulationChanges = append(p.PopulationChanges, PopulationChange{
				ProfileSpan:   profileSpan(clock, i-1, i),
				CivilianDelta: profileDelta(prev.Civilian, f.Civilian),
				MilitaryDelta: profileDelta(prev.Military, f.Military),
			})
		}
	}
	for i := 0; i < len(fs); {
		if fs[i] == nil {
			i++
			continue
		}
		age := profileAge(fs[i])
		j := i + 1
		for j < len(fs) && fs[j] != nil && profileAdjacent(clock, j, limit) && profileAge(fs[j]) == age {
			j++
		}
		a := AgeProfile{
			ProfileSpan: profileSpan(clock, i, j-1), Age: age,
			Population: profileMetric(clock, fs, i, j, limit, func(f *Frame) *float32 { return f.Population }),
			Civilian:   profileMetric(clock, fs, i, j, limit, func(f *Frame) *float32 { return f.Civilian }),
			Military:   profileMetric(clock, fs, i, j, limit, func(f *Frame) *float32 { return f.Military }),
		}
		a.collectRows(fs[i:j])
		p.Ages = append(p.Ages, a)
		i = j
	}
	return p
}

func profileAdjacent(clock []int64, i int, limit int64) bool {
	dt := clock[i] - clock[i-1]
	return dt > 0 && dt <= limit
}

func populationChanged(a, b *float32) bool {
	return profileValid(a) && profileValid(b) && *a != *b
}

func profileDelta(a, b *float32) *float64 {
	if !profileValid(a) || !profileValid(b) {
		return nil
	}
	d := float64(*b) - float64(*a)
	return &d
}

// [lo,hi) indexes the original clock. Missing endpoints contribute no weight.
// Isolated readings still count for extrema and sample means. First tie wins.
func profileMetric(clock []int64, fs []*Frame, lo, hi int, limit int64, read func(*Frame) *float32) ProfileMetric {
	var m ProfileMetric
	var first, last, low, high ProfileValue
	var sum, weighted float64
	for i := lo; i < hi; i++ {
		var v *float32
		if fs[i] != nil {
			v = read(fs[i])
		}
		if !profileValid(v) {
			reason := "missing"
			if v == nil {
				m.Missing++
			} else {
				m.Invalid++
				reason = "invalid"
			}
			n := len(m.Gaps)
			if n > 0 && m.Gaps[n-1].Reason == reason && m.Gaps[n-1].LastWindow == i-1 {
				m.Gaps[n-1].LastWindow = i
				m.Gaps[n-1].EndMS = clock[i]
			} else {
				m.Gaps = append(m.Gaps, ProfileGap{profileSpan(clock, i, i), reason})
			}
			continue
		}
		if m.Observations > 0 && last.Window == i-1 {
			if profileAdjacent(clock, i, limit) {
				dt := clock[i] - clock[i-1]
				m.ObservedMS += dt
				weighted += float64(last.Value) * float64(dt)
			} else {
				m.Gaps = append(m.Gaps, ProfileGap{profileSpan(clock, i-1, i), "clock_gap"})
			}
		}
		last = ProfileValue{i, clock[i], *v}
		if m.Observations == 0 {
			first, low, high = last, last, last
		} else if *v < low.Value {
			low = last
		} else if *v > high.Value {
			high = last
		}
		m.Observations++
		sum += float64(*v)
	}
	if m.Observations > 0 {
		m.First, m.Last, m.Min, m.Max = &first, &last, &low, &high
		mean := sum / float64(m.Observations)
		m.SampleMean = &mean
	}
	if m.ObservedMS > 0 {
		mean := weighted / float64(m.ObservedMS)
		m.TimeMean = &mean
	}
	return m
}

func (a *AgeProfile) collectRows(fs []*Frame) {
	latest := map[int]int{}
	for _, f := range fs {
		span := ProfileSpan{f.Window, f.Window, f.At, f.At}
		if f.CombatEntities != nil {
			n := len(a.EntityRows)
			if n > 0 && a.EntityRows[n-1].LastWindow == f.Window-1 && maps.Equal(a.EntityRows[n-1].ByMaster, f.CombatEntities) {
				a.EntityRows[n-1].LastWindow = f.Window
				a.EntityRows[n-1].EndMS = f.At
			} else {
				a.EntityRows = append(a.EntityRows, EntityRowRun{span, maps.Clone(f.CombatEntities)})
			}
		}
		for _, s := range f.Sites {
			if s.ID < 0 || s.Master < 0 || s.Task < 0 || !profileValid(s.Work) {
				continue
			}
			if k, ok := latest[s.ID]; ok {
				r := &a.Production[k]
				if r.LastWindow == f.Window-1 && r.Master == s.Master && r.Task == s.Task && *s.Work >= r.LastWork {
					r.LastWindow, r.EndMS, r.LastRow, r.LastWork = f.Window, f.At, s.Row, *s.Work
					continue
				}
			}
			latest[s.ID] = len(a.Production)
			a.Production = append(a.Production, ProductionRun{ProfileSpan: span, SiteID: s.ID, Master: s.Master, Task: s.Task,
				FirstRow: s.Row, LastRow: s.Row, FirstWork: *s.Work, LastWork: *s.Work})
		}
	}
}
