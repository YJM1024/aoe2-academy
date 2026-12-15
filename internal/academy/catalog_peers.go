package academy

import (
	"errors"
	"slices"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

// Only stable, side-attributed metrics. Never treat an absent event pool as
// a zero or compare the number of tactical candidates as an outcome.
var catalogMetrics = []string{
	"command_rows", "build_orders", "research_orders", "command_xy",
	"construction_starts", "construction_completions", "tech_completions", "garrison_transitions",
	"food_sample_mean", "wood_sample_mean", "gold_sample_mean", "stone_sample_mean",
	"food_time_mean", "wood_time_mean", "gold_time_mean", "stone_time_mean",
	"population_last", "civilianPop_last", "militaryPop_last", "observed_ms",
}

type CatalogSample struct {
	Match, Ref, Game, Player, Civ string
	Side                          int
	StartMS, EndMS                int64
	Metric                        *engine.MetricValue
}

type CatalogReference struct {
	Key, Band                           string
	Target                              CatalogSample
	Samples                             []CatalogSample
	N, Games, Players, Missing          int
	Min, Median, Max, TargetMinusMedian *float64
	ExcludedGames                       map[string]int
}

func catalogMismatch(a, b CatalogMatch) string {
	switch {
	case a.Build == "" || a.Build != b.Build:
		return "build"
	case a.Source != b.Source:
		return "source"
	case a.Parser != b.Parser:
		return "parser"
	case a.Type != b.Type:
		return "type"
	case a.Format == "" || a.Format != b.Format:
		return "format"
	case a.Ruleset == "" || a.Ruleset != b.Ruleset:
		return "ruleset"
	}
	return ""
}

func catalogSample(m CatalogMatch, s CatalogSeat) CatalogSample {
	return CatalogSample{Match: m.Match, Game: m.Game, Ref: m.Ref, Side: s.Side, Player: s.Player,
		Civ: s.Civ, StartMS: m.StartMS, EndMS: m.EndMS, Metric: s.metric}
}

func catalogPeers(out *CatalogResult, matches []CatalogMatch, q CatalogQuery) (*CatalogResult, error) {
	var target CatalogMatch
	var seat CatalogSeat
	for _, m := range matches {
		if m.Match == q.Match {
			target = m
			for _, s := range m.Seats {
				if s.Side == q.Side {
					seat = s
				}
			}
			break
		}
	}
	if seat.Player == "" || seat.Band == "" || target.Map == "" || target.Build == "" || target.Format == "" || target.Ruleset == "" {
		return nil, errors.New("清单中需有目标比赛和席位，并明确选手、分段、地图、构建、赛制和规则")
	}
	ref := &CatalogReference{Key: q.Metric, Band: seat.Band, Target: catalogSample(target, seat),
		Samples: []CatalogSample{}, ExcludedGames: map[string]int{}}
	out.Matches = append(out.Matches, target)
	out.Count = len(out.Matches)
	out.Reference = ref
	out.Limits = append(out.Limits,
		"每个有效席位等权。样本可能来自同局或同一选手，不保证独立。最小值与最大值是样本范围。",
		"只比较同分段、构建、地图、类型、赛制、规则、来源类型与解析版本。未控制文明、局长、观测覆盖及对手差异。",
		"指标沿用 metrics 的观战口径和分母。空值表示缺测，不能用来排名或推算胜率。")
	var values []float64
	players := map[string]bool{}
	for _, m := range matches {
		if m.Match == target.Match {
			continue
		}
		if reason := catalogMismatch(target, m); reason != "" {
			ref.ExcludedGames[reason]++
			continue
		}
		if m.Map != target.Map {
			ref.ExcludedGames["map"]++
			continue
		}
		eligible, observed := false, false
		for _, s := range m.Seats {
			if s.Player == "" || s.Player == seat.Player || s.Band != seat.Band {
				continue
			}
			eligible = true
			if s.metric == nil {
				ref.Missing++
				continue
			}
			values = append(values, *s.metric.Value)
			players[s.Player], observed = true, true
			ref.Samples = append(ref.Samples, catalogSample(m, s))
		}
		switch {
		case observed:
			ref.Games++
		case eligible:
			ref.ExcludedGames["missing_metric"]++
		default:
			ref.ExcludedGames["player_or_band"]++
		}
	}
	ref.N, ref.Players = len(values), len(players)
	if ref.N != 0 {
		slices.Sort(values)
		median := (values[(ref.N-1)/2] + values[ref.N/2]) / 2
		ref.Min, ref.Median, ref.Max = &values[0], &median, &values[ref.N-1]
		if seat.metric != nil {
			diff := *seat.metric.Value - median
			ref.TargetMinusMedian = &diff
		}
	}
	return out, nil
}
