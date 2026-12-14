package viewer

import (
	"encoding/json"
	"io"
	"mime"
	"net/http"

	"github.com/YJM1024/aoe2-academy/internal/prep"
)

type scenario struct {
	Plan     prep.Plan              `json:"plan"`
	Result   prep.Result            `json:"result"`
	Branches map[string]prep.Result `json:"branches"`
}

// Each request is a standalone rehearsal. Its only inputs are user-supplied
// series rules, selections and signals, never the match or a previous request.
func planRequest(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		w.Header().Set("Allow", "POST")
		http.Error(w, "POST only", 405)
		return
	}
	ct, _, err := mime.ParseMediaType(r.Header.Get("Content-Type"))
	if ct != "application/json" || err != nil || r.URL.RawQuery != "" {
		http.Error(w, "expected JSON body", 400)
		return
	}
	if r.Header.Get("Origin") != "http://"+r.Host {
		http.Error(w, "same origin required", 403)
		return
	}
	var in struct {
		Op   string     `json:"op"`
		Size int        `json:"size"`
		Plan *prep.Plan `json:"plan"`
	}
	d := json.NewDecoder(http.MaxBytesReader(w, r.Body, 128<<10))
	d.DisallowUnknownFields()
	if d.Decode(&in) != nil || d.Decode(new(any)) != io.EOF {
		http.Error(w, "invalid rehearsal", 400)
		return
	}
	var p prep.Plan
	switch {
	case in.Op == "new" && in.Plan == nil:
		p = prep.Default(in.Size)
	case in.Plan != nil && in.Size == 0:
		p = *in.Plan
		switch in.Op {
		case "evaluate":
		case "undo":
			p, err = prep.Undo(p)
		case "us", "them":
			if len(p.Games) == 0 || p.Games[len(p.Games)-1].Winner != "" {
				http.Error(w, "没有待结算的对局", 422)
				return
			}
			g := p.Games[len(p.Games)-1]
			g.Winner = in.Op
			p, err = prep.Revise(p, g)
		default:
			http.Error(w, "invalid action", 400)
			return
		}
	default:
		http.Error(w, "invalid arguments", 400)
		return
	}
	if err != nil {
		http.Error(w, err.Error(), 422)
		return
	}
	result, err := prep.Evaluate(p)
	if err != nil {
		http.Error(w, err.Error(), 422)
		return
	}
	branches := map[string]prep.Result{}
	if result.Next != nil {
		if p.Games[len(p.Games)-1].Winner != "" {
			p.Games = append(p.Games, *result.Next)
		}
		for _, signal := range []string{"unknown", "pressure", "expansion", "closed"} {
			g := *result.Next
			g.Observation = signal
			alternate, err := prep.Revise(p, g)
			if err != nil {
				http.Error(w, "invalid branch", 500)
				return
			}
			b, err := prep.Evaluate(alternate)
			if err != nil {
				http.Error(w, "invalid alternate", 500)
				return
			}
			branches[signal] = b
		}
	}
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	_ = json.NewEncoder(w).Encode(scenario{p, result, branches})
}
