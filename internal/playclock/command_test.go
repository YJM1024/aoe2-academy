package playclock

import (
	"encoding/json"
	"math"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/statefeed"
)

func TestCommands(t *testing.T) {
	for input, want := range map[string]Command{
		`{"op":"speed","rate":"0.25"}`: {Op: "speed", Rate: "0.25"},
		`{"op":"speed","rate":2.0}`:    {Op: "speed", Rate: "2"},
		`{"op":"speed","rate":50e-2}`:  {Op: "speed", Rate: "0.5"},
		`{"op":"seek","ms":0}`:         {Op: "seek"},
		`{"ms":0,"op":"tick"}`:         {Op: "tick"},
		`{"op":"next"}`:                {Op: "next"},
	} {
		var got Command
		if err := json.Unmarshal([]byte(input), &got); err != nil || got != want {
			t.Fatalf("decode %s: %v", input, err)
		}
		raw, err := json.Marshal(got)
		var again Command
		if err != nil || json.Unmarshal(raw, &again) != nil || again != want {
			t.Fatalf("round trip %s", input)
		}
	}
	for _, input := range []string{
		`null`, `{}`, `{"op":"bogus"}`, `{"op":"seek"}`, `{"op":"seek","ms":null}`,
		`{"op":"tick","ms":1.5}`, `{"op":"tick","ms":9223372036854775808}`,
		`{"op":"tick","ms":-1}`, `{"op":"seek","ms":"7"}`, `{"op":"pause","ms":0}`,
		`{"op":"speed","rate":"1.00"}`, `{"op":"speed","rate":1.00000000000000001}`,
		`{"op":"speed","rate":1e999999999999}`, `{"op":"speed","rate":-2}`,
		`{"op":"speed","rate":0}`, `{"op":"speed","rate":3}`, `{"op":"speed","rate":true}`,
		`{"op":"prev","op":"next"}`, `{"op":"seek","ms":1,"ms":2}`, `{"op":"play","arg":0}`,
	} {
		var cmd Command
		if err := json.Unmarshal([]byte(input), &cmd); err == nil {
			t.Fatalf("accepted %s", input)
		}
	}
}

func TestRates(t *testing.T) {
	for rate, q := range map[string]int64{"0.25": 1, "0.5": 2, "1": 4, "2": 8, "4": 16, "8": 32} {
		p := cursor{rate: rate}
		for i := int64(1); i <= 1001; i++ {
			next, err := p.advance(1, math.MaxInt64)
			if err != nil || next != i*q/4 || p.remainder != i*q%4 {
				t.Fatalf("drift at %s step %d", rate, i)
			}
			p.ms = next
		}
	}
	p := cursor{rate: "0.25"}
	for _, rate := range []string{"0.25", "0.5", "0.25"} {
		p.rate = rate
		var err error
		p.ms, err = p.advance(1, 1)
		if err != nil {
			t.Fatal(err)
		}
	}
	if p.ms != 1 || p.remainder != 0 {
		t.Fatal("speed change lost remainder")
	}
}

func TestBounds(t *testing.T) {
	if _, err := New(nil, 0, 0); err != ErrSource {
		t.Fatal("missing source")
	}
	p := cursor{rate: "1"}
	if n, err := p.advance(math.MaxInt64, math.MaxInt64); err != nil || n != math.MaxInt64 {
		t.Fatal("valid large tick")
	}
	p.rate = "8"
	if _, err := p.advance(math.MaxInt64, math.MaxInt64); err != ErrRange {
		t.Fatal("overflow")
	}
	p = cursor{ms: 5, rate: "0.25"}
	if _, err := p.advance(1, 5); err != ErrRange || p.remainder != 0 {
		t.Fatal("fractional advance past cutoff")
	}
	if _, err := p.advance(-1, 8); err != ErrRange {
		t.Fatal("backward tick")
	}
}

func TestDisplayOrder(t *testing.T) {
	events := []statefeed.Event{
		{AtMS: 1, Source: "commands", Row: 5},
		{AtMS: 1, Source: "commands", Row: 6},
		{AtMS: 1, Source: "entities", Row: 1, Kind: "created"},
		{AtMS: 1, Source: "entities", Row: 1, Kind: "deleted"},
		{AtMS: 1, Source: "events", Row: 1},
		{AtMS: 2, Source: "commands", Row: 2},
	}
	for i, a := range events {
		for j, b := range events {
			if after(a, b) != (i > j) {
				t.Fatalf("display order %d/%d", i, j)
			}
		}
	}
}
