package viewer

import (
	"cmp"
	"encoding/json"
	"net/http"
	"net/url"
	"slices"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

// Only report candidates have a point ID. A study pattern with the same
// kind, owner and clock must never inherit those citations.
type proofIndex struct {
	facts  *engine.Facts
	points map[string]engine.Candidate
}

type proofPage struct {
	Match    string            `json:"match"`
	Source   string            `json:"source"`
	View     string            `json:"view"`
	Rules    string            `json:"rules"`
	Point    engine.Candidate  `json:"point"`
	Evidence []engine.Evidence `json:"evidence"`
	Context  []engine.Evidence `json:"context"`
}

func indexProof(x *engine.Facts, r *engine.Report) *proofIndex {
	if x == nil || x.ID == "" || (x.Source != "sage" && x.Source != "recording") {
		return nil
	}
	x, err := x.Ordered()
	if err != nil {
		return nil
	}
	if _, err := engine.Verify(x, r); err != nil {
		return nil
	}
	idx := &proofIndex{x, make(map[string]engine.Candidate, len(r.Candidates))}
	for _, p := range r.Candidates {
		for _, ref := range p.Evidence {
			if ref.Source == "frame" {
				continue // Window zero is valid. Verify binds it to the side.
			}
			n, known := x.Tracks[ref.Source]
			if ref.Row <= 0 || known && int64(ref.Row) > n {
				return nil
			}
		}
		idx.points[p.ID] = p
	}
	return idx
}

func serveProof(w http.ResponseWriter, q url.Values, idx *proofIndex) {
	if len(q) != 1 || len(q["id"]) != 1 || q.Get("id") == "" {
		http.Error(w, "expected one candidate id", http.StatusBadRequest)
		return
	}
	var p engine.Candidate
	if idx != nil {
		p = idx.points[q.Get("id")]
	}
	if p.ID == "" {
		http.Error(w, "unknown report candidate", http.StatusNotFound)
		return
	}
	// Clip resolves all citations, even construction rows far before Start.
	// Padding affects the context only.
	clip, err := idx.facts.Clip(p, 5000)
	if err != nil {
		http.Error(w, "unavailable evidence", http.StatusInternalServerError)
		return
	}
	page := proofPage{
		Match: clip.Match, Source: "sage", View: "spectator", Rules: engine.Rules,
		Point: p, Evidence: clip.Evidence, Context: proofContext(clip),
	}
	if idx.facts.Source == "recording" {
		page.Source = "commands"
	}
	for i := range page.Evidence {
		if f := page.Evidence[i].Frame; f != nil {
			page.Evidence[i].Frame = proofFrame(*f, p.Kind)
		}
	}
	body, err := json.Marshal(page)
	if err != nil {
		http.Error(w, "invalid evidence", http.StatusInternalServerError)
		return
	}
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.Write(body)
}

// Keep the original readings, and only the site rows used to inspect a
// production window. Do not send a full unrelated entity census per row.
func proofFrame(f engine.Frame, kind string) *engine.Frame {
	f.CombatEntities = nil
	if kind == "dual_range" {
		f.Sites = f.Ranges()
	} else {
		f.Sites = nil
	}
	return &f
}

// At most one earlier and one later uncited row per track. An unknown
// issuer is not a player, so don't group unrelated orders under that slot.
func proofContext(clip engine.Clip) []engine.Evidence {
	p := clip.Point
	rows := []engine.Evidence{}
	if p.Side < 1 || p.Side > 8 {
		return rows
	}
	type key struct {
		source string
		before bool
	}
	nearest := map[key]engine.Evidence{}
	add := func(e engine.Evidence) {
		r := e.Ref
		if r.At >= p.Start && r.At <= p.End || slices.Contains(p.Evidence, r) {
			return
		}
		k := key{r.Source, r.At < p.Start}
		if _, found := nearest[k]; !found || k.before {
			nearest[k] = e
		}
	}
	for i, e := range clip.Events {
		if e.Side == p.Side && (e.Source == "events" || e.Source == "commands") {
			ref := engine.Ref{Source: e.Source, Row: e.Row, At: e.At}
			add(engine.Evidence{Ref: ref, Event: &clip.Events[i]})
		}
	}
	for i, f := range clip.Frames {
		if f.Side == p.Side {
			ref := engine.Ref{Source: "frame", Row: f.Window, At: f.At}
			add(engine.Evidence{Ref: ref, Frame: &clip.Frames[i]})
		}
	}
	for _, row := range nearest {
		if row.Frame != nil {
			row.Frame = proofFrame(*row.Frame, p.Kind)
		}
		rows = append(rows, row)
	}
	slices.SortFunc(rows, func(a, b engine.Evidence) int {
		return cmp.Or(cmp.Compare(a.Ref.At, b.Ref.At), cmp.Compare(a.Ref.Source, b.Ref.Source))
	})
	return rows
}
