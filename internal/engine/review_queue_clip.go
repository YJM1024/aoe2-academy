package engine

import (
	"cmp"
	"crypto/sha256"
	"encoding/json"
	"errors"
	"fmt"
	"math"
	"slices"
)

// Evidence is exactly what the item cites. Nearby records from either side
// are context only. Transients are located at deletion as in BuildBlocks.
type ReviewClip struct {
	Match, Version, View, Provider string
	Mock                           bool
	Item                           ReviewItem
	From, To                       int64
	Evidence                       []Evidence
	Events                         []Event
	Frames                         []Frame
	Transients                     []Life
	Limits                         []string
}

// Clip takes an item from a verified queue. Resolve each observation at its
// own timestamp, including progress rows after the first production frame.
func (q ReviewQueue) Clip(x *Facts, id string, pad int64) (ReviewClip, error) {
	if x == nil || x.ID == "" || q.Match != x.ID || q.Version != ReviewQueueVersion || q.View != "spectator" || !q.Mock || q.Provider != "offline-study-v1" {
		return ReviewClip{}, errors.New("untrusted review queue")
	}
	if pad < 0 || pad > 120000 {
		return ReviewClip{}, errors.New("pad must be between 0 and 120000 ms")
	}
	p, err := q.Find(id)
	if err != nil {
		return ReviewClip{}, err
	}
	if p.Start < 0 || p.End < p.Start || p.End > math.MaxInt64-pad || len(p.Evidence) == 0 ||
		p.Evidence[0].At != p.Start || p.Evidence[len(p.Evidence)-1].At != p.End {
		return ReviewClip{}, errors.New("invalid review interval")
	}
	x, err = x.Ordered()
	if err != nil {
		return ReviewClip{}, err
	}
	out := ReviewClip{Match: q.Match, Version: q.Version, View: q.View, Provider: q.Provider, Mock: q.Mock,
		Item: p, From: max(0, p.Start-pad), To: p.End + pad, Limits: slices.Clone(q.Limits)}
	index := make(map[Ref]int, len(p.Evidence))
	out.Evidence = make([]Evidence, len(p.Evidence))
	last := p.Start
	for i, r := range p.Evidence {
		if _, dup := index[r]; dup || r.At < last || r.At > p.End || r.Row <= 0 {
			return ReviewClip{}, fmt.Errorf("invalid review reference %v", r)
		}
		last = r.At
		index[r] = i
	}
	resolve := func(e Evidence, side int) error {
		i, ok := index[e.Ref]
		if !ok {
			return nil
		}
		// Construction can end at a change of owner. The terminal event
		// retains its own subject rather than inheriting the initial side.
		boundary := e.Event != nil && e.Ref.Source == "events" && p.Kind == "construction" && i > 0
		if out.Evidence[i].Ref.Source != "" || side != p.Side && !boundary {
			return fmt.Errorf("ambiguous or mismatched review source %v", e.Ref)
		}
		if e.Ref.Source == "commands" && p.PatternID == "" && e.Event.Kind != p.CommandKind {
			return fmt.Errorf("command changed at row %d", e.Ref.Row)
		}
		out.Evidence[i] = e
		return nil
	}
	for i, e := range x.Events {
		if e.At < out.From || e.At > out.To {
			continue
		}
		out.Events = append(out.Events, e)
		if err := resolve(Evidence{Ref: row(e), Event: &x.Events[i]}, e.Side); err != nil {
			return ReviewClip{}, err
		}
	}
	for _, f := range x.Frames {
		if f.At < out.From || f.At > out.To {
			continue
		}
		out.Frames = append(out.Frames, f)
		for j, s := range f.Sites {
			if err := resolve(Evidence{Ref: Ref{"entities", s.Row, f.At}, Site: &f.Sites[j]}, f.Side); err != nil {
				return ReviewClip{}, err
			}
		}
	}
	for i, l := range x.Transients {
		if l.Deleted < out.From || l.Deleted > out.To {
			continue
		}
		out.Transients = append(out.Transients, l)
		if err := resolve(Evidence{Ref: Ref{"entities", l.Row, l.Deleted}, Life: &x.Transients[i]}, l.Side); err != nil {
			return ReviewClip{}, err
		}
	}
	for i, e := range out.Evidence {
		if e.Ref.Source == "" {
			return ReviewClip{}, fmt.Errorf("missing review source %v", p.Evidence[i])
		}
	}
	binding, err := p.digest(q.Match, out.Evidence)
	if err != nil || binding != p.binding {
		return ReviewClip{}, errors.New("review item or cited rows changed")
	}
	slices.SortStableFunc(out.Frames, func(a, b Frame) int { return cmp.Compare(a.At, b.At) })
	slices.SortFunc(out.Transients, func(a, b Life) int {
		return cmp.Or(cmp.Compare(a.Deleted, b.Deleted), cmp.Compare(a.Row, b.Row))
	})
	return out, nil
}

// Commit to this item's full evidence, not the whole match. A changed source
// row must invalidate every dependent item, even if its locator is unchanged.
// Nearby context is intentionally outside this binding.
func (p ReviewItem) digest(match string, rows []Evidence) ([sha256.Size]byte, error) {
	data, err := json.Marshal(struct {
		Match string
		Item  ReviewItem
		Rows  []Evidence
	}{match, p, rows})
	if err != nil {
		return [sha256.Size]byte{}, err
	}
	return sha256.Sum256(data), nil
}

// Bind in one pass rather than scanning all facts for each candidate. Track
// identities and uniqueness were already validated by reviewSources.
func (q *ReviewQueue) bindRows(x *Facts) error {
	needed := make(map[Ref]Evidence)
	for _, item := range q.Items {
		for _, ref := range item.Evidence {
			needed[ref] = Evidence{}
		}
	}
	record := func(e Evidence) {
		if _, ok := needed[e.Ref]; ok {
			needed[e.Ref] = e
		}
	}
	for i, e := range x.Events {
		record(Evidence{Ref: row(e), Event: &x.Events[i]})
	}
	for _, f := range x.Frames {
		for i, s := range f.Sites {
			record(Evidence{Ref: Ref{"entities", s.Row, f.At}, Site: &f.Sites[i]})
		}
	}
	for i, l := range x.Transients {
		record(Evidence{Ref: Ref{"entities", l.Row, l.Deleted}, Life: &x.Transients[i]})
	}
	for i, p := range q.Items {
		rows := make([]Evidence, len(p.Evidence))
		for j, ref := range p.Evidence {
			e := needed[ref]
			if e.Ref.Source == "" {
				return fmt.Errorf("cannot bind missing evidence %v", ref)
			}
			rows[j] = e
		}
		digest, err := p.digest(q.Match, rows)
		if err != nil {
			return err
		}
		q.Items[i].binding = digest
	}
	return nil
}
