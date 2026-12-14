package viewer

import (
	"encoding/json"
	"errors"
	"net/http"
	"net/url"

	"github.com/YJM1024/aoe2-academy/internal/lessons"
)

// Stateless study endpoints. No match snapshot, private names or answers
// become part of the public exercise library.
func learning(w http.ResponseWriter, path string, q url.Values) {
	var result any
	var err error
	bad := func() { http.Error(w, "invalid exercise request", 400) }
	switch path {
	case "/api/library":
		if len(q) != 0 {
			bad()
			return
		}
		result = lessons.Library()
	case "/api/practice":
		exclude := q["exclude"]
		if len(q["node"]) != 1 || len(q) > 1 && len(exclude) == 0 || len(q) > 2 || len(exclude) > 128 || q.Get("node") == "" {
			bad()
			return
		}
		for _, v := range exclude {
			if v == "" || len(v) > 128 {
				bad()
				return
			}
		}
		result, err = lessons.Ask(q.Get("node"), exclude)
	case "/api/grade":
		if len(q) != 2 || len(q["question"]) != 1 || len(q["choice"]) != 1 {
			bad()
			return
		}
		result, err = lessons.Grade(q.Get("question"), q.Get("choice"))
	default:
		http.Error(w, "unknown route", 404)
		return
	}
	if errors.Is(err, lessons.ErrExhausted) {
		w.WriteHeader(204)
		return
	}
	if errors.Is(err, lessons.ErrNode) || errors.Is(err, lessons.ErrQuestion) {
		http.Error(w, "not found", 404)
		return
	}
	if err != nil {
		bad()
		return
	}
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	_ = json.NewEncoder(w).Encode(result)
}
