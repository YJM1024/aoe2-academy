package architecture

import (
	"fmt"
	"maps"
	"math/big"
	"slices"
	"strconv"
	"strings"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/exchange"
	"github.com/YJM1024/aoe2-academy/internal/recording"
)

func TestCommandStreamMatrix(t *testing.T) {
	const pattern = "[0-9]+ [|] `0x"
	matrix := tableRows(t, read(t, "match.md"), pattern, 3)
	sources := tableRows(t, read(t, "../../internal/recording/SOURCES.md"), pattern, 5)
	if len(matrix) != 4 || len(sources) != 4 {
		t.Fatal("review the four command layouts", matrix, sources)
	}
	seen := map[uint32]bool{}
	for i, row := range matrix {
		var build, code uint32
		_, err := fmt.Sscanf(row[0]+" "+row[1], "%d `0x%x`", &build, &code)
		if err != nil || seen[build] || !slices.Equal(row[:2], sources[i][:2]) || !recording.SupportsStream(build, code) {
			t.Fatalf("unsupported, inconsistent or duplicate layout %v", row)
		}
		seen[build] = true
		if recording.SupportsStream(build, code+1) || recording.SupportsStream(160062, code) {
			t.Fatalf("unverified combination accepted for %v", row)
		}
	}
}

func TestMetricVectors(t *testing.T) {
	doc := read(t, "match.md")
	x, err := exchange.Read(strings.NewReader(read(t, "../../internal/exchange/testdata/example.ndjson")))
	if err != nil {
		t.Fatal(err)
	}
	r, err := engine.Analyze(x)
	if err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(doc, "`"+r.Summary.Rules+"`") {
		t.Fatal("review the metric examples for", r.Summary.Rules)
	}
	b := *x
	b.ID = "synthetic-B"
	b.CommandEnd = 200
	b.Tracks = maps.Clone(x.Tracks)
	b.Tracks["commands"], b.Tracks["events"] = 3, 4
	b.Tracks["entities"] += 2
	b.Frames = slices.Clone(x.Frames)
	b.Frames[1].CombatEntities = map[int]int{4: 2}
	b.Events = append(slices.Clone(x.Events),
		engine.Event{At: 60, Side: 1, Source: "commands", Row: 2, Kind: "build"},
		engine.Event{At: 70, Side: 1, Source: "commands", Row: 3, Kind: "research"},
		engine.Event{At: 80, Side: 1, Source: "events", Row: 1, Kind: "lifeCycle", Tag: "underConstruction"},
		engine.Event{At: 90, Side: 1, Source: "events", Row: 2, Kind: "lifeCycle", Tag: "constructed"},
		engine.Event{At: 100, Side: 1, Source: "events", Row: 3, Kind: "techStatus", Tag: "completed"},
		engine.Event{At: 110, Side: 1, Source: "events", Row: 4, Kind: "garrison", Tag: "garrisoned"},
	)
	samples := map[string][]engine.MetricDomain{"A": engine.Metrics(x, r), "B": engine.Metrics(&b, nil)}
	seen := map[string]bool{}
	domains := map[string]bool{}
	for _, row := range tableRows(t, doc, "[AB] [|] M", 8) {
		sample, domain, key := row[0], "metric."+row[1], row[2]
		id := domain + "." + key
		if seen[id] {
			t.Fatal("duplicate metric example", id)
		}
		seen[id], domains[domain] = true, true
		i := slices.IndexFunc(samples[sample], func(d engine.MetricDomain) bool { return d.ID == domain })
		if i < 0 {
			t.Fatal("unknown metric domain", domain)
		}
		d := samples[sample][i]
		if d.View != "spectator" || d.Gap == "" {
			t.Fatal("missing scope or limits", d)
		}
		if key == "unknown" {
			if d.Status != "unknown" || len(d.Values) != 0 || strings.Join(row[3:7], "") != "————" {
				t.Fatal("unsupported metric gained a value", row, d)
			}
			continue
		}
		j := slices.IndexFunc(d.Values, func(m engine.MetricValue) bool { return m.Key == key })
		if j < 0 {
			t.Fatal("missing metric", row)
		}
		m := d.Values[j]
		want, ok := new(big.Rat).SetString(row[3])
		if !ok {
			t.Fatal("expected a number or fraction", row)
		}
		value, _ := want.Float64()
		side := 1
		if domain == "metric.M01" {
			side = 0
		}
		if m.Side != side || d.Status != "partial" || m.Source == "" || m.Value == nil || *m.Value != value ||
			m.Unit != row[4] || strconv.FormatInt(m.Denominator, 10) != row[5] || m.DenominatorUnit != row[6] {
			t.Fatalf("cannot reproduce %v, got %+v", row, m)
		}
		if strings.HasSuffix(key, "_last") && (m.At == nil || *m.At != 200) {
			t.Fatalf("wrong observation time %v", row)
		}
	}
	if len(seen) != 25 || len(domains) != 16 {
		t.Fatalf("review example coverage: %d vectors, %d domains", len(seen), len(domains))
	}
	for _, d := range engine.Metrics(&b, r) {
		if d.Status != "unknown" || len(d.Values) > 0 {
			t.Fatal("report from another match contributed to", d)
		}
	}
}
