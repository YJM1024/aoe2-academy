package architecture

import (
	"fmt"
	"math"
	"math/big"
	"regexp"
	"slices"
	"strconv"
	"strings"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/exchange"
)

const featureDoc = "des-03-04.md"

func TestSharedCapabilities(t *testing.T) {
	scope := tableRows(t, read(t, "coverage.md"), "C[0-9]{2} ", 7)
	cases := tableRows(t, read(t, featureDoc), "C[0-9]{2} ", 3)
	names := strings.Fields("身份 分类 术语 层级 特征 标签 指标 规则 关系 时间 空间 约束 判断 因果 评分 置信 标准化 聚类 变体 归纳 证据 版本依赖 审计 展示")
	if len(scope) != len(names) || len(cases) != len(names) {
		t.Fatalf("expected %d capabilities, saw %d definitions and %d cases", len(names), len(scope), len(cases))
	}
	for i, name := range names {
		id := fmt.Sprintf("C%02d", i+1)
		if scope[i][0] != id+" "+name || cases[i][0] != id || cases[i][1] == cases[i][2] {
			t.Errorf("%s: check definition, success case and recovery", id)
		}
	}
}

func TestFeatureSelection(t *testing.T) {
	doc := read(t, featureDoc)
	rows := tableRows(t, doc, "[MLK][0-9] ", 4)
	levels := strings.Fields("M0 M1 M2 M3 M4 M5 M6 L0 L1 L2 L3 L4 L5 L6 L7 K0 K1 K2 K3 K4 K5 K6 K7")
	if len(rows) != len(levels) {
		t.Fatalf("expected %d layer profiles, saw %d", len(levels), len(rows))
	}
	key := regexp.MustCompile(`(M[0-9]{2}|K)\.[a-z_]+`)
	priority := regexp.MustCompile("^P[0-4] .+")
	for i, row := range rows {
		if row[0] != levels[i] || !priority.MatchString(row[3]) || row[1] == row[2] {
			t.Errorf("%s: check required features, conditional features and display priority", levels[i])
		}
		for _, ref := range key.FindAllString(row[1]+row[2], -1) {
			if strings.Count(doc, "\n| "+ref+" |") != 1 {
				t.Errorf("%s references missing or ambiguous metric %s", row[0], ref)
			}
		}
	}
}

// Expand every parameterized field of the existing spectator projection.
// TestMetricVectors separately checks the non-parameterized A and B fields.
func TestMetricFamilies(t *testing.T) {
	x, err := exchange.Read(strings.NewReader(read(t, "../../internal/exchange/testdata/example.ndjson")))
	if err != nil {
		t.Fatal(err)
	}
	r, err := engine.Analyze(x)
	if err != nil {
		t.Fatal(err)
	}
	expect := func(ds []engine.MetricDomain, d int, key, unit string, value float64, n int64, basis string) {
		t.Helper()
		group := ds[d-1]
		hits := 0
		for _, v := range group.Values {
			if v.Key != key {
				continue
			}
			hits++
			side := 1
			if d == 1 {
				side = 0
			}
			if group.ID != fmt.Sprintf("metric.M%02d", d) || group.View != "spectator" || v.Side != side ||
				v.Unit != unit || v.Source == "" || v.Value == nil || *v.Value != value ||
				v.Denominator != n || v.DenominatorUnit != basis || (d == 15 && (v.At == nil || *v.At != 200)) {
				t.Errorf("unexpected %s measurement: %+v", key, v)
			}
		}
		if hits != 1 {
			t.Errorf("%s appeared %d times", key, hits)
		}
	}
	ds := engine.Metrics(x, r)
	for track, count := range map[string]int{"world": 3, "players": 3, "commands": 1, "entities": 2} {
		expect(ds, 1, track+"_rows", "行", float64(count), 1, "轨道")
	}
	for name, vals := range map[string][3]float64{"food": {50, 50, 50}, "wood": {140.0 / 3, 45, 50}, "gold": {}, "stone": {}} {
		expect(ds, 2, name+"_sample_mean", "资源量", vals[0], 3, "有效读数")
		expect(ds, 2, name+"_time_mean", "资源量", vals[1], 200, "有效相邻间隔 ms")
		expect(ds, 15, name+"_last", "资源量", vals[2], 1, "末次有效读数")
	}
	for _, kind := range strings.Fields("dual_range wood_low unclassified") {
		expect(ds, 16, kind+"_candidates", "候选", 1, 3, "全局去重候选")
	}
	for _, kind := range strings.Fields("tower_observed military_drop maxpop_zero build_order research_order cancel_build garrison") {
		c := engine.Candidate{Kind: kind, Side: 1, ID: "same"}
		fixture := engine.Report{Summary: r.Summary, Candidates: []engine.Candidate{c, c}}
		expect(engine.Metrics(x, &fixture), 16, kind+"_candidates", "候选", 1, 1, "全局去重候选")
	}
	// A single zero reading is meaningful, but it supplies no time weight.
	one := *x
	one.Frames = x.Frames[:1]
	isolated := engine.Metrics(&one, nil)
	expect(isolated, 2, "gold_sample_mean", "资源量", 0, 1, "有效读数")
	for _, m := range isolated[1].Values {
		if m.Key == "gold_time_mean" && m.Denominator == 0 && m.Value == nil {
			return
		}
	}
	t.Fatal("isolated point should have an explicitly undefined time average")
}

// This calculator only checks arithmetic on small, pre-filtered documentation
// vectors. It never classifies an event, interprets a clock or reads a replay.
func metricExample(op string, v []int64) *big.Rat {
	if len(v) == 0 {
		return nil
	}
	var result int64
	switch op {
	case "比值", "每分钟", "差值":
		if len(v) != 2 {
			return nil
		}
		if op == "差值" {
			return big.NewRat(v[0]-v[1], 1)
		}
		if v[1] <= 0 {
			return nil
		}
		if op == "每分钟" {
			return big.NewRat(60000*v[0], v[1])
		}
		return big.NewRat(v[0], v[1])
	case "求和":
		for _, x := range v {
			result += x
		}
	case "去重计数":
		ids := map[int64]bool{}
		for _, id := range v {
			ids[id] = true
		}
		result = int64(len(ids))
	case "最早":
		result = slices.Min(v)
	case "最晚":
		result = slices.Max(v)
	case "并集时长", "交集时长":
		if len(v)%2 != 0 {
			return nil
		}
		// Enumerate integer milliseconds as a simple independent oracle.
		covered := map[int64]int{}
		for i := 0; i < len(v); i += 2 {
			if v[i] < 0 || v[i] > v[i+1] || v[i+1]-v[i] > 10000 {
				return nil
			}
			for ms := v[i]; ms < v[i+1]; ms++ {
				covered[ms]++
			}
		}
		for _, n := range covered {
			if op == "并集时长" || n == len(v)/2 {
				result++
			}
		}
	case "反转次数":
		var prev int64
		for _, x := range v {
			if x == 0 {
				continue
			}
			if prev != 0 && (prev < 0) != (x < 0) {
				result++
			}
			prev = x
		}
	case "到达下界", "到达上界":
		if len(v) != 4 || v[2] <= 0 {
			return nil
		}
		result = v[0] + v[1]*1000/v[2] + v[3]
		if op == "到达上界" && v[1]*1000%v[2] != 0 {
			result++
		}
	default:
		return nil
	}
	return big.NewRat(result, 1)
}

func TestTargetMetrics(t *testing.T) {
	// Independently pin the reviewed questions so that exchanging a key
	// for another metric in the same domain cannot pass a totals check.
	required := map[string]string{
		"M01": "coverage",
		"M02": "stock_delta delivered spent traded transferred residual",
		"M03": "headroom cap_ms blocked_ms",
		"M04": "utilization completed concurrent",
		"M05": "build_ms cancel_rate unresolved",
		"M06": "queued_ms research_ms activation_ms",
		"M07": "alive available",
		"M08": "engaged_ms committed losses damage",
		"M09": "path_tiles arrival_min arrival_max arrived",
		"M10": "remaining gatherers alternatives interrupted_ms worker_ms",
		"M11": "first_visible last_confirmed info_age visible explored unexplored",
		"M12": "command_rate repeats switches response_ms",
		"M13": "milestone_delta action_gap",
		"M14": "delivery_ms departure_ms travel_ms joint_ms balance",
		"M15": "stock_gap capacity_gap force_gap lead_changes",
		"M16": "window_ms responded no_response undecided",
		"K":   "games preference effect_delta",
		"Q":   "archive decode atomic_recall tactic_recall tactic_precision duplicates trace recompute candidates initial",
	}
	remaining := map[string]bool{}
	for group, list := range required {
		for _, name := range strings.Fields(list) {
			remaining[group+"."+name] = true
		}
	}
	rows := tableRows(t, read(t, featureDoc), `(M[0-9]{2}|K|Q)\.`, 7)
	for _, row := range rows {
		id, clock, op, unit := row[0], row[1], row[3], row[4]
		if !remaining[id] {
			t.Fatalf("extra or duplicate metric %s", id)
		}
		delete(remaining, id)
		if !slices.Contains(strings.Fields("观战区间 观战时点 玩家区间 玩家时点 组内 审计"), clock) ||
			(strings.HasPrefix(id, "Q.") != (clock == "审计")) ||
			(strings.HasPrefix(id, "M11.") && !strings.HasPrefix(clock, "玩家")) ||
			(op == "比值" && unit != "1") || (op == "每分钟" && !strings.HasSuffix(unit, "/分钟")) ||
			(slices.Contains([]string{"并集时长", "交集时长", "到达下界", "到达上界", "最早", "最晚"}, op) && unit != "ms") {
			t.Errorf("invalid clock, perspective or unit in %v", row)
		}
		var args []int64
		for _, field := range strings.Fields(row[5]) {
			x, err := strconv.ParseInt(field, 10, 32)
			if err != nil {
				t.Fatal(id, err)
			}
			args = append(args, x)
		}
		got := metricExample(op, args)
		want, ok := new(big.Rat).SetString(row[6])
		if !ok || got == nil || got.Cmp(want) != 0 {
			t.Errorf("%s %s(%v) got %v, want %s", id, op, args, got, row[6])
		}
		if metricExample(op, nil) != nil {
			t.Error("missing track became a value", id)
		}
		if (op == "比值" || op == "每分钟") && metricExample(op, []int64{1, 0}) != nil {
			t.Error("empty denominator", id)
		}
	}
	if len(remaining) > 0 {
		t.Fatal("missing metric vectors", remaining)
	}
	if metricExample("交集时长", []int64{0, 10, 10, 20}).Sign() != 0 || metricExample("并集时长", []int64{20, 10}) != nil {
		t.Fatal("touching or reversed intervals")
	}
	t.Logf("recomputed %d design vectors, including audit examples", len(rows))
}

func TestFeatureComparison(t *testing.T) {
	// Design exercise with known independent game identities. The copy
	// and forced choice do not add an independent choice or game.
	type sample struct {
		game, rule               string
		chosen, eligible, forced int
	}
	a := sample{"A", "r1", 2, 2, 0}
	b := sample{"B", "r1", 0, 3, 1}
	rows := []sample{a, a, b, {"C", "r2", 1, 1, 0}}
	for _, revoked := range []bool{false, true} {
		games := map[string]bool{}
		var chosen, eligible, forced int
		var gameSum float64
		for _, r := range rows {
			if r.rule != "r1" || games[r.game] || (revoked && r.game == "B") {
				continue
			}
			games[r.game] = true
			chosen += r.chosen
			eligible += r.eligible
			forced += r.forced
			gameSum += float64(r.chosen) / float64(r.eligible)
		}
		if !revoked && (len(games) != 2 || chosen != 2 || eligible != 5 || forced != 1 || gameSum/float64(len(games)) != 0.5) {
			t.Fatal("wrong opportunity, game or version pool")
		}
		if revoked && (len(games) != 1 || chosen != 2 || eligible != 2 || forced != 0) {
			t.Fatal("retained withdrawn contribution")
		}
	}
	if big.NewRat(929995-920995, 12000).Cmp(big.NewRat(3, 4)) != 0 || big.NewRat(30, 120).Cmp(big.NewRat(1, 4)) != 0 {
		t.Fatal("wrong time or resource reference")
	}
	z := func(discovery []float64, target float64) (float64, bool) {
		if len(discovery) == 0 {
			return 0, false
		}
		n := float64(len(discovery))
		var mean, ss float64
		for _, x := range discovery {
			mean += x / n
		}
		for _, x := range discovery {
			ss += (x - mean) * (x - mean)
		}
		if ss == 0 {
			return 0, false
		}
		return (target - mean) / math.Sqrt(ss/n), true
	}
	if score, ok := z([]float64{10, 20}, 25); !ok || score != 2 {
		t.Fatal("z/1 reference changed")
	}
	if _, ok := z([]float64{10, 10}, 25); ok {
		t.Fatal("constant group cannot supply a standard score")
	}
}
