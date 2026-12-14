package viewer

import (
	"encoding/json"
	"net/http/httptest"
	"net/url"
	"strings"
	"testing"
)

func TestBlindStudy(t *testing.T) {
	h := testApp(t)
	get := func(path string, status int) string {
		t.Helper()
		r := httptest.NewRequest("GET", local+path, nil)
		w := httptest.NewRecorder()
		h.ServeHTTP(w, r)
		if w.Code != status {
			t.Fatalf("%s: expected %d got %d %s", path, status, w.Code, w.Body.String())
		}
		return w.Body.String()
	}
	get("/api/library", 200)
	get("/api/library?extra=1", 400)
	get("/api/practice?node=missing", 404)
	get("/api/practice?node=order-state&view=player", 403)
	get("/api/practice?node=order-state&node=more", 400)
	get("/api/grade?question=unknown", 400)
	path := "/api/practice?node=order-state"
	for i := 0; i < 2; i++ {
		body := get(path, 200)
		if strings.Contains(body, "explanation") || strings.Contains(body, "afterward") || strings.Contains(body, "answer_id") {
			t.Fatal("answer leaked")
		}
		var q struct {
			ID      string
			Match   string `json:"match_id"`
			Choices []struct{ ID string }
		}
		if json.Unmarshal([]byte(body), &q) != nil || len(q.Choices) < 2 || q.Match == "" || q.ID == "" {
			t.Fatal(body)
		}
		path += "&exclude=" + url.QueryEscape(q.Match)
		grade := "/api/grade?question=" + url.QueryEscape(q.ID) + "&choice="
		get(grade+"invalid", 400)
		if !strings.Contains(get(grade+url.QueryEscape(q.Choices[0].ID), 200), "afterward") {
			t.Fatal("feedback omitted")
		}
	}
	get(path, 204)
}
