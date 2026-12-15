package statefeed

import (
	"context"
	"errors"
	"math"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/observation"
)

func TestSlice(t *testing.T) {
	values := []Event{{AtMS: 1008202, Row: 4195}, {AtMS: 1008202, Row: 4196}, {AtMS: 1009008, Row: 4198}}
	got := Slice(values, 1008202, 1009007)
	if len(got) != 2 || got[0].Row != 4195 || got[1].Row != 4196 || len(Slice(values, 1009008, 1009008)) != 1 || len(Slice(values, 1008203, 1008202)) != 0 {
		t.Fatal("same-tick order or cutoff")
	}
}

func TestFirstDifference(t *testing.T) {
	mk := func() Frame {
		return Frame{Window: 1, AtMS: 2, Entities: []Entity{{ID: -2, LastSeen: []*uint32{nil, new(uint32(0))}, Action: &Action{Type: new(0), StartTime: new(float32(0))}}}, Events: []Event{{Record: observation.Record{Values: map[string]any{"a": []any{}, "b": uint32(0)}}}}}
	}
	a, b := mk(), mk()
	if p := FirstDifference(a, b); p != "" {
		t.Fatal(p)
	}
	b.Entities[0].Action.StartTime = new(math.Float32frombits(1 << 31))
	if p := FirstDifference(a, b); p != "Entities[0].Action.StartTime.value" {
		t.Fatal(p)
	}
	b = mk()
	b.Entities[0].LastSeen[0] = new(uint32(0))
	if p := FirstDifference(a, b); p != "Entities[0].LastSeen[0].missing" {
		t.Fatal(p)
	}
	b = mk()
	b.Events[0].Record.Values["a"] = nil
	if p := FirstDifference(a, b); p != "Events[0].Record.Values[a].missing" {
		t.Fatal(p)
	}
	b = mk()
	b.Events[0].Record.Values["b"] = int(0)
	if p := FirstDifference(a, b); p != "Events[0].Record.Values[b].type" {
		t.Fatal(p)
	}
}

func TestGenerationBoundary(t *testing.T) {
	h := history{-8: {{first: 1, last: 3, row: 1}, {first: 3, last: 7, row: 3}}, -1: {{first: 1, last: 7}}}
	if h.resolve(-8, 2) != 1 || h.resolve(-8, 3) != 0 || h.resolve(-8, 4) != 2 || h.resolve(-8, 0) != 0 || h.resolve(-1, 3) != 0 || h.generation(-8, 2) != 1 || h.generation(-8, 3) != 2 {
		t.Fatal("ambiguous reuse or negative reference")
	}
}

func TestStreamRefuses(t *testing.T) {
	ctx, cancel := context.WithCancel(context.Background())
	cancel()
	if !errors.Is(Stream(ctx, nil, nil, nil), context.Canceled) {
		t.Fatal("cancellation lost")
	}
	if Stream(context.Background(), nil, nil, nil) == nil {
		t.Fatal("missing material accepted")
	}
}
