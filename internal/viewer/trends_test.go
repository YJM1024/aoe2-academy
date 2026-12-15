package viewer

import (
	"encoding/json"
	"github.com/YJM1024/aoe2-academy/internal/engine"
	"net/http"
	"net/http/httptest"
	"reflect"
	"testing"
)

func TestTrendTimeline(t *testing.T) {
	zero := float32(0)
	capRaw := float32(35)
	x := &engine.Facts{ID: "one", Source: "sage", Clock: []int64{10, 1010, 2010, 9010}, Frames: []engine.Frame{
		{Window: 0, At: 10, Side: 1, Wood: &zero, MaxPopRaw: &capRaw},
		{Window: 3, At: 9010, Side: 1}, {Window: 0, At: 10, Side: 2},
	}}
	v := &review{match: match{ID: x.ID, Source: "sage", FirstMS: 10, LastMS: 9010}}
	v.trends = trendReader(x)
	a := &app{review: v}
	get := func(path string, want int) []byte {
		t.Helper()
		w := httptest.NewRecorder()
		a.ServeHTTP(w, httptest.NewRequest(http.MethodGet, local+path, nil))
		if w.Code != want {
			t.Fatalf("%s: got %d, wanted %d", path, w.Code, want)
		}
		return w.Body.Bytes()
	}
	var p trendPage
	if err := json.Unmarshal(get("/api/trends?view=spectator", 200), &p); err != nil {
		t.Fatal(err)
	}
	if len(p.Rows) != 4 || p.Match != x.ID || p.Source != "sage" || p.Rows[1].AtMS != 1010 || p.Rows[1].Players == nil || len(p.Rows[1].Players) != 0 || !p.Rows[3].Gap || p.Rows[2].Gap {
		t.Fatalf("bad clock: %+v", p)
	}
	if len(p.Rows[0].Players) != 2 || !reflect.DeepEqual(p.Rows[0].Players[0].Wood, &zero) || p.Rows[0].Players[1].Wood != nil || !reflect.DeepEqual(p.Rows[0].Players[0].MaxPopRaw, &capRaw) {
		t.Fatal("lost absent/zero distinction")
	}
	get("/api/trends?view=player", 403)
	get("/api/trends?ms=10", 400)
	v.match.ID = "different"
	get("/api/trends", 404)
	v.match.ID = x.ID
	v.match.Source = "commands"
	get("/api/trends", 404)
	v.match.Source = "archive"
	get("/api/trends", 404)
}

func TestDemoTrendMatchesScript(t *testing.T) {
	v := demo()
	b, err := v.trends.encode()
	if err != nil {
		t.Fatal(err)
	}
	var p trendPage
	if err = json.Unmarshal(b, &p); err != nil {
		t.Fatal(err)
	}
	if p.Source != "demo" || len(p.Rows) != int(v.match.LastMS/1000+1) {
		t.Fatal("missing synthetic label or samples")
	}
	for _, i := range []int{0, 500, len(p.Rows) - 1} {
		f, _ := v.at(p.Rows[i].AtMS)
		if !reflect.DeepEqual(f.Players, p.Rows[i].Players) {
			t.Fatal("frame and chart diverged")
		}
	}
}
