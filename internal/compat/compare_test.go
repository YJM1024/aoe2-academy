package compat

import (
	"bytes"
	"compress/flate"
	"context"
	"errors"
	"maps"
	"os"
	"path/filepath"
	"slices"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/capability"
	"github.com/YJM1024/aoe2-academy/internal/recording"
	"github.com/YJM1024/aoe2-academy/internal/replayport"
)

func synthetic(t *testing.T, build, save uint32) []byte {
	t.Helper()
	h := make([]byte, 118)
	copy(h, "VER 9.4")
	for i, n := range map[int]uint32{8: 0xbf800000, 12: save, 16: build, 80: 0x25fa3, 84: 0x25fa3, 100: 2, 113: 0x25fa3} {
		le.PutUint32(h[i:], n)
	}
	var z bytes.Buffer
	f, _ := flate.NewWriter(&z, flate.BestSpeed)
	if _, err := f.Write(h); err != nil {
		t.Fatal(err)
	}
	if err := f.Close(); err != nil {
		t.Fatal(err)
	}
	var b []byte
	put := func(nums ...uint32) {
		for _, n := range nums {
			b = le.AppendUint32(b, n)
		}
	}
	put(uint32(z.Len()+8), 0)
	b = append(b, z.Bytes()...)
	put(5, 500, 1, 1, 2, 0, 0, 0, 2, 9)
	for i, code := range []byte{106, 255, 128, 106, 106} {
		slot := byte(1)
		ms := uint32(9)
		if i == 3 {
			slot = 3
		}
		if i == 4 {
			put(2, 3)
			ms = 12
		}
		put(1, 8)
		b = append(b, code, slot, 4, 0)
		put(4, ms)
	}
	put(6, 12, 4, 1, 1, 1, 0xb159a4ce, 0x437bdb05)
	return b
}

func pair(t *testing.T, b []byte) (Evidence, Evidence) {
	t.Helper()
	rec, err := recording.Parse(bytes.NewReader(b))
	if err != nil {
		t.Fatal(err)
	}
	k := capability.FromRecording(rec).Key
	arch, err := Inspect(rec, k)
	if err != nil {
		t.Fatal(err)
	}
	ref, err := Reparse(t.Context(), bytes.NewReader(b), k)
	if err != nil {
		t.Fatal(err)
	}
	return arch, ref
}

func TestExactKey(t *testing.T) {
	a, _ := pair(t, synthetic(t, 188329, 0x44e666))
	for _, change := range []func(*capability.Key){
		func(k *capability.Key) { k.Build++ }, func(k *capability.Key) { k.SaveCode++ }, func(k *capability.Key) { k.SaveCode-- },
		func(k *capability.Key) { k.Mod = "data" }, func(k *capability.Key) { k.Rules = "ranked" }, func(k *capability.Key) { k.Mode = "standard" },
		func(k *capability.Key) { k.View = "player" }, func(k *capability.Key) { k.Source = "sage" }, func(k *capability.Key) { k.Platform = "PC" },
		func(k *capability.Key) { k.Format = "new" }, func(k *capability.Key) { k.Protocol = "support/2" },
	} {
		k := a.key
		change(&k)
		if _, err := Inspect(a.rec, k); !errors.Is(err, capability.ErrMismatch) {
			t.Fatal("accepted a different scope")
		}
	}
	for _, p := range [][2]uint32{{188329, 0x44e665}, {188329, 0x44e667}, {188328, 0x44e666}, {158041, 0x44e666}, {188329, 0x429999}} {
		arch, ref := pair(t, synthetic(t, p[0], p[1]))
		r, err := Compare(arch, ref)
		if err != nil || !slices.Equal(r.Retained, []string{"de_header"}) || r.Reference.Method != "de-header/1" || r.LastEqualMS != -1 {
			t.Fatal("header-only evidence leaked stream support")
		}
	}
}

func TestFirstDifference(t *testing.T) {
	b := synthetic(t, 158041, 0x429999)
	for _, tc := range []struct {
		name, field    string
		index, omitted int
		alter          func(*recording.Report)
	}{
		{"two", "time_ms", 0, 0, func(r *recording.Report) { r.Timeline[0].TimeMS--; r.Timeline[4].TimeMS -= 2 }},
		{"ties", "offset", 1, 0, func(r *recording.Report) { r.Timeline[1], r.Timeline[2] = r.Timeline[2], r.Timeline[1] }},
		{"middle", "missing", 1, 2, func(r *recording.Report) { r.Timeline = slices.Delete(r.Timeline, 1, 3) }},
		{"unknown", "kind", 1, 0, func(r *recording.Report) { r.Timeline[1].Kind = "move" }},
		{"tail", "missing", 4, 1, func(r *recording.Report) { r.Timeline = r.Timeline[:4] }},
		{"gap", "gap", 1, 0, func(r *recording.Report) { r.Gaps[1].End-- }},
		{"clock", "postgame", -1, 0, func(r *recording.Report) { r.Postgame = false }},
	} {
		t.Run(tc.name, func(t *testing.T) {
			a, ref := pair(t, b)
			tc.alter(&a.rec)
			a, err := Inspect(a.rec, a.key)
			if err != nil {
				t.Fatal(err)
			}
			r, err := Compare(a, ref)
			if err != nil || r.Status != "different" || r.First == nil || r.First.Index != tc.index || r.First.Field != tc.field || r.Omitted != tc.omitted || !slices.Contains(r.Invalidated, "command_target") || !slices.Contains(r.Retained, "de_header") || r.Reference.Unknown != 2 || r.Reference.Unattributed != 1 {
				t.Fatalf("%v %+v", err, r)
			}
			if tc.name == "two" && (r.MaxError["time_ms"] != 2 || r.LastEqualMS != -1 || r.First.TimeMS != 9) {
				t.Fatal("first vs maximum")
			}
		})
	}
}

func TestIdentity(t *testing.T) {
	b := synthetic(t, 188329, 0x44e666)
	a, ref := pair(t, b)
	b[a.rec.Timeline[0].Offset+12]++
	_, other := pair(t, b)
	for _, pair := range [][2]Evidence{{a, a}, {ref, ref}, {ref, a}, {a, other}, {a, {}}} {
		if _, err := Compare(pair[0], pair[1]); !errors.Is(err, ErrIdentity) {
			t.Fatal("accepted unrelated or self reference")
		}
	}
	ctx, cancel := context.WithCancel(t.Context())
	cancel()
	if _, err := Reparse(ctx, bytes.NewReader(b), a.key); !errors.Is(err, context.Canceled) {
		t.Fatal("ignored cancellation")
	}
	if _, err := Reparse(t.Context(), bytes.NewReader(b[:len(b)-1]), a.key); err == nil {
		t.Fatal("accepted damaged footer")
	}
}

func TestHistoricalRecordings(t *testing.T) {
	a, d, h := os.Getenv("AOE2_NEW_RECORDING"), os.Getenv("AOE2_RECORDINGS"), os.Getenv("AOE2_HOLDOUT")
	if a == "" || d == "" || h == "" {
		t.Skip("requires authorized historical recordings")
	}
	for _, tc := range []struct {
		name, path              string
		build, save, ms         uint32
		packets, unknown, syncs int
	}{
		{"A", a, 188329, 0x44e666, 2812250, 8056, 575, 215878},
		{"B", filepath.Join(d, "de-66.6.aoe2record"), 158041, 0x429999, 2220129, 3333, 297, 162366},
		{"C", filepath.Join(d, "de-61.5.aoe2record"), 107882, 0x3d8000, 1674855, 6508, 309, 128667},
		{"B_holdout", filepath.Join(h, "427086205.aoe2record"), 158041, 0x429999, 2766308, 9234, 261, 54934},
		{"C_holdout", filepath.Join(h, "test_recording.aoe2record"), 107882, 0x3d8000, 1994193, 2674, 136, 153201},
		{"same_code", filepath.Join(h, "MP11.aoe2record"), 160062, 0x429999, 0, 0, 0, 0},
	} {
		t.Run(tc.name, func(t *testing.T) {
			b, err := os.ReadFile(tc.path)
			if err != nil {
				t.Fatal("authorized input unavailable")
			}
			arch, ref := pair(t, b)
			decision, err := replayport.CheckRecording(t.Context(), &arch.rec)
			if err != nil || decision.Status != "unsupported" || decision.Reason != "no_approved_provider" || decision.Commands != tc.packets || decision.Replayable || decision.Resumable {
				t.Fatal("wrong engine fallback")
			}
			r, err := Compare(arch, ref)
			s := r.Reference
			if err != nil || r.Status != "equal" || r.First != nil || arch.key.Build != tc.build || arch.key.SaveCode != tc.save || s.ClockMS != tc.ms || s.Packets != tc.packets || s.Unknown != tc.unknown || s.Syncs != tc.syncs || s.Checks != tc.syncs/500 || s.Postgame != (tc.ms != 0) || arch.Support.Replayable || arch.Support.Resumable {
				t.Fatalf("historical discrepancy %v %+v %+v", err, s, r.First)
			}
			slots := map[byte]int{}
			for _, c := range arch.rec.Timeline {
				if c.Kind == "unknown" {
					if c.Slot != 0 || c.Code != b[c.Offset+8] {
						t.Fatal("unknown action inferred a slot or changed code")
					}
					slots[b[c.Offset+9]]++
				}
			}
			if !maps.Equal(slots, s.UnknownSlots) || s.Unattributed != 0 {
				t.Fatal("unknown action and slot counts conflated")
			}
			t.Logf("build %d, packets %d, unknown %d, outside slot range %d", tc.build, s.Packets, s.Unknown, s.Unattributed)
			if tc.ms == 0 {
				if !slices.Equal(r.Retained, []string{"de_header"}) {
					t.Fatal("cross-build support")
				}
				return
			}
			if !slices.Contains(r.Retained, "commands") || slices.Contains(r.Retained, "terrain") != (tc.build == 188329) {
				t.Fatal("unexpected track set")
			}
			// Preserve the end clock while deleting a middle packet and the tail.
			mid := tc.packets / 2
			cut := arch.rec
			cut.Timeline = slices.Delete(slices.Clone(cut.Timeline[:tc.packets-1]), mid, mid+1)
			partial, err := Inspect(cut, arch.key)
			if err != nil {
				t.Fatal(err)
			}
			dropped, err := Compare(partial, ref)
			if err != nil || dropped.Omitted != 2 || dropped.First == nil || dropped.First.Index != mid || dropped.First.Field != "missing" {
				t.Fatal("silent internal or end loss")
			}
			// Raw packet identity and time must survive even an unknown layout.
			for i, c := range arch.rec.Timeline {
				if c.Kind != "unknown" {
					continue
				}
				arch.rec.Timeline[i].Code++
				changed, e := Compare(arch, ref)
				if e != nil || changed.First == nil || changed.First.Index != i || changed.First.Field != "code" {
					t.Fatal("unknown action lost its identity")
				}
				arch.rec.Timeline[i] = c
				break
			}
			for i := 1; i < len(arch.rec.Timeline); i++ {
				if arch.rec.Timeline[i-1].TimeMS != arch.rec.Timeline[i].TimeMS {
					continue
				}
				cs := arch.rec.Timeline
				cs[i], cs[i-1] = cs[i-1], cs[i]
				changed, e := Compare(arch, ref)
				if e != nil || changed.First == nil || changed.First.Index != i-1 || changed.First.Field != "offset" {
					t.Fatal("same tick swap missed")
				}
				cs[i], cs[i-1] = cs[i-1], cs[i]
				break
			}
			arch.rec.Timeline[mid].Code++
			arch.rec.Timeline[mid+2].Code++
			drift, err := Compare(arch, ref)
			if err != nil || drift.First == nil || drift.First.Index != mid || drift.First.Field != "code" || drift.First.TimeMS != int64(ref.rec.Timeline[mid].TimeMS) || drift.LastEqualMS != int64(ref.rec.Timeline[mid-1].TimeMS) {
				t.Fatal("missed first error")
			}
		})
	}
}
