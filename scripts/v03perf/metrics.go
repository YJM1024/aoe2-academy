// Command v03perf measures the frozen seven-match S4 workload.
package main

import (
	"encoding/hex"
	"fmt"
	"math/rand"
	"slices"
)

var names = []string{"00049", "00123", "03048", "01846", "01927", "02368", "KotD4"}
var windows = []int{1788, 1801, 1803, 3577, 3577, 3595, 1893}

type cost struct{ NS, RSSBytes int64 }
type point struct {
	Cost           cost
	TargetMS, AtMS int64
	Window         int
	SHA256         string
	Hits, Misses   uint64
}
type damage struct {
	BlockID                         int
	FirstMS, LastMS, NextMS         int64
	RecoveredSHA256, ExpectedSHA256 string
}
type sample struct {
	Name, SourceSHA256, PackSHA256, ManifestSHA256, RootSHA256            string
	SourceBytes, FirstMS, LastMS, RawBytes, PackedBytes, IndexBytes, Size int64
	PackedOverRaw                                                         float64
	Tracks                                                                map[string]int
	Import, Build, Export                                                 cost
	Offline, Cold, Random, Repeat, Reference                              []point
	RandomProcessRSSBytes                                                 int64
	Damage                                                                damage
}
type distribution struct {
	N             int
	P50, P95, Max int64
	WorstSample   string
}
type cache struct{ Requests, Hits, Misses uint64 }
type group struct {
	Metrics map[string]distribution
	Cache   map[string]cache
}
type report struct {
	Candidate, BinarySHA256, Go, OS, Arch, Machine, StartedUTC, FinishedUTC, PageCache string
	Seed, Parallelism                                                                  int
	Prefetch                                                                           bool
	Samples                                                                            []sample
	Summary                                                                            map[string]group
}

func require(ok bool, what string) {
	if !ok {
		panic(what)
	}
}
func digestOK(s string) bool { _, err := hex.DecodeString(s); return len(s) == 64 && err == nil }
func targets(first, last int64) []int64 {
	require(first >= 0 && last > first && last < 4000000, "time range")
	r := rand.New(rand.NewSource(42))
	out := make([]int64, 100)
	for i := range out {
		out[i] = first + r.Int63n(last-first+1)
	}
	return out
}
func rank(values []int64, worst string) distribution {
	slices.Sort(values)
	n := len(values)
	return distribution{n, values[(n*50-1)/100], values[(n*95-1)/100], values[n-1], worst}
}
func validPoint(p, ref point, kind string) bool {
	if p.Cost.NS <= 0 || p.TargetMS != ref.TargetMS || p.AtMS != ref.AtMS || p.Window != ref.Window || p.SHA256 != ref.SHA256 || !digestOK(p.SHA256) || p.AtMS > p.TargetMS || p.Window < 0 {
		return false
	}
	if p.Hits > 2 || p.Misses > 2 || p.Hits+p.Misses > 2 {
		return false
	}
	switch kind {
	case "offline":
		return p.Cost.RSSBytes > 0 && p.Hits+p.Misses == 0
	case "cold":
		return p.Cost.RSSBytes > 0 && p.Hits == 0 && p.Misses > 0
	case "random":
		return p.Hits+p.Misses > 0
	case "repeat":
		return p.Hits > 0 && p.Misses == 0
	}
	return false
}
func validate(s sample, i int) {
	require(s.Name == names[i] && s.Tracks["world"] == windows[i], "wrong sample or world count")
	for _, k := range []string{"players", "entities", "events", "commands", "map", "fow"} {
		require(s.Tracks[k] > 0, "track missing "+k)
	}
	for _, d := range []string{s.SourceSHA256, s.PackSHA256, s.RootSHA256, s.ManifestSHA256} {
		require(digestOK(d), "digest")
	}
	require(s.SourceBytes > 0 && s.RawBytes > 0 && s.PackedBytes > 0 && s.IndexBytes > 0 && s.Size == s.IndexBytes+s.PackedBytes+48 && s.PackedOverRaw == float64(s.PackedBytes)/float64(s.RawBytes), "storage")
	for _, m := range []cost{s.Import, s.Build, s.Export} {
		require(m.NS > 0 && m.RSSBytes > 0, "phase metrics")
	}
	require(s.RandomProcessRSSBytes > 0 && len(s.Cold) == 3 && len(s.Offline) == 3 && len(s.Random) == 100 && len(s.Repeat) == 100 && len(s.Reference) == 101, "measurement count")
	require(s.Reference[0].TargetMS == s.FirstMS, "cold target")
	for j := range s.Cold {
		require(validPoint(s.Cold[j], s.Reference[0], "cold") && validPoint(s.Offline[j], s.Reference[0], "offline"), "first read")
	}
	for j, t := range targets(s.FirstMS, s.LastMS) {
		ref := s.Reference[j+1]
		require(ref.TargetMS == t && validPoint(s.Random[j], ref, "random") && validPoint(s.Repeat[j], ref, "repeat"), fmt.Sprintf("seek %d", j))
	}
	d := s.Damage
	require(d.BlockID > 0 && d.FirstMS > s.FirstMS && d.LastMS >= d.FirstMS && d.NextMS > d.LastMS && d.NextMS <= s.LastMS && digestOK(d.ExpectedSHA256) && d.ExpectedSHA256 == d.RecoveredSHA256, "damage")
}

func summarize(rows []sample) group {
	g := group{map[string]distribution{}, map[string]cache{}}
	vals := map[string][]int64{}
	worst := map[string]string{}
	maxes := map[string]int64{}
	for _, s := range rows {
		add := func(k string, v int64) {
			vals[k] = append(vals[k], v)
			if v > maxes[k] || worst[k] == "" {
				maxes[k] = v
				worst[k] = s.Name
			}
		}
		for k, m := range map[string]cost{"import": s.Import, "build": s.Build, "export": s.Export} {
			add(k+"_ns", m.NS)
			add(k+"_rss_bytes", m.RSSBytes)
		}
		add("source_bytes", s.SourceBytes)
		add("raw_bytes", s.RawBytes)
		add("packed_bytes", s.PackedBytes)
		add("index_bytes", s.IndexBytes)
		add("file_bytes", s.Size)
		add("packed_over_raw_ppm", int64(s.PackedOverRaw*1e6+0.5))
		add("random_process_rss_bytes", s.RandomProcessRSSBytes)
		for k, list := range map[string][]point{"cold": s.Cold, "offline": s.Offline, "random": s.Random, "repeat": s.Repeat} {
			for _, p := range list {
				add(k+"_ns", p.Cost.NS)
				if k == "cold" || k == "offline" {
					add(k+"_rss_bytes", p.Cost.RSSBytes)
				}
				if k != "offline" {
					c := g.Cache[k]
					c.Requests++
					c.Hits += p.Hits
					c.Misses += p.Misses
					g.Cache[k] = c
				}
			}
		}
	}
	for k, v := range vals {
		g.Metrics[k] = rank(v, worst[k])
	}
	return g
}
func summary(rows []sample) map[string]group {
	require(len(rows) == 7, "seven samples required")
	g := map[string]group{"30min": summarize(rows[:3]), "60min": summarize(rows[3:6]), "32min": summarize(rows[6:])}
	seen := map[string]bool{}
	for i, s := range rows {
		validate(s, i)
		require(!seen[s.ManifestSHA256], "duplicate input")
		seen[s.ManifestSHA256] = true
		g[s.Name] = summarize(rows[i : i+1])
	}
	return g
}
