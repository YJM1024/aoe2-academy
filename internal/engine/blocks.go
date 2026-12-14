package engine

import (
	"cmp"
	"fmt"
	"math"
	"slices"
)

// BlockFrame identifies an observation. A window number alone is shared by
// all participants and cannot identify a frame.
type BlockFrame struct {
	Side int
	Ref
}

// TimeBlock indexes [Start, End) in game milliseconds. Resolve references
// against the original Facts, including its clock, limitations and null values.
// Events retain stable time order. Simultaneous tracks imply no causal order.
// Transients index each whole lifecycle once, at deletion (as in Evidence).
// Frames are ordered by participant then window. Snapshots are a display
// subset: the first actual observation per participant inside this block.
// Never carry them across a gap or treat them as observations at Start.
type TimeBlock struct {
	Match              string
	Start, End         int64
	Events, Transients []Ref
	Frames, Snapshots  []BlockFrame
}

// Bound dense allocations even when a source has only one far-future row.
const maxTimeBlocks = 1_000_000

// BuildBlocks partitions every projected record without changing the input.
// The final exclusive bound is one millisecond past the last source timestamp,
// including the command clock. It does not assert a game outcome or duration.
func BuildBlocks(x *Facts, widthMS int64) ([]TimeBlock, error) {
	if widthMS <= 0 {
		return nil, fmt.Errorf("invalid block width %d", widthMS)
	}
	v, err := x.Ordered()
	if err != nil {
		return nil, err
	}
	last := v.CommandEnd
	if last < 0 {
		return nil, fmt.Errorf("negative command clock")
	}
	if n := len(v.Clock); n > 0 {
		last = max(last, v.Clock[n-1])
	}
	if n := len(v.Events); n > 0 {
		last = max(last, v.Events[n-1].At)
	}
	for _, l := range v.Transients {
		if l.Created < 0 || l.Deleted < l.Created {
			return nil, fmt.Errorf("invalid transient interval at row %d", l.Row)
		}
		last = max(last, l.Deleted)
	}
	if last == math.MaxInt64 || last/widthMS >= maxTimeBlocks {
		return nil, fmt.Errorf("cannot partition through %d ms at width %d", last, widthMS)
	}

	seen := map[string]map[int]bool{"commands": {}, "events": {}, "entities": {}}
	check := func(r Ref) error {
		rows := seen[r.Source]
		n, declared := v.Tracks[r.Source]
		if r.At < 0 || r.Row <= 0 || rows[r.Row] || (declared && int64(r.Row) > n) {
			return fmt.Errorf("invalid or duplicate block reference %v", r)
		}
		rows[r.Row] = true
		return nil
	}
	for _, e := range v.Events {
		if e.Source != "commands" && e.Source != "events" {
			return nil, fmt.Errorf("invalid event track %q at row %d", e.Source, e.Row)
		}
		if err := check(row(e)); err != nil {
			return nil, err
		}
	}
	for _, track := range []string{"commands", "events"} {
		if n, ok := v.Tracks[track]; ok && n != int64(len(seen[track])) {
			return nil, fmt.Errorf("%s track length mismatch", track)
		}
	}
	for _, l := range v.Transients {
		if err := check(Ref{"entities", l.Row, l.Deleted}); err != nil {
			return nil, err
		}
	}

	blocks := make([]TimeBlock, last/widthMS+1)
	for i := range blocks {
		start := int64(i) * widthMS
		blocks[i] = TimeBlock{Match: v.ID, Start: start, End: start + min(widthMS, last+1-start)}
	}
	for _, e := range v.Events {
		b := &blocks[e.At/widthMS]
		b.Events = append(b.Events, row(e))
	}
	for _, f := range v.Frames {
		b := &blocks[f.At/widthMS]
		r := BlockFrame{f.Side, frame(f)}
		if n := len(b.Frames); n == 0 || b.Frames[n-1].Side != f.Side {
			b.Snapshots = append(b.Snapshots, r)
		}
		b.Frames = append(b.Frames, r)
	}
	for _, l := range v.Transients {
		b := &blocks[l.Deleted/widthMS]
		b.Transients = append(b.Transients, Ref{"entities", l.Row, l.Deleted})
	}
	for i := range blocks {
		slices.SortStableFunc(blocks[i].Transients, func(a, b Ref) int { return cmp.Compare(a.At, b.At) })
	}
	return blocks, nil
}

// VerifyBlocks checks the complete ordered reference index, including empty
// intervals. Content changes behind identical locators require a source digest.
func VerifyBlocks(x *Facts, blocks []TimeBlock, widthMS int64) error {
	want, err := BuildBlocks(x, widthMS)
	if err != nil {
		return err
	}
	if len(want) != len(blocks) {
		return fmt.Errorf("expected %d blocks, got %d", len(want), len(blocks))
	}
	for i, b := range blocks {
		w := want[i]
		switch {
		case b.Match != w.Match || b.Start != w.Start || b.End != w.End:
			return fmt.Errorf("block %d identity or bounds mismatch", i)
		case !slices.Equal(b.Events, w.Events):
			return fmt.Errorf("block %d event references mismatch", i)
		case !slices.Equal(b.Transients, w.Transients):
			return fmt.Errorf("block %d transient references mismatch", i)
		case !slices.Equal(b.Frames, w.Frames) || !slices.Equal(b.Snapshots, w.Snapshots):
			return fmt.Errorf("block %d observation references mismatch", i)
		}
	}
	return nil
}
