package projection

import (
	"context"
	"os"
	"reflect"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/replaypack"
	"github.com/YJM1024/aoe2-academy/internal/statefeed"
)

func TestProjectionRestrictedSource(t *testing.T) {
	ctx := t.Context()
	src := material(t, "AOE_PLAYBACK_KOTD4")
	file, err := os.CreateTemp(t.TempDir(), "pack")
	if err != nil {
		t.Fatal("temporary package unavailable")
	}
	defer file.Close()
	m, err := replaypack.Build(ctx, src, file)
	if err != nil {
		t.Fatal("package build failed")
	}
	r, err := replaypack.Open(ctx, file, m.Size)
	if err != nil {
		t.Fatal("package open failed")
	}
	for _, seat := range []int{-1, 0, 3} {
		if _, err := Restrict(r, seat, 80570); err != ErrUnavailable {
			t.Fatal("invalid seat accepted")
		}
	}
	if _, err := Restrict(r, 1, -1); err != ErrUnavailable {
		t.Fatal("invalid cutoff accepted")
	}
	s, err := Restrict(r, 1, 80570)
	if err != nil {
		t.Fatal("valid grant refused")
	}
	for _, at := range []int64{80570, 79564, 80569, 80570} {
		got, err := s.Seek(ctx, at)
		obj := entity(got, 1863)
		if err != nil || obj == nil || obj.Remembered != (at == 80570) || obj.LastSeenMS == nil || *obj.LastSeenMS != 79564 || got.AtMS > at || got.Events != nil || got.Players != nil || got.Fog != nil {
			t.Fatal("restricted seek or reverse seek")
		}
	}
	for _, at := range []int64{-1, 4945, 80571} {
		if _, err := s.Seek(ctx, at); err != ErrUnavailable {
			t.Fatal("out-of-range read")
		}
	}
	leak := func(statefeed.Event) error { t.Fatal("hidden event"); return nil }
	if s.Events(ctx, 4946, 80570, leak) != nil || s.Events(ctx, 4946, 80571, leak) != ErrUnavailable {
		t.Fatal("restricted clock exposed event boundaries")
	}
	cancelled, cancel := context.WithCancel(ctx)
	cancel()
	if _, err := s.Seek(cancelled, 80570); err != ErrUnavailable {
		t.Fatal("cancelled seek")
	}
	if s.Events(cancelled, 4946, 80570, leak) != ErrUnavailable {
		t.Fatal("cancelled events")
	}
	// A different observer cannot inherit the first observer's memory even
	// if the server reuses the same immutable input blocks.
	other, err := Restrict(r, 2, 80570)
	if err != nil {
		t.Fatal("second seat unavailable")
	}
	f, err := other.Seek(ctx, 80570)
	obj := entity(f, 1863)
	if err != nil || obj == nil || obj.Remembered || *obj.LastSeenMS != 80570 {
		t.Fatal("perspective crossover")
	}
	// Damage only the disposable private copy. A fresh reader must not
	// publish a partial result, a block number or a storage diagnostic.
	first := m.Blocks[0].Offset
	var b [1]byte
	if _, err = file.ReadAt(b[:], first); err != nil {
		t.Fatal("test read")
	}
	b[0] ^= 1
	if _, err = file.WriteAt(b[:], first); err != nil {
		t.Fatal("test write")
	}
	broken, err := replaypack.Open(ctx, file, m.Size)
	if err != nil {
		t.Fatal("directory damaged")
	}
	restricted, err := Restrict(broken, 1, 80570)
	if err != nil {
		t.Fatal("header unavailable")
	}
	if f, err = restricted.Seek(ctx, 80570); err != ErrUnavailable || !reflect.DeepEqual(f, statefeed.Frame{}) {
		t.Fatal("raw error or partial response escaped")
	}
}
