package alignment

import (
	"context"
	"errors"
	"maps"
	"os"
	"slices"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/ingest"
	"github.com/YJM1024/aoe2-academy/internal/sage"
)

// TestExportAlignment uses real exports only. The two reference reads are
// independent of the facts projection, not independent captures of a game.
func TestExportAlignment(t *testing.T) {
	ctx := t.Context()
	a, b := os.Getenv("AOE_PLAYBACK_KOTD4"), os.Getenv("ACADEMY_DES05_CANCEL")
	if a == "" || b == "" {
		t.Skip("requires AOE_PLAYBACK_KOTD4 and ACADEMY_DES05_CANCEL")
	}
	var first *sage.Source
	for n, path := range []string{a, b} {
		s, err := ingest.Open(path)
		if err != nil {
			t.Fatal("cannot snapshot authorized export", n)
		}
		defer s.Close()
		source := &sage.Source{Digest: s.Digest, Files: s.Files}
		obs, err := source.Observe(ctx, nil)
		if err != nil {
			t.Fatal("cannot read authorized facts", n)
		}
		f := obs.Facts
		r, err := CheckObservation(ctx, source, f, obs.PlayerRows)
		if err != nil {
			t.Fatal("reference failed", n, err)
		}
		if r.Status != "matched" || r.Reason != "same_export_observed_fields_only" || r.IndependentEngine ||
			r.IndependentCapture || r.ReferenceManifest != s.Digest ||
			r.First != nil || r.Clock.Unit != "game_ms" || r.Clock.ZeroMS != 0 || r.Clock.ToleranceMS != 0 || len(r.Tracks) != 5 {
			t.Fatal("expected a limited same-export comparison", n, r.Status)
		}
		// Independently frozen by the DuckDB raw-table read.
		rows := [][5]int{{1893, 5679, 10787, 6240, 3443118}, {1801, 5403, 7924, 7499, 5705479}}[n]
		for i, tr := range r.Tracks {
			if tr.RawRows != rows[i] || tr.Matched == 0 || tr.Matched != tr.Expected || tr.First != nil || tr.MaxClockErrorMS != 0 || tr.Wrong+tr.Extra+tr.Missing != 0 {
				t.Fatal("incomplete reference coverage", n, tr.Name, tr.RawRows, tr.Matched)
			}
			t.Logf("export %d %s raw=%d checked=%d", n, tr.Name, tr.RawRows, tr.Matched)
		}
		if r.Tracks[0].FirstMS != []int64{4946, 1040}[n] || r.Tracks[0].LastMS != []int64{1909997, 1802424}[n] ||
			r.Tracks[1].Matched != 2*rows[0] || r.Tracks[4].Matched != []int{158807, 121492}[n] ||
			f.Frames[0].Food == nil || *f.Frames[0].Food != []float32{0, 50}[n] {
			t.Fatal("wrong clock or projection", n)
		}
		if n == 0 {
			first = source
			checkDamage(t, source, f, obs.PlayerRows)
			continue
		}
		if _, err := Check(ctx, first, f); !errors.Is(err, ErrIdentity) {
			t.Fatal("accepted different export")
		}
		spoof := *first
		spoof.Digest = source.Digest
		if _, err := Check(ctx, &spoof, f); !errors.Is(err, ErrIdentity) {
			t.Fatal("trusted relabeled source")
		}
	}
}

func checkDamage(t *testing.T, s *sage.Source, f *engine.Facts, playerRows map[[2]int]int) {
	ctx := t.Context()
	if r, err := Check(ctx, nil, f); err != nil || r.Status != "unverified" || r.First != nil {
		t.Fatal("missing reference")
	}
	canceled, stop := context.WithCancel(ctx)
	stop()
	if _, err := Check(canceled, s, f); !errors.Is(err, context.Canceled) {
		t.Fatal("ignored cancellation")
	}
	foreign := *f
	foreign.Source = "recording"
	if _, err := Check(ctx, s, &foreign); !errors.Is(err, ErrIdentity) {
		t.Fatal("accepted wrong evidence")
	}
	ref, err := readReference(ctx, s)
	if err != nil {
		t.Fatal(err)
	}
	// Only private, in-memory copies of the decoded real input are changed.
	x := *f
	x.Events = slices.Clone(f.Events)
	for i, event := range x.Events {
		if event.Source != "commands" {
			continue
		}
		switch event.Row {
		case 2:
			x.Events[i].Units = []int{}
		case 1527:
			x.Events[i].Units = nil
		}
	}
	r, err := compare(ctx, ref, &x)
	if err != nil || r.First == nil || r.First.Track != "commands" || r.First.Row != 2 ||
		r.First.Field != "unitIds" || r.First.Expected != "<nil>" || r.First.Actual != "[]" || r.Tracks[3].Wrong != 2 {
		t.Fatal("lost distinction between absent and empty lists", err)
	}
	rows := maps.Clone(playerRows)
	for win := 10; win < 13; win++ {
		delete(rows, [2]int{win, 2})
	}
	r, err = compareRows(ctx, ref, f, rows)
	if err != nil || r.First == nil || r.First.Track != "players" || r.First.Side != 2 ||
		r.First.Window != 10 || r.First.LastMatchMS != f.Clock[9] || r.Tracks[1].Missing != 3 ||
		r.Tracks[1].GapCount != 1 || r.Tracks[1].LongestGapMS != f.Clock[13]-f.Clock[10] {
		t.Fatal("another player obscured the gap or last match", r.First, err)
	}
	delete(rows, [2]int{0, 2})
	r, err = compareRows(ctx, ref, f, rows)
	if err != nil || r.First == nil || r.First.LastMatchMS != -1 || r.First.Window != 0 || r.First.Side != 2 {
		t.Fatal("claimed a previous match before first player sample", r.First, err)
	}
	x = *f
	x.Frames = slices.Clone(f.Frames)
	v1, v2 := *x.Frames[20].Food+1, *x.Frames[10].Wood+2
	x.Frames[20].Food = &v1
	x.Frames[10].Wood = &v2
	r, err = compare(ctx, ref, &x)
	if err != nil || r.Status != "different" || r.Tracks[1].Wrong != 2 || r.First == nil ||
		r.First.AtMS != f.Clock[10] || r.First.LastMatchMS != f.Clock[9] || r.First.Row != 32 ||
		r.First.Field != "wood" || r.First.Expected == r.First.Actual || r.First.Tolerance != 0 ||
		r.Tracks[1].MaxAbsError["wood"] != 2 || r.Tracks[1].MaxAbsError["food"] != 1 {
		t.Fatal("first difference not localized", r.First, err)
	}
	x = *f
	x.Clock = slices.Delete(slices.Clone(f.Clock), 100, 110)
	r, err = compare(ctx, ref, &x)
	if err != nil || r.Status != "different" || r.Tracks[0].Missing != 10 || r.Tracks[0].GapCount != 1 || r.Tracks[0].LongestGapMS != f.Clock[110]-f.Clock[100] ||
		r.First == nil || r.First.Row != 101 || r.First.AtMS != f.Clock[100] || r.First.Actual != "missing" {
		t.Fatal("missed internal gap")
	}
	x = *f
	x.Clock = slices.Clone(f.Clock)
	x.Clock[10]++
	r, err = compare(ctx, ref, &x)
	if err != nil || r.Tracks[0].MaxClockErrorMS != 1 || r.First == nil || r.First.Field != "time_ms" {
		t.Fatal("accepted clock drift")
	}
	x.Clock[10], x.Clock[11] = x.Clock[11], x.Clock[10]
	if _, err := compare(ctx, ref, &x); !errors.Is(err, ErrOrder) {
		t.Fatal("accepted reordered world")
	}
	x = *f
	x.Events = slices.Clone(f.Events)
	x.Events[0], x.Events[1] = x.Events[1], x.Events[0]
	if _, err := compare(ctx, ref, &x); !errors.Is(err, ErrOrder) {
		t.Fatal("accepted reordered events")
	}
	// Perturb the separately decoded reference as well as the candidate.
	// A later error in an earlier-checked track must not hide the first one.
	damaged := slices.Clone(ref)
	damaged[0].points = slices.Clone(ref[0].points)
	damaged[0].points[30].at++
	damaged[1].points = slices.Clone(ref[1].points)
	player := &damaged[1].points[20]
	player.values = slices.Clone(player.values)
	player.values[1] = player.values[1].(float32) + 1
	r, err = compare(ctx, damaged, f)
	if err != nil || r.First == nil || r.First.Track != "players" || r.First.AtMS != f.Clock[10] ||
		r.First.Field != "population" || r.Tracks[0].Wrong != 1 || r.Tracks[1].Wrong != 1 {
		t.Fatal("wrong first difference across tracks")
	}
	damaged = slices.Clone(ref)
	damaged[2].points = slices.Delete(slices.Clone(ref[2].points), 50, 55)
	r, err = compare(ctx, damaged, f)
	if err != nil || r.First == nil || r.First.Track != "events" || r.First.Row != 51 || r.Tracks[2].Extra != 5 {
		t.Fatal("extra events not localized")
	}
	damaged[2].points = nil
	r, err = compare(ctx, damaged, f)
	if err != nil || r.Status != "unverified" || r.Tracks[2].ReferenceIssue == "" || r.First != nil {
		t.Fatal("claimed a result without reference points")
	}
	t.Log("detected two changed values, missing interval, skew, ordering, reference edits, extra events and unsupported comparison")
}
