package replayport_test

import (
	"archive/zip"
	"context"
	"errors"
	"os"
	"reflect"
	"slices"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/recording"
	"github.com/YJM1024/aoe2-academy/internal/replayport"
)

// Only the public, closed production port is in scope here. The two authorized
// inputs are parsed afresh and never passed to test providers.
func TestProductionRecording(t *testing.T) {
	raw, wrapped := os.Getenv("AOE2_NEW_RECORDING"), os.Getenv("ACADEMY_E2E_ZIP")
	if raw == "" || wrapped == "" {
		t.Skip("requires AOE2_NEW_RECORDING and ACADEMY_E2E_ZIP")
	}
	f, err := os.Open(raw)
	if err != nil {
		t.Fatal("cannot open approved recording")
	}
	defer f.Close()
	a, err := recording.Parse(f)
	if err != nil || a.Build != 188329 || a.SaveCode != 0x44e666 || len(a.Timeline) != 8056 {
		t.Fatal("wrong recording scope")
	}
	z, err := zip.OpenReader(wrapped)
	if err != nil {
		t.Fatal("cannot open approved ZIP")
	}
	defer z.Close()
	if len(z.File) != 1 {
		t.Fatal("wrong archive scope")
	}
	member, err := z.File[0].Open()
	if err != nil {
		t.Fatal("unreadable member")
	}
	defer member.Close()
	b, err := recording.Parse(member)
	if err != nil || b.SourceSHA256 != a.SourceSHA256 || !reflect.DeepEqual(a.Timeline, b.Timeline) {
		t.Fatal("different original")
	}
	for _, r := range []*recording.Report{&a, &b} {
		before := slices.Clone(r.Timeline)
		result, err := replayport.CheckRecording(t.Context(), r)
		if err != nil || result.Status != "unsupported" || result.Reason != "no_approved_provider" ||
			result.Commands != len(before) || result.Replayable || result.Resumable || !slices.Equal(before, r.Timeline) {
			t.Fatal("production downgrade must preserve commands and decline replay")
		}
	}
	t.Log("raw and single-entry ZIP retain 8056 commands each, no approved provider")
}

func TestProductionClosed(t *testing.T) {
	ctx := t.Context()
	p := replayport.Production()
	if c, err := p.Probe(ctx, replayport.CapabilityQuery{}); !errors.Is(err, replayport.ErrUnsupported) || c.Replayable || c.Resumable || c.Readable {
		t.Fatal("production probe opened")
	}
	for _, kind := range []string{"fake", "stub", "mock", "commands", "observation", "engine", ""} {
		req := replayport.ReplayRequest{Capability: replayport.CapabilitySet{Evidence: kind, Licensed: true, Replayable: true}}
		if _, err := p.Start(ctx, req); !errors.Is(err, replayport.ErrUnsupported) {
			t.Fatal("unregistered evidence opened")
		}
		ref := replayport.RunRef{ID: "foreign", Evidence: kind}
		if _, err := p.Next(ctx, ref, replayport.Cursor{RunID: ref.ID}); !errors.Is(err, replayport.ErrUnsupported) {
			t.Fatal("foreign page opened")
		}
		if err := p.Cancel(ctx, ref); !errors.Is(err, replayport.ErrUnsupported) {
			t.Fatal("foreign run accepted")
		}
	}
	if _, err := replayport.CheckRecording(ctx, nil); !errors.Is(err, replayport.ErrIdentity) {
		t.Fatal("accepted nil recording")
	}
	canceled, stop := context.WithCancel(ctx)
	stop()
	if _, err := p.Probe(canceled, replayport.CapabilityQuery{}); !errors.Is(err, context.Canceled) {
		t.Fatal("ignored cancellation")
	}
}
