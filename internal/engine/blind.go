package engine

import (
	"cmp"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"math"
	"math/rand/v2"
	"slices"
	"sort"
	"strings"
)

const blindVersion = "blind-windows/1"

// The reviewer judges whether an observation of Kind starts in the core
// interval for Side. Seed is fixed before inspecting detector output.
type BlindSpec struct {
	Seed       string
	Count      int
	Width, Pad int64
	Kind       string
	Side       int
}
type BlindWindow struct {
	Start, End int64 // inclusive core, disjoint across windows
	From, To   int64 // inclusive context, possibly overlapping
	Clock      []int64
	Events     []Event
	Frames     []Frame
	Transients []Life
}
type BlindPacket struct {
	Packet, Version, Kind string
	Side                  int
	Population            int64
	Windows               []BlindWindow
}

// Draw uniform indices without replacement (Floyd's algorithm). The source
// ID, seed and clock determine the draw, never events or candidate counts.
func drawWindows(match, seed string, population, count int64) []int64 {
	key, _ := json.Marshal([3]string{blindVersion, match, seed})
	r := rand.New(rand.NewChaCha8(sha256.Sum256(key)))
	picked := make(map[int64]bool)
	indices := make([]int64, 0, count)
	for j := population - count; j < population; j++ {
		n := r.Int64N(j + 1)
		if picked[n] {
			n = j
		}
		picked[n] = true
		indices = append(indices, n)
	}
	slices.Sort(indices)
	return indices
}

func blindEnd(x *Facts, c BlindSpec) (int64, error) {
	if x.ID == "" || strings.TrimSpace(c.Seed) == "" || len(c.Seed) > 256 || c.Count < 1 || c.Count > 256 ||
		c.Width < 1000 || c.Width > 120000 || c.Pad < 0 || c.Pad > c.Width || c.Side < 1 || c.Side > 8 {
		return 0, errors.New("invalid blind-window settings")
	}
	end := x.CommandEnd
	if end < 0 {
		return 0, errors.New("negative command clock")
	}
	if len(x.Clock) > 0 {
		end = max(end, x.Clock[len(x.Clock)-1])
	}
	sawCommand := false
	for _, e := range x.Events {
		if e.At < 0 {
			return 0, errors.New("negative event clock")
		}
		end = max(end, e.At)
		sawCommand = sawCommand || e.Side == c.Side && e.Source == "commands"
	}
	for _, l := range x.Transients {
		if l.Created < 0 || l.Deleted < l.Created {
			return 0, errors.New("invalid lifetime")
		}
		end = max(end, l.Deleted)
	}
	if end < 1 || end > math.MaxInt64-2*c.Width {
		return 0, errors.New("invalid blind-window duration")
	}
	switch c.Kind {
	case "build_order", "research_order":
		if x.Source != "recording" || !sawCommand {
			return 0, errors.New("recording commands required for this side")
		}
	case "dual_range", "tower_observed", "wood_low", "military_drop", "maxpop_zero":
		usable := 0
		for _, f := range x.Frames {
			if f.Side != c.Side {
				continue
			}
			switch c.Kind {
			case "dual_range", "tower_observed":
				if x.Tracks["entities"] == 0 {
					continue
				}
			case "wood_low":
				if f.Wood == nil || *f.Wood < 0 {
					continue
				}
			case "military_drop":
				if f.Military == nil {
					continue
				}
			case "maxpop_zero":
				if f.MaxPopRaw == nil || f.Population == nil || *f.Population <= 0 {
					continue
				}
			}
			usable++
		}
		if x.Source == "recording" || usable == 0 || c.Kind == "military_drop" && usable < 2 {
			return 0, errors.New("missing observations for this side and question")
		}
	default:
		return 0, errors.New("unsupported blind question")
	}
	return end, nil
}

// BlindWindows deliberately has no dependency on the analysis report. Route
// observations to at most three windows, including their optional context.
func BlindWindows(facts *Facts, c BlindSpec) (BlindPacket, error) {
	x, err := facts.Ordered()
	if err != nil {
		return BlindPacket{}, err
	}
	end, err := blindEnd(x, c)
	if err != nil {
		return BlindPacket{}, err
	}
	n := 1 + (end-1)/c.Width
	indices := drawWindows(x.ID, c.Seed, n, min(int64(c.Count), n))
	p := BlindPacket{Version: blindVersion, Kind: c.Kind, Side: c.Side, Population: n}
	for _, idx := range indices {
		start := idx * c.Width
		stop := start + c.Width - 1
		if idx == n-1 {
			stop = end
		}
		p.Windows = append(p.Windows, BlindWindow{Start: start, End: stop, From: max(0, start-c.Pad), To: min(end, stop+c.Pad)})
	}
	visit := func(at int64, add func(*BlindWindow)) {
		i := sort.Search(len(p.Windows), func(i int) bool { return p.Windows[i].To >= at })
		for ; i < len(p.Windows) && p.Windows[i].From <= at; i++ {
			add(&p.Windows[i])
		}
	}
	for _, t := range x.Clock {
		visit(t, func(w *BlindWindow) { w.Clock = append(w.Clock, t) })
	}
	for _, e := range x.Events {
		visit(e.At, func(w *BlindWindow) { w.Events = append(w.Events, e) })
	}
	for _, f := range x.Frames {
		visit(f.At, func(w *BlindWindow) { w.Frames = append(w.Frames, f) })
	}
	for _, l := range x.Transients {
		visit(l.Deleted, func(w *BlindWindow) { w.Transients = append(w.Transients, l) })
	}
	// Stored frames are grouped by player. A reviewer needs chronological
	// evidence across players, without changing the source ordering in Facts.
	for _, w := range p.Windows {
		slices.SortStableFunc(w.Frames, func(a, b Frame) int { return cmp.Compare(a.At, b.At) })
		slices.SortStableFunc(w.Transients, func(a, b Life) int { return cmp.Compare(a.Deleted, b.Deleted) })
	}

	// Include facts outside the draw: changes there may alter the first
	// observation of a run in a selected window. Do not export their data.
	h := sha256.New()
	enc := json.NewEncoder(h)
	for _, v := range []any{blindVersion, Rules, c, indices, x} {
		if err := enc.Encode(v); err != nil {
			return BlindPacket{}, err
		}
	}
	p.Packet = hex.EncodeToString(h.Sum(nil))
	return p, nil
}

type BlindAnswer struct {
	Packet          string
	Start           int64
	Verdict, Reason string
}
type BlindRow struct {
	Start, End      int64
	Verdict, Reason string
	Candidates      []string
}
type BlindComparison struct {
	Packet, Rules, Kind                                     string
	Side                                                    int
	AgreedYes, AgreedNo, OnlyReviewer, OnlyProgram, Unknown int
	Rows                                                    []BlindRow
}

// CompareBlind is a window-level cross-check. No automatic label is generated
// for silent windows and a disagreement is not a confirmed detector error.
func CompareBlind(x *Facts, c BlindSpec, answers []BlindAnswer) (BlindComparison, error) {
	p, err := BlindWindows(x, c)
	if err != nil {
		return BlindComparison{}, err
	}
	if len(answers) != len(p.Windows) {
		return BlindComparison{}, errors.New("one answer required per sampled window")
	}
	labels := make(map[int64]BlindAnswer, len(answers))
	for _, a := range answers {
		if _, dup := labels[a.Start]; dup || a.Packet != p.Packet || strings.TrimSpace(a.Reason) == "" ||
			(a.Verdict != "yes" && a.Verdict != "no" && a.Verdict != "unknown") {
			return BlindComparison{}, errors.New("invalid, repeated or mismatched blind answer")
		}
		labels[a.Start] = a
	}
	for _, w := range p.Windows {
		if _, ok := labels[w.Start]; !ok {
			return BlindComparison{}, errors.New("missing sampled window")
		}
	}
	r, err := Analyze(x)
	if err != nil {
		return BlindComparison{}, err
	}
	out := BlindComparison{Packet: p.Packet, Rules: Rules, Kind: c.Kind, Side: c.Side}
	next := 0 // Analyze returns candidates sorted by start.
	for _, w := range p.Windows {
		a := labels[w.Start]
		row := BlindRow{Start: w.Start, End: w.End, Verdict: a.Verdict, Reason: a.Reason}
		for next < len(r.Candidates) && r.Candidates[next].Start <= w.End {
			cand := r.Candidates[next]
			next++
			if cand.Kind == c.Kind && cand.Side == c.Side && cand.Start >= w.Start {
				row.Candidates = append(row.Candidates, cand.ID)
			}
		}
		hit := len(row.Candidates) > 0
		switch {
		case a.Verdict == "unknown":
			out.Unknown++
		case a.Verdict == "yes" && hit:
			out.AgreedYes++
		case a.Verdict == "yes":
			out.OnlyReviewer++
		case hit:
			out.OnlyProgram++
		default:
			out.AgreedNo++
		}
		out.Rows = append(out.Rows, row)
	}
	return out, nil
}
