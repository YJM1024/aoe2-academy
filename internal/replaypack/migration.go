package replaypack

import (
	"context"

	"io"
	"reflect"

	"github.com/YJM1024/aoe2-academy/internal/observation"
	"github.com/YJM1024/aoe2-academy/internal/playback"

	"github.com/YJM1024/aoe2-academy/internal/statefeed"
)

// A migrated package has neither player evidence nor a verified mapping to
// the full SAGE source. Keep the original observation digest and gaps.
func legacyHeader(a *playback.Archive) statefeed.Header {
	return legacyInfo(a.SourceSHA256(), a.Info())
}
func legacyInfo(digest string, info playback.Info) statefeed.Header {
	h := statefeed.Header{Digest: digest, Map: info}
	h.Report.Format = originLegacy
	h.Report.Tracks = map[string]observation.Track{
		"map":   {Source: originLegacy, Precision: "terrain/elevation", Samples: int64(len(h.Map.Terrain)), FirstMS: -1, LastMS: -1},
		"world": {Source: originLegacy, Precision: "discrete spectator snapshots, filtered entities", FirstMS: h.Map.FirstMS, LastMS: h.Map.LastMS, Samples: int64(h.Map.Frames)},
	}
	for _, name := range []string{"generation", "players", "events", "commands", "action", "facing", "fow", "lifetime", "entity_source_row"} {
		h.Report.Gaps = append(h.Report.Gaps, observation.Gap{Track: name, Reason: "not recorded in SAGEOBS1", Window: -1, FirstMS: h.Map.FirstMS, LastMS: h.Map.LastMS})
	}
	return h
}
func projectLegacy(f playback.Frame) statefeed.Frame {
	out := statefeed.Frame{AtMS: f.AtMS, Window: f.Window, Entities: make([]statefeed.Entity, len(f.Entities))}
	for i, e := range f.Entities {
		out.Entities[i] = statefeed.Entity{ID: e.ID, OwnerID: e.OwnerID, MasterID: e.MasterID, RefMasterID: e.RefMasterID, Model: e.Model, X: new(e.X), Y: new(e.Y), State: new(e.State)}
	}
	return out
}

// Archive.At is the v1 public lookup. Find the first observation after
// previous using a bounded search, without assuming a fixed frame interval.
func nextLegacy(ctx context.Context, a *playback.Archive, previous int64, want int, last int64) (playback.Frame, error) {
	lo, hi := previous+1, last
	probe := min(previous+1000, last)
	for lo <= hi {
		if err := ctx.Err(); err != nil {
			return playback.Frame{}, err
		}
		f, ok, err := a.At(probe)
		if err != nil || !ok {
			return playback.Frame{}, ErrInvalid
		}
		switch {
		case f.Window == want:
			if f.AtMS <= previous {
				return playback.Frame{}, ErrInvalid
			}
			return f, nil
		case f.Window < want:
			lo = probe + 1
			if hi == last {
				probe = min(last, probe+max(16, probe-previous))
				continue
			}
		default:
			hi = f.AtMS - 1
		}
		probe = lo + (hi-lo)/2
	}
	return playback.Frame{}, ErrInvalid
}

// Migrate reads the old file without changing it. The caller verifies the
// independent whole-file credential before and after, dual-reads the staged
// output with CompareLegacy, then atomically publishes to a new path.
func Migrate(ctx context.Context, old io.ReaderAt, size int64, w io.Writer) (Manifest, error) {
	if err := ctx.Err(); err != nil {
		return Manifest{}, err
	}
	a, err := playback.ReadArchive(old, size)
	if err != nil {
		return Manifest{}, ErrInvalid
	}
	h := legacyHeader(a)
	return writePackage(ctx, originLegacy, w, func(begin func(statefeed.Header) error, emit func(statefeed.Frame) error) error {
		if err := begin(h); err != nil {
			return err
		}
		previous := h.Map.FirstMS - 1
		for i := 0; i < h.Map.Frames; i++ {
			f, err := nextLegacy(ctx, a, previous, i, h.Map.LastMS)
			if err != nil {
				return err
			}
			if err := emit(projectLegacy(f)); err != nil {
				return err
			}
			previous = f.AtMS
		}
		return nil
	})
}
func CompareLegacy(ctx context.Context, old io.ReaderAt, size int64, r *Reader) error {
	if err := ctx.Err(); err != nil {
		return err
	}
	a, err := playback.ReadArchive(old, size)
	if err != nil {
		return ErrInvalid
	}
	if r == nil || r.m.Origin != originLegacy || r.m.SourceSHA256 != a.SourceSHA256() {
		return ErrIdentity
	}
	if !reflect.DeepEqual(r.header, legacyHeader(a)) {
		return ErrInvalid
	}
	count := 0
	err = r.Read(ctx, 0, r.m.LastMS, func(f statefeed.Frame) error {
		v, ok, err := a.At(f.AtMS)
		if err != nil || !ok || f.Window != count || v.Window != count || statefeed.FirstDifference(projectLegacy(v), f) != "" {
			return ErrInvalid
		}
		count++
		return nil
	})
	if err != nil {
		return err
	}
	if count != r.header.Map.Frames {
		return ErrInvalid
	}
	return nil
}
