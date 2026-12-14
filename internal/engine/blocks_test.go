package engine

import (
	"math"
	"reflect"
	"slices"
	"testing"
)

func blockFixture() *Facts {
	return &Facts{
		ID: "fixture", Clock: []int64{300, 400, 10000, 20000, 30000},
		Frames: []Frame{
			{Side: 2, Window: 0, At: 300},
			{Side: 1, Window: 1, At: 400, Wood: new(float32)},
			{Side: 1, Window: 0, At: 300},
			{Side: 2, Window: 4, At: 30000},
		},
		Tracks: map[string]int64{"commands": 2, "events": 2, "entities": 12},
		Events: []Event{
			{At: 10000, Source: "commands", Row: 2},
			{At: 9999, Source: "events", Row: 1},
			{At: 10000, Source: "events", Row: 2},
			{At: 0, Source: "commands", Row: 1},
		},
		Transients: []Life{{Row: 6, Created: 9980, Deleted: 10019}, {Row: 5, Created: 9999, Deleted: 10000}},
	}
}

func TestBlocksPreserveEvidence(t *testing.T) {
	x := blockFixture()
	for _, width := range []int64{10000, 20000} {
		b, err := BuildBlocks(x, width)
		if err != nil {
			t.Fatal(err)
		}
		if err := VerifyBlocks(x, b, width); err != nil {
			t.Fatal(err)
		}
		if !reflect.DeepEqual(x, blockFixture()) {
			t.Fatal("mutated source")
		}
		var refs []Ref
		for _, block := range b {
			refs = append(refs, block.Events...)
		}
		if !slices.Equal(refs, []Ref{{"commands", 1, 0}, {"events", 1, 9999}, {"commands", 2, 10000}, {"events", 2, 10000}}) {
			t.Fatal(refs)
		}
		if width == 20000 {
			if len(b) != 2 || len(b[0].Events) != 4 || b[1].End != 30001 {
				t.Fatal(b)
			}
			continue
		}
		if len(b) != 4 || b[0].Start != 0 || b[0].End != 10000 || len(b[0].Events) != 2 || len(b[1].Events) != 2 || b[1].Start != 10000 {
			t.Fatal(b)
		}
		if !slices.Equal(b[1].Transients, []Ref{{"entities", 5, 10000}, {"entities", 6, 10019}}) {
			t.Fatal(b[1])
		}
		if !reflect.DeepEqual(b[2], TimeBlock{Match: x.ID, Start: 20000, End: 30000}) || len(b[1].Snapshots) != 0 {
			t.Fatal("invented gap data", b)
		}
		if len(b[0].Frames) != 3 || !slices.Equal(b[0].Snapshots, []BlockFrame{{1, Ref{"frame", 0, 300}}, {2, Ref{"frame", 0, 300}}}) {
			t.Fatal(b[0])
		}
		if b[3].End != 30001 || !slices.Equal(b[3].Snapshots, []BlockFrame{{2, Ref{"frame", 4, 30000}}}) {
			t.Fatal(b[3])
		}
	}
}

func TestBlocksCancellationBoundary(t *testing.T) {
	x := &Facts{Clock: []int64{0}, Events: []Event{
		{At: 1008202, Source: "events", Row: 1, Entity: 5386},
		{At: 1009008, Source: "commands", Row: 1, Kind: "cancelBuild"},
	}, Transients: []Life{{ID: 5386, Row: 7, Created: 1008202, Deleted: 1009021}}}
	for _, width := range []int64{1009000, 1009008} {
		b, err := BuildBlocks(x, width)
		if err != nil {
			t.Fatal(err)
		}
		if len(b) != 2 || len(b[0].Events) != 1 || len(b[1].Events) != 1 || len(b[1].Transients) != 1 || b[1].End != 1009022 {
			t.Fatal(b)
		}
		start := b[0].Events[0].At
		if b[1].Events[0].At-start != 806 || b[1].Transients[0].At-start != 819 {
			t.Fatal(b)
		}
	}
}

func TestBlocksRecording(t *testing.T) {
	x := &Facts{Source: "recording", CommandEnd: 20000, Events: []Event{{At: 20000, Source: "commands", Row: 1, Side: -1, Kind: "unknown"}}}
	b, err := BuildBlocks(x, 10000)
	if err != nil || len(b) != 3 || len(b[2].Events) != 1 || b[2].End != 20001 {
		t.Fatal(b, err)
	}
	for _, block := range b {
		if len(block.Frames)+len(block.Snapshots) != 0 {
			t.Fatal(block)
		}
	}
	x.CommandEnd = math.MaxInt64 - 1
	b, err = BuildBlocks(x, math.MaxInt64-2)
	if err != nil || len(b) != 2 || b[1].End != math.MaxInt64 {
		t.Fatal(b, err)
	}
}

func TestVerifyBlocksRejectsCorruption(t *testing.T) {
	x := blockFixture()
	for name, edit := range map[string]func([]TimeBlock){
		"identity":            func(b []TimeBlock) { b[0].Match = "other" },
		"empty bounds":        func(b []TimeBlock) { b[2].End++ },
		"lost":                func(b []TimeBlock) { b[0].Events = b[0].Events[1:] },
		"duplicate":           func(b []TimeBlock) { b[0].Events[1] = b[0].Events[0] },
		"same instant":        func(b []TimeBlock) { slices.Reverse(b[1].Events) },
		"wrong row":           func(b []TimeBlock) { b[1].Transients[0].Row++ },
		"missing observation": func(b []TimeBlock) { b[0].Frames = nil },
		"wrong side":          func(b []TimeBlock) { b[0].Snapshots[0].Side++ },
	} {
		t.Run(name, func(t *testing.T) {
			b, err := BuildBlocks(x, 10000)
			if err != nil {
				t.Fatal(err)
			}
			if VerifyBlocks(x, b[:3], 10000) == nil {
				t.Fatal("accepted truncation")
			}
			edit(b)
			if VerifyBlocks(x, b, 10000) == nil {
				t.Fatal("accepted corrupt block")
			}
		})
	}
}

func TestBlocksInvalidInput(t *testing.T) {
	for _, width := range []int64{-1, 0, 1} {
		if _, err := BuildBlocks(&Facts{Clock: []int64{maxTimeBlocks}}, width); err == nil {
			t.Fatal(width)
		}
	}
	for _, x := range []*Facts{
		nil,
		{Clock: []int64{1, 0}},
		{Clock: []int64{math.MaxInt64}},
		{Source: "recording", CommandEnd: -1},
		{Clock: []int64{0}, Transients: []Life{{Row: 1, Created: 2, Deleted: 1}}},
		{Clock: []int64{0}, Transients: []Life{{Row: 1}, {Row: 1}}},
		{Clock: []int64{0}, Events: []Event{{Source: "commands", Row: 1, At: -1}}},
		{Clock: []int64{0}, Events: []Event{{Source: "events", Row: 1}, {Source: "events", Row: 1, At: 1}}},
		{Clock: []int64{0}, Events: []Event{{Source: "frame", Row: 1}}},
		{Clock: []int64{0}, Events: []Event{{Source: "events", Row: 0}}},
		{Clock: []int64{0}, Events: []Event{{Source: "events", Row: 2}}, Tracks: map[string]int64{"events": 1}},
		{Clock: []int64{0}, Tracks: map[string]int64{"commands": 1}},
	} {
		if _, err := BuildBlocks(x, 10000); err == nil {
			t.Fatalf("accepted %+v", x)
		}
		if VerifyBlocks(x, nil, 10000) == nil {
			t.Fatalf("verified invalid source %+v", x)
		}
	}
}
