package viewer

import (
	"encoding/json"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestSeriesSession(t *testing.T) {
	h := testApp(t)
	send := func(body, origin string, want int) scenario {
		t.Helper()
		r := httptest.NewRequest("POST", local+"/api/plan", strings.NewReader(body))
		r.Header.Set("Origin", origin)
		r.Header.Set("Content-Type", "application/json")
		w := httptest.NewRecorder()
		h.ServeHTTP(w, r)
		if w.Code != want {
			t.Fatalf("want %d got %d %s", want, w.Code, w.Body.String())
		}
		var s scenario
		if want == 200 && json.Unmarshal(w.Body.Bytes(), &s) != nil {
			t.Fatal("response")
		}
		return s
	}
	start := `{"op":"new","size":4}`
	send(start, "", 403)
	send(start, "https://example.org", 403)
	send(start+start, local, 400)
	send(`{"op":"new","size":2,"source":"x"}`, local, 400)
	send(`{"op":"new","size":5}`, local, 422)
	a := send(start, local, 200)
	if len(a.Branches) != 4 || len(a.Result.Cards) != 4 {
		t.Fatal("missing routes")
	}
	action := func(s scenario, op string, status int) scenario {
		b, err := json.Marshal(map[string]any{"op": op, "plan": s.Plan})
		if err != nil {
			t.Fatal(err)
		}
		return send(string(b), local, status)
	}
	b := action(a, "us", 200)
	if len(b.Plan.Games) != 2 || b.Result.UsWins != 1 || b.Plan.Games[1].Map == a.Plan.Games[0].Map {
		t.Fatal("new draft")
	}
	c := action(b, "us", 200)
	if !c.Result.Finished || len(c.Branches) != 0 {
		t.Fatal("end")
	}
	action(c, "them", 422)
	d := action(c, "undo", 200)
	if d.Result.Finished || d.Result.UsWins != 1 || d.Plan.Games[1].Winner != "" {
		t.Fatal("undo")
	}
	b.Plan.Games[1].Us[0].Spend = 999
	action(b, "evaluate", 422)
	if send(start, local, 200).Result.UsWins != 0 {
		t.Fatal("cross-scenario leak")
	}
}
