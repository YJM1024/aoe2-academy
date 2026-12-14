package engine

import (
	"errors"
	"fmt"
	"slices"
)

// Evidence is addressed by source track and row, not the current display sample.
type Evidence struct {
	Ref   Ref
	Event *Event `json:",omitempty"`
	Site  *Site  `json:",omitempty"`
	Frame *Frame `json:",omitempty"`
	Life  *Life  `json:",omitempty"`
}
type Clip struct {
	Match    string
	Point    Candidate
	Evidence []Evidence
	From, To int64
	Frames   []Frame
	Events   []Event
}

func (r *Report) Find(id string) (Candidate, error) {
	for _, c := range r.Candidates {
		if c.ID == id {
			return c, nil
		}
	}
	return Candidate{}, fmt.Errorf("unknown point: %s", id)
}
func (x *Facts) Clip(c Candidate, pad int64) (Clip, error) {
	if pad < 0 || pad > 120000 {
		return Clip{}, errors.New("pad must be between 0 and 120000 ms")
	}
	out := Clip{Match: x.ID, Point: c, From: max(0, c.Start-pad), To: c.End + pad}
	refs := map[Ref]Evidence{}
	for _, ref := range c.Evidence {
		refs[ref] = Evidence{}
	}
	for i, e := range x.Events {
		key := row(e)
		if _, yes := refs[key]; yes {
			refs[key] = Evidence{Ref: key, Event: &x.Events[i]}
		}
		if e.At >= out.From && e.At <= out.To {
			out.Events = append(out.Events, e)
		}
	}
	for i, v := range x.Transients {
		key := Ref{"entities", v.Row, v.Deleted}
		if _, yes := refs[key]; yes {
			refs[key] = Evidence{Ref: key, Life: &x.Transients[i]}
		}
	}
	for i, f := range x.Frames {
		if f.At >= out.From && f.At <= out.To {
			out.Frames = append(out.Frames, f)
		}
		if f.Side != c.Side {
			continue
		}
		key := frame(f)
		if _, yes := refs[key]; yes {
			refs[key] = Evidence{Ref: key, Frame: &x.Frames[i]}
		}
		if f.At != c.Start {
			continue
		}
		for j, b := range f.Sites {
			key := Ref{"entities", b.Row, f.At}
			if _, yes := refs[key]; yes {
				refs[key] = Evidence{Ref: key, Site: &f.Sites[j]}
			}
		}
	}
	for _, key := range c.Evidence {
		v, ok := refs[key]
		if !ok || v.Ref.Source == "" {
			return Clip{}, fmt.Errorf("unresolvable evidence %v", key)
		}
		out.Evidence = append(out.Evidence, v)
	}
	return out, nil
}

// Card is deliberately smaller than a clip: claims and citations only.
// The mock has no network client and cannot invent a new fact or perspective.
type Card struct {
	Match, Rules, View, Mode, Question, Prompt string
	Cutoff                                     int64
	Claims                                     []Claim
}
type Claim struct {
	ID, Text string
	Refs     []Ref
}
type Explanation struct {
	Provider, Mode, View string
	Mock                 bool
	Claims               []Claim
}

func (r *Report) Card(mode, id, question string) (Card, error) {
	c := Card{Match: r.Summary.Match, Rules: r.Summary.Rules, View: r.Summary.View, Mode: mode, Prompt: "local-v2", Question: question, Cutoff: r.Summary.End}
	if c.View != "spectator" {
		return c, errors.New("no reliable player visibility")
	}
	if len(question) > 1000 {
		return c, errors.New("question too long")
	}
	point := func(p Candidate) {
		side := fmt.Sprintf("P%d", p.Side)
		if p.Side <= 0 {
			side = "归属未知"
		}
		note, refs := p.Note, p.Evidence
		if mode == "preview" {
			note = fmt.Sprintf("%s · 优先级 %d", p.Kind, p.Priority)
			// The complete evidence remains addressable through the point ID.
			refs = refs[:1]
		}
		c.Claims = append(c.Claims, Claim{ID: p.ID, Text: fmt.Sprintf("%s [%d,%d] ms · %s", side, p.Start, p.End, note), Refs: slices.Clone(refs)})
	}
	switch mode {
	case "point":
		p, err := r.Find(id)
		if err != nil {
			return c, err
		}
		c.Cutoff = p.End
		point(p)
	case "preview", "overview":
		if id != "" {
			return c, errors.New("use point mode to specify an ID")
		}
		if mode == "preview" {
			for _, p := range r.Candidates {
				point(p)
			}
			break
		}
		// One representative per observed phase and player. For a command-only
		// input, one per slot, without implying knowledge of age progression.
		type key struct{ side, phase int }
		phases := map[int][]Phase{}
		for _, player := range r.Summary.Players {
			phases[player.Side] = player.Phases
		}
		best := map[key]int{}
		for i, p := range r.Candidates {
			if p.Side <= 0 {
				continue
			}
			k := key{p.Side, -1}
			for j, phase := range phases[p.Side] {
				if p.Start >= phase.Start && p.Start <= phase.End {
					k.phase = j
					break
				}
			}
			if prior, ok := best[k]; !ok || p.Priority > r.Candidates[prior].Priority {
				best[k] = i
			}
		}
		var indices []int
		for _, i := range best {
			indices = append(indices, i)
		}
		slices.Sort(indices)
		for _, i := range indices {
			point(r.Candidates[i])
		}
	default:
		return c, errors.New("mode must be point, preview or overview")
	}
	if len(c.Claims) == 0 {
		return c, errors.New("no eligible evidence")
	}
	return c, nil
}
func Mock(c Card) Explanation {
	claims := slices.Clone(c.Claims)
	for i := range claims {
		claims[i].Refs = slices.Clone(claims[i].Refs)
	}
	return Explanation{"local-mock-v1", c.Mode, c.View, true, claims}
}
func Check(c Card, a Explanation) error {
	if !a.Mock || a.Provider != "local-mock-v1" || a.Mode != c.Mode || a.View != "spectator" || a.View != c.View || len(a.Claims) != len(c.Claims) || len(c.Claims) == 0 {
		return errors.New("provider, perspective or coverage mismatch")
	}
	for i, claim := range a.Claims {
		expected := c.Claims[i]
		if claim.ID != expected.ID || claim.Text != expected.Text || len(claim.Refs) == 0 || !slices.Equal(claim.Refs, expected.Refs) {
			return errors.New("unsupported claim or citation")
		}
		for _, ref := range claim.Refs {
			if ref.At > c.Cutoff || ref.At < 0 {
				return errors.New("future evidence")
			}
		}
	}
	return nil
}
