package academy

import (
	"encoding/json"
	"fmt"
	"reflect"
	"strings"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/ingest"
	"github.com/YJM1024/aoe2-academy/internal/recording"
)

func catalogDB(t *testing.T) *Service {
	t.Helper()
	s, err := Open(t.TempDir())
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { s.Close() })
	return s
}

func catalogFixture(t *testing.T, s *Service, n int, food float32, parser string, rec *recording.Report) string {
	t.Helper()
	id := fmt.Sprintf("%064x", n)
	x := &engine.Facts{ID: id, Source: "sage", Clock: []int64{0, 1000}, Gaps: []string{"/private/hidden"}}
	var attachment any
	if rec != nil {
		x.Source, x.Clock, attachment = "recording", nil, rec
	} else {
		for side := 1; side <= 2; side++ {
			f := engine.Frame{Side: side}
			if food >= 0 {
				f.Food = &food
			}
			x.Frames = append(x.Frames, f)
		}
	}
	for i := 0; i < n; i++ {
		x.Events = append(x.Events, engine.Event{At: int64(i+1) * 10, Side: 1, Source: "commands", Row: i + 1, Kind: "build"})
	}
	r, err := engine.Analyze(x)
	if err != nil {
		t.Fatal(err)
	}
	k := keyFor(id)
	if parser != "" {
		k.Parser = parser
	}
	if err := s.repo.Commit(k, x.Source, x, attachment, r); err != nil {
		t.Fatal(err)
	}
	return id
}

func catalogRow(id string, n, side int, player string) string {
	return fmt.Sprintf("%s,r%d,g%d,tournament,cup-a,%d,1v1,rm,rms-9,100,%d,%s,b12,franks\n", id, n, n, n, side, player)
}

func catalogQuery(t *testing.T, s *Service, q CatalogQuery, data string) *CatalogResult {
	t.Helper()
	got, err := s.Catalog(q, strings.NewReader(catalogHeader+"\n"+data))
	if err != nil {
		t.Fatal(err)
	}
	return got
}

func TestCatalogScopeAndSearch(t *testing.T) {
	s := catalogDB(t)
	a := catalogFixture(t, s, 1, 25, "", nil)
	b := catalogFixture(t, s, 2, 50, "", nil)
	hidden := catalogFixture(t, s, 3, 75, "", nil)
	data := catalogRow(a, 1, 1, "p1") +
		strings.ReplaceAll(catalogRow(a, 1, 2, "p2"), "b12,franks", "b16,celts") +
		strings.ReplaceAll(catalogRow(b, 2, 1, "p1"), "tournament,cup-a,2", "ladder,,")
	q := CatalogQuery{Type: "tournament", Series: "cup-a", Map: "rms-9", Build: "100", Player: "p1", Civ: "franks", Band: "b12"}
	result := catalogQuery(t, s, q, data)
	if len(result.Matches) != 1 || result.Matches[0].Match != a || len(result.MetadataSHA256) != 64 {
		t.Fatal(result)
	}
	q.Civ = "celts"
	if len(catalogQuery(t, s, q, data).Matches) != 0 {
		t.Fatal("combined filters across separate players")
	}
	got := catalogQuery(t, s, CatalogQuery{Type: "ladder", Player: "p1"}, data)
	if len(got.Matches) != 1 || got.Matches[0].Match != b || len(got.Matches[0].Seats) != 1 {
		t.Fatal(got)
	}
	all := catalogQuery(t, s, CatalogQuery{}, data)
	raw, _ := json.Marshal(all)
	if all.Count != 2 || len(all.Matches) != 2 || strings.Contains(string(raw), hidden) || strings.Contains(string(raw), "private") {
		t.Fatal(string(raw))
	}
	unscoped, err := s.Catalog(CatalogQuery{}, nil)
	if err != nil || len(unscoped.Matches) != 3 || unscoped.Matches[0].Type != "" || unscoped.Matches[0].Map != "" || unscoped.Matches[0].Seats[0].Player != "" {
		t.Fatal("metadata persisted", unscoped, err)
	}
	if _, err := catalogDB(t).Catalog(CatalogQuery{}, strings.NewReader(catalogHeader+"\n"+data)); err == nil {
		t.Fatal("accepted missing local data")
	}
}

func TestCatalogSeries(t *testing.T) {
	s := catalogDB(t)
	a := catalogFixture(t, s, 3, 10, "", nil)
	b := catalogFixture(t, s, 2, 20, "", nil)
	c := catalogFixture(t, s, 4, 30, "", nil)
	d := catalogFixture(t, s, 5, 40, "", nil)
	data := strings.ReplaceAll(strings.ReplaceAll(catalogRow(b, 2, 2, "p1"), "rms-9", "arena"), "franks", "celts") +
		catalogRow(a, 1, 1, "p1") + strings.ReplaceAll(catalogRow(c, 3, 1, "p1"), "cup-a", "cup-b") +
		catalogRow(d, 4, 1, "p1")
	q := CatalogQuery{Mode: "series", Series: "cup-a"}
	got := catalogQuery(t, s, q, data)
	if len(got.Matches) != 3 || got.Matches[0].Match != a || got.Matches[1].Match != b || got.Matches[2].Comparison != "no_previous_round" {
		t.Fatal(got)
	}
	one, two := got.Matches[0], got.Matches[1]
	p := two.Seats[0]
	if two.PreviousMap != "rms-9" || two.Map != "arena" || p.Civ != "celts" || p.PreviousCiv != "franks" || p.PreviousSide != 1 ||
		len(p.Changes) != 1 || p.Changes[0].Kind != "pattern/repeat_build" || p.Changes[0].Before != 1 || p.Changes[0].After != 0 {
		t.Fatal(two)
	}
	study, err := s.Study(a, 10000, false)
	if err != nil || study.Behaviors.Patterns[0].ID != one.Seats[0].Signals[0].FirstID {
		t.Fatal("pattern cannot be traced", err)
	}
	diff := catalogQuery(t, s, q, strings.Replace(data, ",100,", ",101,", 1)).Matches[1]
	if diff.Comparison != "build" || len(diff.Seats[0].Changes) > 0 {
		t.Fatal(diff)
	}
}

func TestCatalogPeers(t *testing.T) {
	s := catalogDB(t)
	var data string
	for i, v := range []float32{5, 0, 20, -1, 40, 50, 60, 70, 80, 90, 100, 110} {
		n := i + 1
		parser := ""
		if n == 10 {
			parser = ingest.LegacyVersion
		}
		id := catalogFixture(t, s, n, v, parser, nil)
		row := catalogRow(id, n, 1, fmt.Sprintf("p%d", n))
		switch n {
		case 1:
			row += catalogRow(id, n, 2, "p11") // another slot from target game
		case 5:
			row = strings.Replace(row, ",100,", ",101,", 1)
		case 6:
			row = strings.Replace(row, "rms-9", "arena", 1)
		case 7:
			row = strings.Replace(row, "p7", "p1", 1)
		case 8:
			row = strings.Replace(row, "b12", "b13", 1)
		case 9:
			row = strings.Replace(row, "1v1", "2v2", 1)
		case 11:
			row = strings.Replace(row, ",rm,", ",dm,", 1)
		case 12:
			row = strings.Replace(row, "tournament,cup-a,12", "ladder,,", 1)
		}
		data += row
	}
	q := CatalogQuery{Mode: "peers", Match: fmt.Sprintf("%064x", 1), Side: 1, Metric: "food_sample_mean"}
	got := catalogQuery(t, s, q, data).Reference
	expected := map[string]int{"build": 1, "map": 1, "player_or_band": 2, "format": 1, "parser": 1, "ruleset": 1, "type": 1, "missing_metric": 1}
	if got.N != 2 || got.Games != 2 || got.Players != 2 || got.Missing != 1 || *got.Min != 0 || *got.Max != 20 || *got.Median != 10 ||
		*got.TargetMinusMedian != -5 || got.Samples[0].Metric.Denominator != 1 || !reflect.DeepEqual(got.ExcludedGames, expected) {
		t.Fatal(got)
	}
	q.Metric = "gold_time_mean"
	none := catalogQuery(t, s, q, data).Reference
	if none.N != 0 || none.Target.Metric != nil || none.Median != nil || none.Min != nil || none.TargetMinusMedian != nil || none.Missing != 3 {
		t.Fatal(none)
	}
}

func TestCatalogRejectsInvalidSheet(t *testing.T) {
	s := catalogDB(t)
	a := catalogFixture(t, s, 1, 0, "", &recording.Report{Build: 100, Players: 2, MapID: 9})
	b := catalogFixture(t, s, 2, 0, "", nil)
	got, err := s.Catalog(CatalogQuery{Build: "100", Map: "rms-9"}, nil)
	if err != nil || len(got.Matches) != 1 || !got.Matches[0].HeaderMap || !got.Matches[0].HeaderBuild {
		t.Fatal(got, err)
	}
	valid := catalogRow(a, 1, 1, "p1")
	series := catalogQuery(t, s, CatalogQuery{Mode: "series", Series: "cup-a"}, valid)
	if len(series.Matches[0].Seats[0].Signals) != 1 {
		t.Fatal(series)
	}
	if _, err := s.Clip(a, series.Matches[0].Seats[0].Signals[0].FirstID, 100); err != nil {
		t.Fatal(err)
	}
	for _, change := range [][2]string{
		{"rms-9", "rms-0"}, {"rms-9", "rms-09"}, {"b12", "unknown"}, {"b12", "null"},
		{"rms-9", "rms-8"}, {",100,", ",101,"}, {"1v1", "2v2"}, {",1,p1", ",2,p1"},
		{",1,p1", ",9,p1"}, {",r1,", ",,"}, {"r1,", "/private/file,"}, {"p1", "private-user"},
		{"tournament", "ladder"}, {"cup-a,1", "cup-a,0"}, {"cup-a,1", ",1"}, {",100,", ",0100,"},
		{"b12", "b12,extra"}, {"g1", "g1\x00"}, {"g1", "g1\n"}, {a, "123"},
	} {
		invalid := strings.Replace(valid, change[0], change[1], 1)
		out, err := s.Catalog(CatalogQuery{}, strings.NewReader(catalogHeader+"\n"+invalid))
		if err == nil || out != nil || strings.Contains(err.Error(), "private") {
			t.Fatalf("unexpected success or leakage %v %v", change, err)
		}
	}
	for _, invalid := range []string{"", valid + valid, valid + catalogRow(b, 1, 1, "p2"),
		valid + strings.Replace(catalogRow(b, 2, 1, "p1"), "cup-a,2", "cup-a,1", 1),
		catalogRow(b, 2, 1, "p2") + catalogRow(b, 2, 2, "p2"), strings.Repeat("x", 4<<20)} {
		if got, err := s.Catalog(CatalogQuery{}, strings.NewReader(catalogHeader+"\n"+invalid)); err == nil || got != nil {
			t.Fatal("invalid or duplicate sheet accepted")
		}
	}
}
