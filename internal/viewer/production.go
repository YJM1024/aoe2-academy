package viewer

import (
	"encoding/json"
	"net/http"
	"net/url"
	"sort"
	"strconv"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

const productionPageSize = 20

type productionFilter struct{ side, kind string }

type productionIndex struct {
	match, source string
	first, last   int64
	missing       []string
	rows          []engine.ProductionRecord
	positions     map[productionFilter][]int
}

type productionPage struct {
	Match   string                    `json:"match"`
	Source  string                    `json:"source"`
	View    string                    `json:"view"`
	MS      int64                     `json:"ms"`
	Side    string                    `json:"side"`
	Kind    string                    `json:"kind"`
	Offset  int                       `json:"offset"`
	Limit   int                       `json:"limit"`
	Total   int                       `json:"total"`
	Queue   string                    `json:"queue"`
	Missing []string                  `json:"missing"`
	Items   []engine.ProductionRecord `json:"items"`
}

func indexProduction(x *engine.Facts, b engine.BehaviorSet) *productionIndex {
	if x == nil || x.ID == "" {
		return nil
	}
	idx := &productionIndex{match: x.ID, positions: map[productionFilter][]int{}, missing: []string{}}
	switch x.Source {
	case "sage":
		if len(x.Clock) == 0 {
			return nil
		}
		idx.source = "sage"
		idx.first, idx.last = x.Clock[0], x.Clock[len(x.Clock)-1]
		for _, track := range []string{"commands", "events", "entities"} {
			if x.Tracks[track] <= 0 {
				idx.missing = append(idx.missing, track)
			}
		}
	case "recording":
		idx.source = "commands"
		idx.last = x.CommandEnd
		for _, e := range x.Events {
			if e.Source == "commands" {
				idx.last = max(idx.last, e.At)
			}
		}
	default:
		return nil
	}
	idx.rows = engine.ProductionRecords(x, b)
	for i, r := range idx.rows {
		side := strconv.Itoa(r.Side)
		if r.Side == -1 {
			side = "unknown"
		}
		include := func(kind string) {
			for _, s := range []string{"all", side} {
				key := productionFilter{s, kind}
				idx.positions[key] = append(idx.positions[key], i)
			}
		}
		include("all")
		switch r.Kind {
		case "queue_order", "multiqueue_order":
			include("queue")
		case "progress":
			include("progress")
		case "research_order", "research_started", "research_completed", "research_canceled":
			include("research")
		default:
			include("building")
		}
		if r.Kind == "cancelbuild_order" || r.Kind == "cancel_build" || r.Kind == "research_canceled" {
			include("cancel")
		}
	}
	return idx
}

// Search each filtered series at the requested instant before counting or
// paginating. Even a page with no items must not disclose later observations.
func (idx *productionIndex) page(q url.Values) (productionPage, bool) {
	ms, err := strconv.ParseUint(q.Get("ms"), 10, 63)
	if err != nil || int64(ms) < idx.first || int64(ms) > idx.last {
		return productionPage{}, false
	}
	p := productionPage{Match: idx.match, Source: idx.source, View: "spectator", MS: int64(ms),
		Side: "all", Kind: "all", Queue: "unknown", Missing: idx.missing, Limit: productionPageSize}
	for key, values := range q {
		if len(values) != 1 {
			return productionPage{}, false
		}
		v := values[0]
		switch key {
		case "ms":
		case "side":
			if v != "all" && v != "unknown" && !(len(v) == 1 && v >= "1" && v <= "8") {
				return productionPage{}, false
			}
			p.Side = v
		case "kind":
			switch v {
			case "all", "building", "queue", "progress", "research", "cancel":
				p.Kind = v
			default:
				return productionPage{}, false
			}
		case "offset":
			n, err := strconv.ParseUint(v, 10, 31)
			if err != nil {
				return productionPage{}, false
			}
			p.Offset = int(n)
		default:
			return productionPage{}, false
		}
	}
	positions := idx.positions[productionFilter{p.Side, p.Kind}]
	start := sort.Search(len(positions), func(i int) bool { return idx.rows[positions[i]].At <= p.MS })
	p.Total = len(positions) - start
	if p.Offset > p.Total {
		return productionPage{}, false
	}
	p.Items = make([]engine.ProductionRecord, min(p.Limit, p.Total-p.Offset))
	for i := range p.Items {
		p.Items[i] = idx.rows[positions[start+p.Offset+i]]
	}
	return p, true
}

func serveProduction(w http.ResponseWriter, q url.Values, idx *productionIndex) {
	if idx == nil {
		http.Error(w, "production data unavailable", http.StatusNotFound)
		return
	}
	p, ok := idx.page(q)
	if !ok {
		http.Error(w, "expected match milliseconds and valid production filters", http.StatusBadRequest)
		return
	}
	body, err := json.Marshal(p)
	if err != nil {
		http.Error(w, "invalid production data", http.StatusInternalServerError)
		return
	}
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.Write(body)
}
