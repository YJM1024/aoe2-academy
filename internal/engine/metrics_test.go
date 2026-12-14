package engine

import (
	"fmt"
	"reflect"
	"slices"
	"testing"
)

func findMetric(t *testing.T, d MetricDomain, key string, side int) MetricValue {
	t.Helper()
	for _, m := range d.Values {
		if m.Key == key && m.Side == side {
			return m
		}
	}
	t.Fatalf("missing %s for %d in %+v", key, side, d)
	return MetricValue{}
}

func TestMetricsObservationWeights(t *testing.T) {
	x := &Facts{Clock: []int64{0, 100, 200, 300}, Frames: []Frame{
		{Side: 1, Wood: value(0), Military: value(4), CombatEntities: map[int]int{4: 2}},
		{Side: 1, Window: 1, At: 100, Wood: value(10), CombatEntities: map[int]int{4: 2}},
		{Side: 1, Window: 3, At: 300, Wood: value(80)},
		{Side: 2, Window: 1, At: 100, Wood: value(0)},
	}}
	d := Metrics(x, nil)
	if len(d) != 16 {
		t.Fatal(len(d))
	}
	for i, domain := range d {
		if domain.ID != fmt.Sprintf("metric.M%02d", i+1) || domain.View != "spectator" || domain.Gap == "" {
			t.Fatal(domain)
		}
		for _, m := range domain.Values {
			if m.Source == "" || m.Unit == "" || m.DenominatorUnit == "" || (m.Value == nil) != (m.Denominator == 0) {
				t.Fatal(m)
			}
		}
	}
	for _, n := range []int{4, 8, 10, 11, 14, 16} {
		if d[n-1].Status != "unknown" {
			t.Fatal(d[n-1])
		}
	}
	for _, tc := range []struct {
		domain int
		key    string
		side   int
		want   float64
		weight int64
	}{
		{2, "wood_sample_mean", 1, 30, 3}, {2, "wood_time_mean", 1, 0, 100},
		{2, "wood_sample_mean", 2, 0, 1}, {7, "combat_entity_rows", 1, 4, 2},
		{13, "observed_ms", 1, 100, 1}, {15, "wood_last", 2, 0, 1},
	} {
		m := findMetric(t, d[tc.domain-1], tc.key, tc.side)
		if m.Value == nil || *m.Value != tc.want || m.Denominator != tc.weight {
			t.Fatal(m)
		}
	}
	if m := findMetric(t, d[1], "wood_time_mean", 2); m.Value != nil || m.Denominator != 0 {
		t.Fatal(m)
	}
	if m := findMetric(t, d[6], "militaryPop_last", 1); m.At == nil || *m.At != 0 {
		t.Fatal(m)
	}
	slices.Reverse(x.Frames)
	if !reflect.DeepEqual(d, Metrics(x, nil)) {
		t.Fatal("order dependent")
	}
}

func TestMetricsRecordingScope(t *testing.T) {
	order := Event{Source: "commands", Side: 2, Kind: "build", Row: 1, Units: []int{1, 2, 3}, X: value(1)}
	x := &Facts{ID: "A", Source: "recording", Events: []Event{order, order,
		{Source: "commands", Row: 2, Side: -1, Kind: "research"},
		{Source: "commands", Row: 3, Side: 2}, {Source: "commands", Row: 3, Side: 1},
	}}
	c := Candidate{ID: "one", Side: 2, Kind: "build_order"}
	r := &Report{Summary: Summary{View: "spectator", Match: "A"}, Candidates: []Candidate{c, c}}
	d := Metrics(x, r)
	if len(d[11].Values) != 2 || d[1].Status != "unknown" || d[3].Status != "unknown" || len(d[4].Values) != 2 {
		t.Fatal(d)
	}
	for _, side := range []int{-1, 2} {
		if m := findMetric(t, d[11], "command_rows", side); *m.Value != 1 {
			t.Fatal(m)
		}
	}
	if m := findMetric(t, d[8], "command_xy", 2); *m.Value != 0 {
		t.Fatal(m)
	}
	if m := findMetric(t, d[15], "build_order_candidates", 2); *m.Value != 1 || m.Denominator != 1 {
		t.Fatal(m)
	}
	for _, s := range []Summary{{View: "player", Match: "A"}, {View: "spectator", Match: "B"}} {
		r.Summary = s
		for _, domain := range Metrics(x, r) {
			if domain.Status != "unknown" || len(domain.Values) > 0 {
				t.Fatal(domain)
			}
		}
	}
}
