package main

import (
	"slices"
	"strings"
	"testing"
)

func TestNearestRank(t *testing.T) {
	v := make([]int64, 100)
	for i := range v {
		v[i] = int64(100 - i)
	}
	if rank(v, "x") != (distribution{100, 50, 95, 100, "x"}) || rank([]int64{5, 1, 3}, "y").P95 != 5 {
		t.Fatal("nearest rank")
	}
}
func TestFrozenTargets(t *testing.T) {
	a := targets(100, 109)
	if len(a) != 100 || !slices.Equal(a, targets(100, 109)) || slices.Min(a) != 100 || slices.Max(a) != 109 || a[0] != 105 {
		t.Fatal(a)
	}
}
func TestRejectAlteredMetrics(t *testing.T) {
	p := point{Cost: cost{1, 2}, TargetMS: 3, AtMS: 2, Window: 1, SHA256: strings.Repeat("a", 64), Misses: 1}
	if !validPoint(p, p, "cold") {
		t.Fatal("control")
	}
	for _, change := range []func(*point){func(q *point) { q.Cost.NS = 0 }, func(q *point) { q.Cost.RSSBytes = 0 }, func(q *point) { q.Window++ }, func(q *point) { q.AtMS++ }, func(q *point) { q.SHA256 = "" }} {
		q := p
		change(&q)
		if validPoint(q, p, "cold") {
			t.Fatal("invalid read accepted")
		}
	}
}
func TestRejectFalseHits(t *testing.T) {
	p := point{Cost: cost{1, 2}, SHA256: strings.Repeat("a", 64), Hits: 1}
	if validPoint(p, p, "cold") || !validPoint(p, p, "repeat") {
		t.Fatal("hit")
	}
	p.Misses = 1
	if validPoint(p, p, "repeat") {
		t.Fatal("false repeat")
	}
	p.Hits = 0
	p.Misses = 0
	if validPoint(p, p, "random") {
		t.Fatal("empty denominator")
	}
}
