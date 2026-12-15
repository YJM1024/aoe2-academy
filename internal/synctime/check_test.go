package synctime

import (
	"context"
	"encoding/json"
	"errors"
	"os"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/ingest"
	"github.com/YJM1024/aoe2-academy/internal/sage"
)

func TestCheckIdentity(t *testing.T) {
	a := &sage.Source{Digest: "a"}
	b := &sage.Source{Digest: "b"}
	for _, ref := range []*sage.Source{nil, b} {
		if r, e := Check(t.Context(), a, ref); !errors.Is(e, ErrIdentity) || r.Status != "rejected" || r.Manifest != "" {
			t.Fatal(r, e)
		}
	}
	if _, e := Check(t.Context(), a, a); !errors.Is(e, ErrSource) {
		t.Fatal(e)
	}
	ctx, cancel := context.WithCancel(t.Context())
	cancel()
	if _, e := Check(ctx, a, a); !errors.Is(e, context.Canceled) {
		t.Fatal(e)
	}
}

func TestClock(t *testing.T) {
	sample := func() streams {
		s := streams{unit: "game_ms"}
		for i := 1; i <= 5; i++ {
			p := point{Row: i, Entity: i, Owner: 2, AtMS: int64(i * 100)}
			s.events = append(s.events, p)
			p.Row += 100
			s.births = append(s.births, p)
		}
		return s
	}
	check := func(s streams, want error) Report {
		t.Helper()
		r, e := compare(s)
		if !errors.Is(e, want) || (r.Status == "matched") != (want == nil) {
			t.Fatal(r, e)
		}
		return r
	}
	s := sample()
	check(s, nil)
	s.births[2].AtMS++
	s.births[3].AtMS -= 5
	if r := check(s, ErrClock); r.MaxErrorMS != 5 || r.FirstDifference == nil || r.FirstDifference.BirthRow != 103 || r.Matched != 5 {
		t.Fatal(r)
	}
	s = sample()
	for i := range s.events {
		s.events[i].AtMS += 42
	}
	check(s, ErrClock)
	s = sample()
	s.events[1], s.events[2] = s.events[2], s.events[1]
	check(s, ErrClock)
	s = sample()
	s.births[1], s.births[2] = s.births[2], s.births[1]
	check(s, ErrClock)
	s = sample()
	s.births = append(s.births[:2], s.births[3:]...)
	check(s, ErrClock)
	s = sample()
	s.events = append(s.events[:2], s.events[3:]...)
	check(s, ErrClock)
	s = sample()
	s.births[1].Entity = 1
	check(s, ErrClock)
	s = sample()
	s.births[1].Owner = 1
	check(s, ErrClock)
	s = sample()
	s.unit = "seconds"
	check(s, ErrClock)
	s = sample()
	for i := 1; i <= 3; i++ {
		s.events[i].AtMS = 100
		s.births[i].AtMS = 100
	}
	if r := check(s, ErrInsufficient); r.Status != "unverified" {
		t.Fatal(r)
	}
	check(streams{unit: "game_ms"}, ErrInsufficient)
}

func TestCheckCorpus(t *testing.T) {
	file := os.Getenv("ACADEMY_CORPUS")
	if file == "" {
		t.Skip("requires ACADEMY_CORPUS")
	}
	data, e := os.ReadFile(file)
	var paths map[string]string
	if e != nil || json.Unmarshal(data, &paths) != nil {
		t.Fatal("missing corpus")
	}
	var previous *sage.Source
	for _, tc := range []struct {
		name                                         string
		events, births, pairs, times, initial, extra int
		first, last                                  int64
	}{
		{"KotD4", 208, 221, 203, 170, 5, 18, 107270, 1908970},
		{"00123", 178, 199, 176, 163, 2, 23, 1768, 1798875},
	} {
		src, e := ingest.OpenContext(t.Context(), paths[tc.name], nil)
		if e != nil {
			t.Fatal("cannot read sample", tc.name)
		}
		defer src.Close()
		a := &sage.Source{Digest: src.Digest, Files: src.Files}
		r, e := Check(t.Context(), a, a)
		if e != nil || r.Status != "matched" || r.EventCount != tc.events || r.BirthCount != tc.births || r.Matched != tc.pairs || r.DistinctMS != tc.times || r.InitialCount != tc.initial || r.UnpairedBirthCount != tc.extra || r.FirstMS != tc.first || r.LastMS != tc.last || r.MaxErrorMS != 0 || r.IndependentCapture || r.IndependentEngine || r.EventSHA256 != src.SHA256["events.parquet"] || r.BirthSHA256 != src.SHA256["entities.parquet"] || len(r.Anchors) != tc.pairs {
			t.Fatal(tc.name, e, r.Reason, r.EventCount, r.BirthCount, r.Matched, r.DistinctMS, r.InitialCount, r.UnpairedBirthCount, r.FirstMS, r.LastMS)
		}
		found := false
		for _, p := range r.Anchors {
			if p.EventMS != p.BirthMS || p.Generation != 1 || p.ResidualMS != 0 {
				t.Fatal(tc.name, p)
			}
			if p.EventRow == 2604 && p.BirthRow == 3187281 && p.EventMS == 1008202 {
				found = true
			}
		}
		if previous != nil {
			// Alter just one observed timestamp in memory. Rehashing or rewriting the
			// sealed source is unnecessary, and no synthetic success case is used.
			real, _, _, err := read(t.Context(), a, a)
			if err != nil {
				t.Fatal(err)
			}
			mid := len(real.events) / 2
			row := real.events[mid].Row
			real.events[mid].AtMS++
			drift, err := compare(real)
			if !errors.Is(err, ErrClock) || drift.FirstDifference == nil || drift.FirstDifference.EventRow != row || drift.MaxErrorMS != 1 {
				t.Fatal("real drift", err, drift.Reason)
			}
			real.events = append(real.events[:mid], real.events[mid+1:]...)
			if _, err = compare(real); !errors.Is(err, ErrClock) {
				t.Fatal("real event omission", err)
			}

			if !found {
				t.Fatal("missing transient")
			}
			if _, e = Check(t.Context(), a, previous); !errors.Is(e, ErrIdentity) {
				t.Fatal(e)
			}
			forged := &sage.Source{Digest: a.Digest, Files: previous.Files}
			if _, e = Check(t.Context(), a, forged); !errors.Is(e, ErrSource) {
				t.Fatal(e)
			}
		}
		previous = a
	}
}
