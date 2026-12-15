package viewer

import (
	"encoding/json"
	"fmt"
	"net/http/httptest"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

func TestQueuePaging(t *testing.T) {
	q := engine.ReviewQueue{Match: "test", View: "spectator", Mock: true}
	for i := range 53 {
		item := engine.ReviewItem{ID: fmt.Sprint(i), Reason: "unlinked_action", Evidence: []engine.Ref{{Source: "commands", Row: i + 1}}}
		if i%2 == 0 {
			item.Reason = "unknown_command"
		}
		q.Items = append(q.Items, item)
	}
	q.Counts.Items = len(q.Items)
	v := &review{match: match{ID: "test"}, queue: indexQueue(q)}
	app := &app{review: v}
	get := func(query string, code int) queuePage {
		t.Helper()
		w := httptest.NewRecorder()
		app.ServeHTTP(w, httptest.NewRequest("GET", local+"/api/review-queue"+query, nil))
		if w.Code != code {
			t.Fatalf("status %s got %d, want %d", query, w.Code, code)
		}
		var page queuePage
		if code == 200 && (json.Unmarshal(w.Body.Bytes(), &page) != nil || page.Match != q.Match || page.Items == nil || page.Counts.Items != 53 || page.Limit != 20) {
			t.Fatal("wrong response")
		}
		return page
	}
	if len(get("", 200).Items) != 20 {
		t.Fatal("wrong first page")
	}
	for _, tc := range []struct {
		reason      string
		total, step int
	}{{"all", 53, 1}, {"unknown_command", 27, 2}, {"unresolved_pattern", 0, 1}} {
		i := 0
		for {
			p := get(fmt.Sprintf("?view=spectator&reason=%s&offset=%d", tc.reason, i), 200)
			if p.Total != tc.total || p.Offset != i || len(p.Items) != min(tc.total-i, 20) {
				t.Fatal("page gap")
			}
			for _, item := range p.Items {
				if item.ID != fmt.Sprint(i*tc.step) || item.Evidence[0].Row != 1+i*tc.step {
					t.Fatal("shifted evidence")
				}
				i++
			}
			if i == tc.total {
				break
			}
		}
	}
	for _, query := range []string{"?offset=-1", "?offset=54", "?offset=0&offset=1", "?offset=99999999999999999999999", "?reason=all&reason=unknown_command", "?reason=missing", "?player=1", "?id=other"} {
		get(query, 400)
	}
	get("?view=player", 403)
	v.match.ID = "unrelated"
	get("", 404)
	v.queue = nil
	get("", 404)
}
