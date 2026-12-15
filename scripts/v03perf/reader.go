package main

import (
	"context"
	"errors"
	"io"
	"os"
	"time"

	"github.com/YJM1024/aoe2-academy/internal/replaypack"
	"github.com/YJM1024/aoe2-academy/internal/statefeed"
)

var ctx = context.Background()

func openReader(f *os.File) *replaypack.Reader {
	st, err := f.Stat()
	must(err)
	r, err := replaypack.Open(ctx, f, st.Size())
	must(err)
	return r
}

func observation(f statefeed.Frame, target int64) point {
	// Filtering a window down to no events may yield an empty non-nil slice.
	if len(f.Events) == 0 {
		f.Events = nil
	}
	return point{TargetMS: target, AtMS: f.AtMS, Window: f.Window, SHA256: hashJSON(f)}
}
func seek(r *replaypack.Reader, t int64, start time.Time) point {
	before := r.Stats()
	if start.IsZero() {
		start = time.Now()
	}
	f, err := r.Seek(ctx, t)
	ns := time.Since(start).Nanoseconds()
	must(err)
	after := r.Stats()
	require(after.Prefetches == 0 && after.Discarded == 0, "prefetch unexpectedly active")
	p := observation(f, t)
	p.Cost.NS = ns
	p.Hits = after.Hits - before.Hits
	p.Misses = after.Misses - before.Misses
	return p
}

func worker(mode, path string, t int64) {
	start := time.Now()
	f, err := os.Open(path)
	must(err)
	defer f.Close()
	r := openReader(f)
	if mode == "cold" {
		emit(seek(r, t, start))
		return
	}
	require(mode == "random", "unknown worker")
	m := r.Manifest()
	var pairs []point
	for _, target := range targets(m.FirstMS, m.LastMS) {
		a := seek(r, target, time.Time{})
		b := seek(r, target, time.Time{})
		pairs = append(pairs, a, b)
	}
	emit(pairs)
}

// Reference is a forward pass over the actual archive. State is taken only
// from a world window at or before t. Events may be carried in the next frame.
func reference(r *replaypack.Reader, s *sample, next int64) point {
	queries := append([]int64{s.FirstMS}, targets(s.FirstMS, s.LastMS)...)
	queries = append(queries, next)
	refs := make([]point, len(queries))
	var prev statefeed.Frame
	prev.Window = -1
	tracks := map[string]int{"map": len(r.Header().Map.Terrain)}
	resolve := func(until int64, events []statefeed.Event) {
		if prev.Window < 0 {
			return
		}
		for i, t := range queries {
			if t < prev.AtMS || t >= until {
				continue
			}
			frame := prev
			source := events
			if t == prev.AtMS {
				source = prev.Events
			}
			frame.Events = nil
			for _, e := range source {
				if e.AtMS == t {
					frame.Events = append(frame.Events, e)
				}
			}
			refs[i] = observation(frame, t)
		}
	}
	var tail []statefeed.Event
	must(r.Read(ctx, 0, s.LastMS, func(f statefeed.Frame) error {
		for _, e := range f.Events {
			if e.Source == "entities" {
				tracks["entity_lifecycle"]++
			} else {
				tracks[e.Source]++
			}
		}
		tracks["fow"] += len(f.Fog)
		if f.Window < 0 {
			tail = f.Events
			return nil
		}
		require(f.Window == tracks["world"] && f.AtMS > prev.AtMS, "non-sequential world")
		tracks["world"]++
		tracks["entities"] += len(f.Entities)
		tracks["players"] += len(f.Players)
		resolve(f.AtMS, f.Events)
		prev = f
		return nil
	}))
	resolve(s.LastMS+1, tail)
	s.Tracks = tracks
	s.Reference = refs[:len(refs)-1]
	return refs[len(refs)-1]
}

// Damage one payload byte in an isolated file. No change to the export.
func corrupt(original *os.File, m replaypack.Manifest, expected point) damage {
	f, err := os.CreateTemp("", "s4-damage-*")
	must(err)
	defer os.Remove(f.Name())
	defer f.Close()
	_, err = io.Copy(f, io.NewSectionReader(original, 0, m.Size))
	must(err)
	i := len(m.Blocks) / 2
	b, n := m.Blocks[i], m.Blocks[i+1]
	off := b.Offset + b.PackedBytes/2
	buf := []byte{0}
	_, err = f.ReadAt(buf, off)
	must(err)
	buf[0] ^= 1
	_, err = f.WriteAt(buf, off)
	must(err)
	r := openReader(f)
	_, err = r.Seek(ctx, b.FirstMS)
	var bad *replaypack.BlockError
	require(errors.As(err, &bad) && bad.ID == b.ID && bad.FirstMS == m.Blocks[i-1].LastMS+1 && bad.LastMS == b.LastMS && r.Stats().Hits == 0, "wrong damage diagnosis")
	got, err := r.Seek(ctx, n.FirstMS)
	must(err)
	p := observation(got, n.FirstMS)
	require(p.SHA256 == expected.SHA256 && p.AtMS == expected.AtMS, "next block recovery")
	return damage{bad.ID, bad.FirstMS, bad.LastMS, n.FirstMS, p.SHA256, expected.SHA256}
}
