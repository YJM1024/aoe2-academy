package viewer

import (
	"compress/gzip"
	"encoding/json"
	"errors"
	"fmt"
	"io/fs"
	"mime"
	"net"
	"net/http"
	"net/url"
	"os"
	"path"
	"strconv"
	"strings"
	"sync"
)

type app struct {
	files          map[string][]byte
	match, metrics []byte
	review         *review
}

// Handler snapshots the frontend build and data before accepting any requests.
// Request paths never become filesystem paths, source names or SQL queries.
func Handler(web, source, store string) (http.Handler, error) {
	files, err := bundle(web)
	if err != nil {
		return nil, fmt.Errorf("web bundle: %w", err)
	}
	v, err := load(source, store)
	if err != nil {
		return nil, err
	}
	m, err := json.Marshal(v.match)
	if err != nil {
		return nil, err
	}
	metrics, err := json.Marshal(v.metrics)
	if err != nil {
		return nil, err
	}
	return &app{files, m, metrics, v}, nil
}

func bundle(web string) (map[string][]byte, error) {
	root, err := os.OpenRoot(web)
	if err != nil {
		return nil, err
	}
	defer root.Close()
	files := make(map[string][]byte)
	err = fs.WalkDir(root.FS(), ".", func(name string, entry fs.DirEntry, err error) error {
		if err != nil {
			return err
		}
		if entry.IsDir() {
			if name == "." || name == "assets" {
				return nil
			}
			return fs.SkipDir
		}
		if !entry.Type().IsRegular() || strings.HasPrefix(path.Base(name), ".") {
			return nil
		}
		if name != "index.html" {
			if path.Dir(name) != "assets" {
				return nil
			}
			switch path.Ext(name) {
			case ".js", ".css", ".woff", ".woff2", ".svg", ".png", ".webp", ".jpg":
			default:
				return nil
			}
		}
		b, err := root.ReadFile(name)
		if err != nil {
			return err
		}
		files["/"+name] = b
		return nil
	})
	if err != nil {
		return nil, err
	}
	if len(files["/index.html"]) == 0 {
		return nil, errors.New("missing index.html")
	}
	files["/"] = files["/index.html"]
	return files, nil
}

func localRequest(r *http.Request) bool {
	host, _, err := net.SplitHostPort(r.Host)
	if err != nil || host != "127.0.0.1" {
		return false
	}
	if local, ok := r.Context().Value(http.LocalAddrContextKey).(net.Addr); ok && local.String() != r.Host {
		return false
	}
	origins := r.Header.Values("Origin")
	if len(origins) > 0 && (len(origins) != 1 || origins[0] != "http://"+r.Host) {
		return false
	}
	switch r.Header.Get("Sec-Fetch-Site") {
	case "", "same-origin", "none":
		return true
	}
	return false
}

func (a *app) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	h := w.Header()
	h.Set("Cache-Control", "no-store")
	h.Set("X-Content-Type-Options", "nosniff")
	h.Set("Cross-Origin-Resource-Policy", "same-origin")
	h.Set("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
	h.Set("Referrer-Policy", "no-referrer")
	if !localRequest(r) {
		http.Error(w, "local origin required", http.StatusForbidden)
		return
	}
	if r.URL.Path == "/api/plan" {
		planRequest(w, r)
		return
	}
	if r.Method != http.MethodGet {
		h.Set("Allow", "GET")
		http.Error(w, "GET only", http.StatusMethodNotAllowed)
		return
	}
	if r.ContentLength != 0 || len(r.TransferEncoding) > 0 {
		http.Error(w, "body not allowed", 400)
		return
	}
	q, err := url.ParseQuery(r.URL.RawQuery)
	if err != nil {
		http.Error(w, "invalid query", 400)
		return
	}
	if views, ok := q["view"]; ok {
		if len(views) != 1 || views[0] != "spectator" {
			http.Error(w, "spectator only", 403)
			return
		}
		q.Del("view")
	}
	p := r.URL.Path
	if p == "/api/library" || p == "/api/practice" || p == "/api/grade" {
		learning(w, p, q)
		return
	}
	if p == "/api/production" {
		idx := a.review.production
		if idx == nil || idx.match != a.review.match.ID || idx.source != a.review.match.Source {
			http.NotFound(w, r)
			return
		}
		serveProduction(w, q, idx)
		return
	}
	if p == "/api/proof" {
		idx := a.review.proof
		if idx == nil || idx.facts == nil || idx.facts.ID != a.review.match.ID {
			http.NotFound(w, r)
			return
		}
		serveProof(w, q, idx)
		return
	}
	validFrame := p == "/api/frame" && len(q["ms"]) == 1
	validFeatures := p == "/api/features" && len(q["id"]) == 1
	if p != "/api/review-queue" && (len(q) > 1 || len(q) == 1 && !validFrame && !validFeatures) {
		http.Error(w, "unsupported query", 400)
		return
	}
	contentType := "application/json; charset=utf-8"
	var b []byte
	switch p {
	case "/api/match":
		b = a.match
	case "/api/trends":
		idx := a.review.trends
		if idx == nil || idx.match != a.review.match.ID || idx.source != a.review.match.Source {
			http.NotFound(w, r)
			return
		}
		b, err = idx.encode()
		if err != nil {
			http.Error(w, "invalid observation series", http.StatusInternalServerError)
			return
		}
	case "/api/metrics":
		b = a.metrics
	case "/api/review-queue":
		idx := a.review.queue
		if idx == nil || idx.q.Match != a.review.match.ID || idx.q.View != "spectator" {
			http.NotFound(w, r)
			return
		}
		page, e := idx.page(q)
		if e != nil {
			http.Error(w, e.Error(), http.StatusBadRequest)
			return
		}
		b, err = json.Marshal(page)
		if err != nil {
			http.Error(w, "invalid review data", http.StatusInternalServerError)
			return
		}
	case "/api/features":
		id := q.Get("id")
		if id == "" {
			http.Error(w, "expected event id", 400)
			return
		}
		features, ok := a.review.features[id]
		if !ok {
			http.NotFound(w, r)
			return
		}
		b, err = json.Marshal(features)
		if err != nil {
			http.Error(w, "invalid event features", 500)
			return
		}
	case "/api/frame":
		ms, err := strconv.ParseInt(q.Get("ms"), 10, 64)
		if err != nil || ms < a.review.match.FirstMS || ms > a.review.match.LastMS {
			http.Error(w, "expected game milliseconds within the match", 400)
			return
		}
		snapshot, err := a.review.at(ms)
		if err != nil {
			http.Error(w, "observation block unavailable", http.StatusInternalServerError)
			return
		}
		b, err = json.Marshal(snapshot)
		if err != nil {
			http.Error(w, "invalid frame", 500)
			return
		}
	default:
		var ok bool
		b, ok = a.files[p]
		if !ok {
			http.NotFound(w, r)
			return
		}
		if p == "/" {
			p = "/index.html"
		}
		contentType = mime.TypeByExtension(path.Ext(p))
	}
	h.Set("Content-Type", contentType)
	h.Set("Vary", "Accept-Encoding")
	if acceptsGzip(r.Header.Get("Accept-Encoding")) {
		h.Set("Content-Encoding", "gzip")
		z := writers.Get().(*gzip.Writer)
		z.Reset(w)
		z.Write(b)
		z.Close()
		z.Reset(nil)
		writers.Put(z)
		return
	}
	w.Write(b)
}

var writers = sync.Pool{New: func() any {
	z, _ := gzip.NewWriterLevel(nil, gzip.BestSpeed)
	return z
}}

func acceptsGzip(v string) bool {
	for token := range strings.SplitSeq(v, ",") {
		name, param, hasParam := strings.Cut(token, ";")
		if !strings.EqualFold(strings.TrimSpace(name), "gzip") {
			continue
		}
		if !hasParam {
			return true
		}
		q, err := strconv.ParseFloat(strings.TrimPrefix(strings.TrimSpace(param), "q="), 64)
		return err == nil && q > 0 && q <= 1
	}
	return false
}
