package viewer

import (
	"encoding/json"
	"fmt"
	"net/http/httptest"
	"os"
	"slices"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

func readProduction(t *testing.T, v *review, q string, status int) productionPage {
	t.Helper()
	req := httptest.NewRequest("GET", local+"/api/production?"+q, nil)
	w := httptest.NewRecorder()
	(&app{review: v}).ServeHTTP(w, req)
	if w.Code != status {
		t.Fatalf("%q: got %d, expected %d", q, w.Code, status)
	}
	var p productionPage
	if status == 200 {
		if err := json.Unmarshal(w.Body.Bytes(), &p); err != nil {
			t.Fatal(err)
		}
		if p.Match != v.match.ID || p.Source != v.match.Source || p.View != "spectator" ||
			p.Queue != "unknown" || p.Items == nil || p.Missing == nil ||
			p.Limit != productionPageSize || len(p.Items) != min(p.Limit, p.Total-p.Offset) ||
			w.Header().Get("Cache-Control") != "no-store" {
			t.Fatal("bad production page", p)
		}
		for i, r := range p.Items {
			if r.At > p.MS || (i > 0 && r.At > p.Items[i-1].At) {
				t.Fatal("time leak or ordering error", r)
			}
			for _, prior := range r.Prior {
				if prior.At >= r.At {
					t.Fatal("future evidence", r)
				}
			}
		}
	}
	return p
}

func TestProductionAPIPagingAndScope(t *testing.T) {
	x := &engine.Facts{ID: "test", Source: "recording", CommandEnd: 75}
	for i := 1; i <= 70; i++ {
		x.Events = append(x.Events, engine.Event{Source: "commands", At: int64(i), Row: i, Kind: "queue", Side: i%2 + 1})
	}
	x.Events = append(x.Events, engine.Event{Source: "commands", At: 33, Row: 71, Kind: "build", Side: -1})
	v := &review{match: match{ID: x.ID, Source: "commands"}, production: indexProduction(x, engine.BehaviorSet{})}
	for _, offset := range []int{0, 20, 30} {
		p := readProduction(t, v, fmt.Sprintf("view=spectator&kind=queue&side=1&ms=60&offset=%d", offset), 200)
		if p.Total != 30 || p.Offset != offset || p.Kind != "queue" || p.Side != "1" || p.MS != 60 {
			t.Fatal("wrong filtered total or query", p)
		}
		for i, r := range p.Items {
			if r.Source != "commands" || r.Row != 60-2*(offset+i) || r.Kind != "queue_order" || r.Side != 1 {
				t.Fatal(r)
			}
		}
	}
	if p := readProduction(t, v, "ms=33&side=unknown", 200); p.Total != 1 || p.Items[0].Side != -1 {
		t.Fatal(p)
	}
	for _, query := range []string{"ms=0", "ms=32&side=unknown", "ms=75&kind=progress"} {
		if p := readProduction(t, v, query, 200); p.Total != 0 {
			t.Fatal(p)
		}
	}
	for _, query := range []string{"", "ms=-1", "ms=76", "ms=12.5", "ms=1&ms=2", "ms=1&kind=closed", "ms=1&side=0",
		"ms=1&side=9", "ms=1&side=all&side=1", "ms=1&offset=-1", "ms=1&offset=2", "ms=1&offset=99999999999", "ms=1&id=test"} {
		readProduction(t, v, query, 400)
	}
	readProduction(t, v, "ms=1&view=player", 403)
	v.match.ID = "wrong"
	readProduction(t, v, "ms=1", 404)
	v.match.ID, v.match.Source = x.ID, "sage"
	readProduction(t, v, "ms=1", 404)
	readProduction(t, demo(), "ms=1", 404)
}

func TestProductionCancelCutoff(t *testing.T) {
	x := &engine.Facts{ID: "test", Source: "sage", Clock: []int64{100, 200},
		Tracks: map[string]int64{"events": 1, "commands": 1, "entities": 1},
		Events: []engine.Event{
			{At: 120, Side: 2, Source: "events", Row: 1, Entity: 9, Kind: "lifeCycle", Tag: "underConstruction"},
			{At: 121, Side: 2, Source: "commands", Row: 1, Units: []int{9}, Kind: "cancelbuild"},
		}, Transients: []engine.Life{{ID: 9, Side: 2, Row: 1, Created: 120, Deleted: 135}}}
	b, err := engine.DeriveBehaviors(x)
	if err != nil {
		t.Fatal(err)
	}
	v := &review{match: match{ID: x.ID, Source: x.Source}, production: indexProduction(x, b)}
	readProduction(t, v, "ms=99", 400)
	readProduction(t, v, "ms=201", 400)
	after := readProduction(t, v, "ms=135&kind=cancel", 200)
	if after.Total != 2 || after.Items[0].Kind != "cancel_build" || len(after.Items[0].Prior) != 2 {
		t.Fatal(after)
	}
	before := readProduction(t, v, "ms=134&kind=cancel", 200)
	if before.Total != 1 || before.Items[0].Kind != "cancelbuild_order" || len(before.Items[0].Prior) > 0 {
		t.Fatal(before)
	}
	x.Tracks = map[string]int64{"events": 1}
	x.Events, x.Transients = x.Events[:1], nil
	v.production = indexProduction(x, engine.BehaviorSet{})
	if p := readProduction(t, v, "ms=200", 200); !slices.Equal(p.Missing, []string{"commands", "entities"}) || p.Total != 1 {
		t.Fatal(p)
	}
}

func TestProductionKotD4(t *testing.T) {
	dir := os.Getenv("AOE_PLAYBACK_KOTD4")
	if dir == "" {
		t.Skip("set AOE_PLAYBACK_KOTD4 to SAGE export")
	}
	v, err := load(dir, t.TempDir())
	if err != nil {
		t.Fatal(err)
	}
	for _, tc := range []struct{ ms, row, total int }{{930997, 1625149, 1055}, {929995, 1623311, 1052}} {
		p := readProduction(t, v, fmt.Sprintf("ms=%d&side=2&kind=progress", tc.ms), 200)
		if p.Total != tc.total || !slices.ContainsFunc(p.Items, func(r engine.ProductionRecord) bool {
			return r.Row == tc.row && int(r.At) == tc.ms && r.Source == "entities" && *r.Entity == 2737 && *r.Task == 4 && r.Work != nil
		}) {
			t.Fatal("missing range observation", p)
		}
	}
	p := readProduction(t, v, "ms=920995&side=2&kind=building", 200)
	if p.Items[0].Kind != "construction_completed" || p.Items[0].Row != 1468 || *p.Items[0].Entity != 2737 {
		t.Fatal(p)
	}
	if p := readProduction(t, v, "ms=1909997&side=unknown&kind=queue", 200); p.Total != 307 {
		t.Fatal("unknown issuers lost", p.Total)
	}
}

func TestProductionDE(t *testing.T) {
	source := os.Getenv("ACADEMY_E2E_ZIP")
	if source == "" {
		t.Skip("set ACADEMY_E2E_ZIP to the DE recording or its ZIP")
	}
	v, err := load(source, t.TempDir())
	if err != nil {
		t.Fatal(err)
	}
	if v.match.Source != "commands" {
		t.Fatal("expected command-only recording")
	}
	counts := map[string]int{}
	for offset := 0; ; {
		p := readProduction(t, v, fmt.Sprintf("ms=%d&offset=%d", v.match.LastMS, offset), 200)
		for _, r := range p.Items {
			if r.Source != "commands" || len(r.Prior) != 0 || r.Work != nil {
				t.Fatal("recording gained state evidence", r)
			}
			counts[r.Kind]++
		}
		offset += len(p.Items)
		if offset == p.Total {
			break
		}
	}
	if counts["build_order"] == 0 || counts["queue_order"] == 0 || counts["research_order"] == 0 {
		t.Fatal("expected known orders", counts)
	}
	t.Log("recognized orders", counts)
}
