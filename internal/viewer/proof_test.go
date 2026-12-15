package viewer

import (
	"encoding/json"
	"net/http/httptest"
	"os"
	"slices"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

func readProof(t *testing.T, idx *proofIndex, query string, status int) proofPage {
	t.Helper()
	v := &review{proof: idx}
	if idx != nil {
		v.match.ID = idx.facts.ID
		v.match.Source = "sage"
		if idx.facts.Source == "recording" {
			v.match.Source = "commands"
		}
	}
	req := httptest.NewRequest("GET", local+"/api/proof?"+query, nil)
	w := httptest.NewRecorder()
	(&app{review: v}).ServeHTTP(w, req)
	if w.Code != status {
		t.Fatalf("%q returned %d, expected %d", query, w.Code, status)
	}
	var page proofPage
	if status == 200 {
		if err := json.Unmarshal(w.Body.Bytes(), &page); err != nil {
			t.Fatal(err)
		}
		if page.Match != idx.facts.ID || page.View != "spectator" || page.Rules != engine.Rules ||
			page.Point.ID != req.URL.Query().Get("id") || page.Context == nil || len(page.Evidence) != len(page.Point.Evidence) {
			t.Fatal("incorrect candidate identity or coverage")
		}
		for i, row := range page.Evidence {
			if row.Ref != page.Point.Evidence[i] || row.Ref.At > page.Point.End {
				t.Fatal("misaligned citation")
			}
		}
	}
	return page
}

func TestProofCommands(t *testing.T) {
	x := &engine.Facts{ID: "recording", Source: "recording", Tracks: map[string]int64{"commands": 6}, Events: []engine.Event{
		{Source: "commands", Row: 1, At: 101, Side: 1, Kind: "move"},
		{Source: "commands", Row: 2, At: 1500, Side: 1, Kind: "move"},
		{Source: "commands", Row: 3, At: 2100, Side: 1, Kind: "build", ByteOffset: 320, ByteLength: 52},
		{Source: "commands", Row: 4, At: 2100, Side: 2, Kind: "build"},
		{Source: "commands", Row: 5, At: 2110, Side: -1, Kind: "unknown"},
		{Source: "commands", Row: 6, At: 7101, Side: 1, Kind: "move"},
	}}
	r, err := engine.Analyze(x)
	if err != nil {
		t.Fatal(err)
	}
	idx := indexProof(x, r)
	for _, p := range r.Candidates {
		page := readProof(t, idx, "id="+p.ID, 200)
		if page.Source != "commands" {
			t.Fatal("wrong source")
		}
		switch {
		case p.Kind == "build_order" && p.Side == 1:
			e := page.Evidence[0].Event
			if e == nil || e.Row != 3 || e.ByteOffset != 320 || e.ByteLength != 52 || len(page.Context) != 1 || page.Context[0].Ref.Row != 2 {
				t.Fatalf("wrong command or context: %+v", page)
			}
		case p.Side == -1:
			if len(page.Context) != 0 || page.Evidence[0].Event.Side != -1 {
				t.Fatal("invented issuer")
			}
		case p.Kind == "unclassified":
			if len(page.Evidence) != 3 || page.Evidence[2].Ref.Row != 6 {
				t.Fatal("lost low-priority commands")
			}
		}
	}
	for _, query := range []string{"", "id=", "id=a&id=b", "id=a&row=3", "source=commands"} {
		readProof(t, idx, query, 400)
	}
	readProof(t, idx, "id=pattern", 404)
	readProof(t, idx, "id="+r.Candidates[0].ID+"&view=player", 403)
	readProof(t, nil, "id=demo", 404)
	r.Summary.View = "player"
	if indexProof(x, r) != nil {
		t.Fatal("accepted player view")
	}
	r.Summary.View, r.Summary.Match = "spectator", "unrelated"
	if indexProof(x, r) != nil {
		t.Fatal("accepted cross-match report")
	}
	r.Summary.Match = x.ID
	r.Candidates[0].Evidence[0].At++
	if indexProof(x, r) != nil {
		t.Fatal("accepted shifted source time")
	}
}

func TestProofLocalSources(t *testing.T) {
	for _, env := range []string{"AOE_PLAYBACK_KOTD4", "ACADEMY_E2E_ZIP"} {
		t.Run(env, func(t *testing.T) {
			source := os.Getenv(env)
			if source == "" {
				t.Skip("local source not configured")
			}
			v, err := load(source, t.TempDir())
			if err != nil {
				t.Fatal(err)
			}
			if v.proof == nil || len(v.proof.points) == 0 {
				t.Fatal("missing proof index")
			}
			checked := map[string]bool{}
			var built, prior bool
			for _, e := range v.match.Events {
				if !e.Report {
					if _, exists := v.proof.points[e.ID]; exists {
						t.Fatal("pattern inherited report evidence")
					}
					continue
				}
				page := readProof(t, v.proof, "view=spectator&id="+e.ID, 200)
				p := page.Point
				if checked[e.ID] || p.Start != e.AtMS || p.End != e.EndMS || p.Side != e.Side || p.Priority != e.Priority ||
					p.Kind != e.Kind || v.match.Source != page.Source {
					t.Fatal("viewer/report mismatch")
				}
				if env == "AOE_PLAYBACK_KOTD4" && p.Kind == "dual_range" && p.Start == 929995 && p.Side == 2 {
					for _, row := range page.Evidence {
						if row.Event != nil && row.Event.Entity == 2737 && row.Event.Tag == "constructed" && row.Ref.At == 920995 {
							built = true
						}
						if row.Frame != nil && row.Ref.At == 928979 && len(row.Frame.Sites) < 2 {
							prior = true
						}
					}
				}
				checked[e.ID] = true
			}
			if env == "AOE_PLAYBACK_KOTD4" && (!built || !prior) {
				t.Fatal("missing earlier construction or comparison window")
			}
			if len(checked) != len(v.proof.points) {
				t.Fatal("dropped candidate")
			}
			t.Logf("verified all %d report candidates", len(checked))
		})
	}
}

func TestProofTransient(t *testing.T) {
	x := &engine.Facts{ID: "between", Source: "sage", Clock: []int64{0, 1000},
		Frames: []engine.Frame{{Side: 2, Window: 0}, {Side: 2, Window: 1, At: 1000}},
		Events: []engine.Event{
			{Source: "events", Row: 1, At: 101, Side: 2, Kind: "lifeCycle", Entity: 42, Tag: "underConstruction"},
			{Source: "commands", Row: 1, At: 997, Side: 2, Kind: "cancelbuild", Units: []int{42}},
		},
		Transients: []engine.Life{{ID: 42, Side: 2, Row: 7, Created: 101, Deleted: 999}},
	}
	r, err := engine.Analyze(x)
	if err != nil || len(r.Candidates) != 1 || r.Candidates[0].Kind != "cancel_build" {
		t.Fatal(err, r)
	}
	page := readProof(t, indexProof(x, r), "id="+r.Candidates[0].ID, 200)
	if len(page.Evidence) != 3 || page.Evidence[0].Event.Entity != 42 || page.Evidence[1].Event.At != 997 ||
		*page.Evidence[2].Life != x.Transients[0] || len(page.Context) != 2 ||
		page.Context[0].Frame.Window != 0 || page.Context[1].Frame.At != 1000 {
		t.Fatal("lost between-frame sources or substituted nearby frames")
	}
	x.Tracks = map[string]int64{"entities": 6}
	if indexProof(x, r) != nil {
		t.Fatal("accepted entity row beyond track")
	}
}

func TestProofEarlyConstruction(t *testing.T) {
	var zero float32
	x := &engine.Facts{ID: "range", Source: "sage", Clock: []int64{9000, 10000, 11000},
		Tracks: map[string]int64{"entities": 10},
		Frames: []engine.Frame{
			{Side: 1, Window: 0, At: 9000},
			{Side: 1, Window: 1, At: 10000, Sites: []engine.Site{
				{Master: 87, ID: 42, Row: 1, Task: 4, Work: &zero},
				{Master: 87, ID: 43, Row: 2, Task: 7, Work: &zero},
				{Master: 99, ID: 44, Row: 3},
			}},
			{Side: 1, Window: 2, At: 11000},
			{Side: 2, Window: 1, At: 10000},
		},
		Events: []engine.Event{
			{Source: "events", Row: 1, At: 555, Side: 1, Entity: 42, Kind: "lifeCycle", Tag: "constructed"},
			{Source: "events", Row: 2, At: 700, Side: 1, Entity: 42, Kind: "lifeCycle", Tag: "died"},
			{Source: "events", Row: 3, At: 1500, Side: 1, Entity: 42, Kind: "lifeCycle", Tag: "constructed"},
		},
	}
	r, err := engine.Analyze(x)
	if err != nil || len(r.Candidates) != 1 || r.Candidates[0].Kind != "dual_range" {
		t.Fatal(err, r)
	}
	page := readProof(t, indexProof(x, r), "id="+r.Candidates[0].ID, 200)
	if page.Source != "sage" || len(page.Evidence) != 5 || len(page.Evidence[0].Frame.Sites) != 2 ||
		page.Evidence[0].Frame.Side != 1 || len(x.Frames[1].Sites) != 3 || page.Evidence[1].Site.ID != 42 ||
		page.Evidence[2].Event.At != 1500 || page.Evidence[4].Frame.Window != 0 {
		t.Fatal("wrong generation or missing earlier cited row")
	}
	if len(page.Context) != 1 || page.Context[0].Frame.At != 11000 || slices.Contains(page.Point.Evidence, page.Context[0].Ref) {
		t.Fatal("context overlapped citations")
	}
}
