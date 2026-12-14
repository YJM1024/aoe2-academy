package engine

import (
	"fmt"
	"maps"
	"slices"
)

// MetricDomain reports the supported subset of a spectator metric family.
// A missing series is unknown. A partial domain still has the stated Gap.
type MetricDomain struct {
	ID, Name, Status, View, Gap string
	Values                      []MetricValue
}

// Side 0 is match-wide, -1 is unattributed. For counts Denominator describes
// the pool searched, not a divisor. For means it is the actual weight.
// At is set only for point readings. A nil Value denotes an undefined mean.
type MetricValue struct {
	Key, Unit, Source string
	Side              int
	Value             *float64
	Denominator       int64
	DenominatorUnit   string
	At                *int64
}

func (d *MetricDomain) add(side int, key, unit, source string, value *float64, n int64, basis string, at *int64) {
	if value != nil {
		d.Status = "partial"
	}
	d.Values = append(d.Values, MetricValue{key, unit, source, side, value, n, basis, at})
}

func (d *MetricDomain) count(side int, key, unit, source string, value, n int64, basis string) {
	if n > 0 {
		v := float64(value)
		d.add(side, key, unit, source, &v, n, basis, nil)
	}
}

// Metrics accepts an optional report for candidate counts. Never project
// spectator measurements into a restricted view or join different matches.
func Metrics(x *Facts, r *Report) []MetricDomain {
	spec := [][2]string{
		{"基础比赛信息", "时钟末端不证明终局，槽位未核身份。"},
		{"经济", "库存均值仅覆盖有效读数，缺少交付、支出与转移分账。"},
		{"人口", "maxPop 语义及队列受阻原因未知，无法判定卡人口。"},
		{"生产", "任务观测段可能含重启，无法确认产量或空转时长。"},
		{"建筑", "指令与施工事件分别计行，缺少按代次核实的结局分母。"},
		{"科技", "研究指令与完成事件独立计行，开始与生效时间未知。"},
		{"军事", "战斗实体行可能重复出现，存活与可用兵力未知。"},
		{"交战", "驻扎与人口下降仅供定位，无法确认交战或击杀。"},
		{"空间", "指令坐标不能确认单位所在位置，缺少可达性验证。"},
		{"地图资源", "缺少资源点余量、采集活动和可达替代点。"},
		{"视野侦察", "缺少各观察者的可见、探索与消息送达记录。"},
		{"操作", "仅统计已读指令行，协议去重和有效操作时长待核。"},
		{"时间节奏", "仅计相邻有效观测，时代首次读数不能确定升级时刻。"},
		{"团队协作", "缺少队伍关系、求援送达与支援到场证据。"},
		{"局势变化", "各方末次读数可能异步，未验证共同覆盖，不排名。"},
		{"异常与机会", "候选数量不代表错失次数，缺少可知性、可行性和截止条件。"},
	}
	d := make([]MetricDomain, len(spec))
	for i, s := range spec {
		d[i] = MetricDomain{ID: fmt.Sprintf("metric.M%02d", i+1), Name: s[0], View: "spectator", Status: "unknown", Gap: s[1]}
	}
	if r != nil && (x == nil || r.Summary.Match != x.ID || r.Summary.View != "spectator") {
		for i := range d {
			d[i].Gap = "比赛标识或视角不匹配，未汇总。"
		}
		return d
	}
	if x == nil {
		return d
	}
	for _, name := range slices.Sorted(maps.Keys(x.Tracks)) {
		if n := x.Tracks[name]; n >= 0 {
			d[0].count(0, name+"_rows", "行", "Facts.Tracks", n, 1, "轨道")
		}
	}
	if x.CommandEnd > 0 {
		d[0].count(0, "command_clock_end", "ms", "Facts.CommandEnd", x.CommandEnd, 1, "指令时钟")
	}
	metricEvents(d, x.Events)
	if ordered, err := x.Ordered(); err == nil {
		if len(x.Clock) > 0 {
			d[0].count(0, "world_windows", "窗口", "Facts.Clock", int64(len(x.Clock)), 1, "世界时钟")
		}
		for _, p := range Profiles(ordered) {
			metricProfile(d, p)
		}
	} else {
		d[0].Gap += " 状态时钟或窗口无效，已跳过画像。"
	}
	if r != nil {
		metricCandidates(d, r.Candidates)
	}
	return d
}

func metricProfile(d []MetricDomain, p Profile) {
	side := p.Side
	for i, m := range []ProfileMetric{p.Resources.Food, p.Resources.Wood, p.Resources.Gold, p.Resources.Stone} {
		key := []string{"food", "wood", "gold", "stone"}[i]
		d[1].add(side, key+"_sample_mean", "资源量", "players."+key, m.SampleMean, int64(m.Observations), "有效读数", nil)
		d[1].add(side, key+"_time_mean", "资源量", "players."+key, m.TimeMean, m.ObservedMS, "有效相邻间隔 ms", nil)
		if v := m.Last; v != nil {
			value := float64(v.Value)
			d[14].add(side, key+"_last", "资源量", "players."+key, &value, 1, "末次有效读数", &v.At)
		}
	}
	var pop, civil, military *ProfileValue
	var segments, production, rows, windows int64
	for _, age := range p.Ages {
		if age.Age >= 0 {
			segments++
		}
		if age.Population.Last != nil {
			pop = age.Population.Last
		}
		if age.Civilian.Last != nil {
			civil = age.Civilian.Last
		}
		if age.Military.Last != nil {
			military = age.Military.Last
		}
		production += int64(len(age.Production))
		for _, run := range age.EntityRows {
			n := int64(run.LastWindow - run.FirstWindow + 1)
			windows += n
			for _, count := range run.ByMaster {
				rows += int64(count) * n
			}
		}
	}
	last := func(domain int, key string, v *ProfileValue) {
		if v != nil {
			value := float64(v.Value)
			d[domain-1].add(side, key+"_last", "人口", "players."+key, &value, 1, "末次有效读数", &v.At)
		}
	}
	last(3, "population", pop)
	last(3, "civilianPop", civil)
	last(7, "militaryPop", military)
	if production > 0 {
		d[3].count(side, "production_runs", "段", "Profiles.Ages.Production", production, 1, "参与方")
	}
	d[6].count(side, "combat_entity_rows", "行", "entities.CombatEntity", rows, windows, "含战斗实体记录的窗口")
	if segments > 0 {
		d[12].count(side, "known_age_runs", "段", "Profiles.Ages", segments, int64(p.Observations), "有效玩家窗口")
	}
	if p.Observations > len(p.Spans) {
		d[12].count(side, "observed_ms", "ms", "Profiles.Spans", p.ObservedMS, int64(p.Observations-len(p.Spans)), "有效相邻间隔")
	}

}

// Count distinct source rows, never units or references. A conflicting
// identity cannot be attributed safely, so exclude it from both pools.
func metricEvents(d []MetricDomain, events []Event) {
	type identity struct {
		source string
		row    int
	}
	type counts struct{ commands, build, research, targets, events, started, constructed, completed, garrison int64 }
	bySide := map[int]*counts{}
	unique := map[identity]*Event{}
	for i := range events {
		e := &events[i]
		if e.Row <= 0 || (e.Source != "commands" && e.Source != "events") {
			continue
		}
		k := identity{e.Source, e.Row}
		if prev, ok := unique[k]; ok {
			if prev != nil && (prev.Side != e.Side || prev.At != e.At || prev.Kind != e.Kind || prev.Tag != e.Tag || metricXY(prev) != metricXY(e)) {
				unique[k] = nil
			}
			continue
		}
		unique[k] = e
	}
	for _, e := range unique {
		if e == nil {
			continue
		}
		side := e.Side
		if side <= 0 || side > 8 {
			side = -1
		}
		if bySide[side] == nil {
			bySide[side] = &counts{}
		}
		c := bySide[side]
		if e.Source == "commands" {
			c.commands++
			if e.Kind == "build" {
				c.build++
			}
			if e.Kind == "research" {
				c.research++
			}
			if metricXY(e) {
				c.targets++
			}
			continue
		}
		c.events++
		switch {
		case e.Kind == "lifeCycle" && e.Tag == "underConstruction":
			c.started++
		case e.Kind == "lifeCycle" && e.Tag == "constructed":
			c.constructed++
		case e.Kind == "techStatus" && e.Tag == "completed":
			c.completed++
		case e.Kind == "garrison" && (e.Tag == "garrisoned" || e.Tag == "ungarrisoned"):
			c.garrison++
		}
	}
	for _, side := range slices.Sorted(maps.Keys(bySide)) {
		c := bySide[side]
		d[11].count(side, "command_rows", "行", "commands", c.commands, c.commands, "该归属指令行")
		d[4].count(side, "build_orders", "行", "commands.build", c.build, c.commands, "该归属指令行")
		d[5].count(side, "research_orders", "行", "commands.research", c.research, c.commands, "该归属指令行")
		d[8].count(side, "command_xy", "行", "commands.XY", c.targets, c.commands, "该归属指令行")
		d[4].count(side, "construction_starts", "行", "events.lifeCycle.underConstruction", c.started, c.events, "该归属事件行")
		d[4].count(side, "construction_completions", "行", "events.lifeCycle.constructed", c.constructed, c.events, "该归属事件行")
		d[5].count(side, "tech_completions", "行", "events.techStatus.completed", c.completed, c.events, "该归属事件行")
		d[7].count(side, "garrison_transitions", "行", "events.garrison", c.garrison, c.events, "该归属事件行")
	}
}

func metricXY(e *Event) bool { return profileValid(e.X) && profileValid(e.Y) }

func metricCandidates(d []MetricDomain, candidates []Candidate) {
	seen := map[string]bool{}
	counts := map[int]map[string]int64{}
	for _, c := range candidates {
		if c.ID == "" || seen[c.ID] {
			continue
		}
		seen[c.ID] = true
		side := c.Side
		if side <= 0 || side > 8 {
			side = -1
		}
		if counts[side] == nil {
			counts[side] = map[string]int64{}
		}
		counts[side][c.Kind]++
	}
	for _, side := range slices.Sorted(maps.Keys(counts)) {
		for _, kind := range slices.Sorted(maps.Keys(counts[side])) {
			d[15].count(side, kind+"_candidates", "候选", "Report.Candidates", counts[side][kind], int64(len(seen)), "全局去重候选")
		}
	}
}
