package viewer

import (
	"compress/gzip"
	"encoding/json"
	"io"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

const local = "http://127.0.0.1:8787"

func testApp(t *testing.T) http.Handler {
	t.Helper()
	web := t.TempDir()
	if err := os.Mkdir(filepath.Join(web, "assets"), 0700); err != nil {
		t.Fatal(err)
	}
	for file, body := range map[string]string{
		"index.html": "index", "assets/app.js": "script", "assets/app.css": "sheet",
		"assets/.hidden.js": "private", "assets/test.js.map": "private", "data.sqlite": "private", ".env": "private",
		"descriptor.json": "private", "assets/raw.parquet": "private", "other.js": "private",
	} {
		if err := os.WriteFile(filepath.Join(web, file), []byte(body), 0600); err != nil {
			t.Fatal(err)
		}
	}
	if err := os.Symlink(filepath.Join(web, "data.sqlite"), filepath.Join(web, "assets", "link.js")); err != nil {
		t.Fatal(err)
	}
	h, err := Handler(web, "", "")
	if err != nil {
		t.Fatal(err)
	}
	return h
}

func TestLocalReadOnly(t *testing.T) {
	h := testApp(t)
	for _, tc := range []struct {
		method, path, origin, site string
		want                       int
	}{
		{"GET", "/", "", "none", 200},
		{"GET", "/assets/app.js", local, "same-origin", 200},
		{"GET", "/assets/app.css", "", "", 200},
		{"GET", "/api/match?view=spectator", local, "same-origin", 200},
		{"GET", "/api/metrics", "", "", 200},
		{"GET", "/api/features?id=demo-09&view=spectator", "", "", 200},
		{"GET", "/api/features?id=unknown", "", "", 404},
		{"GET", "/api/features?id=demo-09&view=player", "", "", 403},
		{"GET", "/api/features?id=demo-09&id=demo-10", "", "", 400},
		{"GET", "/api/features?id=demo-09&ms=1", "", "", 400},
		{"GET", "/api/features", "", "", 400},
		{"GET", "/api/features?id=", "", "", 400},
		{"GET", "/api/frame?ms=0&view=spectator", "", "", 200},
		{"GET", "/api/frame?ms=1620000", "", "", 200},
		{"GET", "/api/match?view=player", "", "", 403},
		{"GET", "/api/frame?ms=1&view=blue", "", "", 403},
		{"GET", "/api/metrics?view=spectator&view=player", "", "", 403},
		{"GET", "/api/match?view=%XX", "", "", 400},
		{"GET", "/api/match?perspective=p1", "", "", 400},
		{"GET", "/api/frame?ms=1&ms=2", "", "", 400},
		{"GET", "/api/frame?ms=1620001", "", "", 400},
		{"GET", "/api/frame?ms=-1", "", "", 400},
		{"GET", "/api/frame?ms=2.5", "", "", 400},
		{"GET", "/api/frame", "", "", 400},
		{"GET", "/api/match", "", "cross-site", 403},
		{"GET", "/api/match", "http://127.0.0.1:9001", "same-site", 403},
		{"GET", "/api/match", "null", "", 403},
		{"POST", "/api/match", "", "", 405},
		{"PUT", "/assets/app.js", "", "", 405},
		{"OPTIONS", "/api/frame", "", "", 405},
	} {
		req := httptest.NewRequest(tc.method, local+tc.path, nil)
		if tc.origin != "" {
			req.Header.Set("Origin", tc.origin)
		}
		if tc.site != "" {
			req.Header.Set("Sec-Fetch-Site", tc.site)
		}
		rec := httptest.NewRecorder()
		h.ServeHTTP(rec, req)
		if rec.Code != tc.want || rec.Header().Get("Access-Control-Allow-Origin") != "" {
			t.Errorf("%+v got %d", tc, rec.Code)
		}
	}
	for _, p := range []string{"/assets/", "/assets/.hidden.js", "/assets/link.js", "/assets/test.js.map", "/data.sqlite", "/.env", "/descriptor.json", "/assets/raw.parquet", "/other.js", "/api/upload", "/assets/%2e%2e/data.sqlite"} {
		rec := httptest.NewRecorder()
		h.ServeHTTP(rec, httptest.NewRequest("GET", local+p, nil))
		if rec.Code != 404 || strings.Contains(rec.Body.String(), "private") {
			t.Error(p)
		}
	}
	for _, req := range []*http.Request{
		httptest.NewRequest("GET", "http://example.com/api/match", nil),
		httptest.NewRequest("GET", local+"/api/match", strings.NewReader("data")),
	} {
		rec := httptest.NewRecorder()
		h.ServeHTTP(rec, req)
		if rec.Code < 400 {
			t.Fatal("unsafe request accepted")
		}
	}
}

func TestGzip(t *testing.T) {
	h := testApp(t)
	for _, path := range []string{"/api/match", "/api/frame?ms=930000", "/api/metrics", "/api/features?id=demo-09", "/assets/app.js", "/"} {
		req := httptest.NewRequest("GET", local+path, nil)
		req.Header.Set("Accept-Encoding", "br, gzip;q=0.8")
		rec := httptest.NewRecorder()
		h.ServeHTTP(rec, req)
		if rec.Header().Get("Content-Encoding") != "gzip" {
			t.Fatal("missing gzip")
		}
		z, err := gzip.NewReader(rec.Body)
		if err != nil {
			t.Fatal(err)
		}
		b, err := io.ReadAll(z)
		z.Close()
		if err != nil {
			t.Fatal(err)
		}
		if strings.HasPrefix(path, "/api/") && !json.Valid(b) {
			t.Fatal("malformed JSON")
		}
		if path == "/api/metrics" && string(b) != "[]" {
			t.Fatal("demo statistics not isolated")
		}
		if path == "/api/features?id=demo-09" && string(b) != `{"Definitions":[],"Points":[]}` {
			t.Fatal("demo features not isolated")
		}
		req.Header.Set("Accept-Encoding", "gzip;q=0,br")
		raw := httptest.NewRecorder()
		h.ServeHTTP(raw, req)
		if raw.Header().Get("Content-Encoding") != "" || raw.Body.String() != string(b) {
			t.Error("gzip content mismatch", path)
		}
	}
}

func TestPointSelection(t *testing.T) {
	events := []event{{ID: "pattern"}, {ID: "first"}, {ID: "second"}}
	set := engine.FeatureSet{Definitions: []engine.FeatureDefinition{{Key: "time.cutoff"}},
		Points: []engine.PointFeatures{{PointID: "second", Cutoff: 1000}, {PointID: "first", Cutoff: 1000}, {PointID: "hidden"}}}
	h := &app{review: &review{features: indexFeatures(events, set)}}
	for _, id := range []string{"first", "pattern", "hidden"} {
		rec := httptest.NewRecorder()
		h.ServeHTTP(rec, httptest.NewRequest("GET", local+"/api/features?id="+id, nil))
		if id == "hidden" {
			if rec.Code != 404 {
				t.Fatal("unknown event exposed")
			}
			continue
		}
		var got eventFeatures
		if err := json.Unmarshal(rec.Body.Bytes(), &got); err != nil {
			t.Fatal(err)
		}
		if id == "pattern" {
			if len(got.Definitions) != 0 || len(got.Points) != 0 {
				t.Fatal("pattern received candidate features")
			}
		} else if len(got.Definitions) != 1 || len(got.Points) != 1 || got.Points[0].PointID != id {
			t.Fatal("features not isolated by point ID")
		}
	}
}

func TestMissingBundle(t *testing.T) {
	if _, err := Handler(t.TempDir(), "", ""); err == nil {
		t.Fatal("missing bundle accepted")
	}
}
