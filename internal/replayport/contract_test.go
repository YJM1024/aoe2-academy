package replayport

// Engine-port contract tests only. All state (including cache, staging and
// invocation history) is per test and in memory. No files, environment,
// application services, network, private material or external clock are read.

import (
	"context"
	"crypto/sha256"
	"errors"
	"fmt"
	"reflect"
	"slices"
	"testing"
	"time"
)

func synthetic(kind string) ReplayRequest {
	query := CapabilityQuery{Protocol: Protocol, Platform: "test", Format: "synthetic", Build: 1, SaveCode: 2,
		RulesRevision: "r1", ModRevision: "none", Mode: "test", Competition: "test", RosterRevision: "r1",
		View: "observer", Observer: "synthetic", Track: "position"}
	c := CapabilitySet{Query: query, Evidence: "test/" + kind, ProviderRevision: "test/1", Precision: "exact",
		Clock: Clock{Unit: "game_ms", Revision: "test/clock"}, Licensed: true, Readable: true, Replayable: true}
	return ReplayRequest{Capability: c, OriginalRef: "synthetic", OriginalSHA256: fmt.Sprintf("%x", sha256.Sum256([]byte("synthetic"))),
		ManifestSHA256: fmt.Sprintf("%x", sha256.Sum256([]byte("test manifest"))),
		Match:          "test", MatchRevision: "1", ClockRevision: c.Clock.Revision, Tenant: "test", Recipient: "test",
		Purpose: "contract", Key: "key1", GrantRevision: 1, ToMS: 20, CutoffMS: 19, MaxPages: 2, MaxBytes: 8192, Timeout: 2 * time.Second}
}

// This is the sole assembly point for a nonempty registration.
func isolated(kind string, client ReplayPort) *gate {
	req := synthetic(kind)
	return &gate{provider: client, evidence: req.Capability.Evidence, revision: req.Capability.ProviderRevision,
		grant: req, keys: map[string]*run{}, runs: map[string]*run{}}
}

type fake struct {
	req     ReplayRequest
	next    int
	stopped bool
}

func (f *fake) Probe(_ context.Context, q CapabilityQuery) (CapabilitySet, error) {
	if q != f.req.Capability.Query {
		return CapabilitySet{}, ErrUnsupported
	}
	return f.req.Capability, nil
}

func (f *fake) Start(_ context.Context, q ReplayRequest) (RunRef, error) {
	if q != f.req {
		return RunRef{}, ErrIdentity
	}
	id := "test/" + q.Key
	return RunRef{ID: id, Evidence: q.Capability.Evidence, Initial: Cursor{RunID: id}}, nil
}

func (f *fake) Next(_ context.Context, ref RunRef, c Cursor) (ReplayPage, error) {
	if f.stopped || int(c.Sequence) != f.next || f.next >= 2 {
		return ReplayPage{}, ErrCursor
	}
	f.next++
	return fixture(f.req, ref, c), nil
}

func (f *fake) Cancel(context.Context, RunRef) error { f.stopped = true; return nil }

func fixture(q ReplayRequest, ref RunRef, c Cursor) ReplayPage {
	from := int64(10 * c.Sequence)
	p := ReplayPage{Capability: q.Capability, OriginalSHA256: q.OriginalSHA256, ManifestSHA256: q.ManifestSHA256,
		Match: q.Match, MatchRevision: q.MatchRevision, Cursor: c, FromMS: from, ToMS: from + 10,
		Checkpoint: fmt.Sprint("test/", c.Sequence), End: c.Sequence == 1,
		Events: []Record{{AtMS: from, KnownMS: from, Order: 1, Entity: "test", Generation: "1", Field: "x", Value: "3"}},
		Deltas: []Record{{AtMS: from + 2, KnownMS: from + 2, Order: 2, Entity: "test", Generation: "1", Field: "x", Value: "4"}}}
	if p.End {
		p.PreviousSHA256 = fixture(q, ref, ref.Initial).SHA256
	} else {
		p.Next = Cursor{ref.ID, 1}
	}
	p.SHA256, _ = checksum(p)
	return p
}

func begin(t *testing.T, g *gate) RunRef {
	t.Helper()
	ctx := t.Context()
	c, err := g.Probe(ctx, g.grant.Capability.Query)
	if err != nil || c != g.grant.Capability || c.Resumable {
		t.Fatal("bad probe", err)
	}
	ref, err := g.Start(ctx, g.grant)
	if err != nil || ref.Evidence != g.evidence {
		t.Fatal("bad start", err)
	}
	return ref
}

func TestFakeContract(t *testing.T) {
	ctx := t.Context()
	f := &fake{req: synthetic("fake")}
	g := isolated("fake", f)
	if _, err := g.Start(ctx, g.grant); !errors.Is(err, ErrUnsupported) {
		t.Fatal("unprobed capability accepted")
	}
	ref := begin(t, g)
	if again, err := g.Start(ctx, g.grant); err != nil || again != ref {
		t.Fatal("start lost idempotency")
	}
	q := g.grant
	q.CutoffMS--
	if _, err := g.Start(ctx, q); !errors.Is(err, ErrConflict) {
		t.Fatal("changed input reused key")
	}
	q.Key = "other"
	if _, err := g.Start(ctx, q); !errors.Is(err, ErrIdentity) {
		t.Fatal("changed grant accepted")
	}
	for _, c := range []Cursor{{"foreign", 0}, {ref.ID, 1}} {
		if _, err := g.Next(ctx, ref, c); !errors.Is(err, ErrCursor) {
			t.Fatal("foreign or future cursor accepted")
		}
	}
	p, err := g.Next(ctx, ref, ref.Initial)
	if err != nil || p.End || p.Capability.Evidence != "test/fake" {
		t.Fatal("first page", err)
	}
	p.Events[0].Value = "changed by caller"
	again, err := g.Next(ctx, ref, ref.Initial)
	if err != nil || !reflect.DeepEqual(again, fixture(g.grant, ref, ref.Initial)) || f.next != 1 {
		t.Fatal("re-read changed cached content")
	}
	end, err := g.Next(ctx, ref, p.Next)
	if err != nil || !end.End || end.PreviousSHA256 != p.SHA256 || f.next != 2 {
		t.Fatal("second page", err)
	}
	if err := g.Cancel(ctx, ref); err != nil || f.stopped {
		t.Fatal("end was overwritten")
	}
	if again, err := g.Next(ctx, ref, p.Next); err != nil || !reflect.DeepEqual(again, end) {
		t.Fatal("closed page changed")
	}
	g.revoke()
	if _, err := g.Next(ctx, ref, ref.Initial); !errors.Is(err, ErrRevoked) {
		t.Fatal("revoked cache returned")
	}
	if _, err := g.Start(ctx, g.grant); !errors.Is(err, ErrRevoked) {
		t.Fatal("revoked run reused")
	}
	f = &fake{req: synthetic("fake")}
	g = isolated("fake", f)
	ref = begin(t, g)
	if err := g.Cancel(ctx, ref); err != nil || !f.stopped {
		t.Fatal("cancel did not reach provider")
	}
	if _, err := g.Next(ctx, ref, ref.Initial); !errors.Is(err, context.Canceled) || f.next != 0 {
		t.Fatal("canceled provider read")
	}
}

type stub struct {
	fake
	fault string
}

func (s *stub) Probe(ctx context.Context, q CapabilityQuery) (CapabilitySet, error) {
	c, err := s.fake.Probe(ctx, q)
	switch s.fault {
	case "unsupported":
		return CapabilitySet{}, ErrUnsupported
	case "version":
		c.Query.Build++
	case "license":
		c.Licensed = false
	case "provider":
		c.Evidence = "engine"
	}
	return c, err
}

func (s *stub) Next(ctx context.Context, ref RunRef, c Cursor) (ReplayPage, error) {
	p := fixture(s.req, ref, c)
	s.next++
	switch s.fault {
	case "timeout":
		<-ctx.Done()
		return ReplayPage{}, ctx.Err()
	case "retry":
		if s.next == 2 {
			return ReplayPage{}, ErrTemporary
		}
	case "chain":
		if c.Sequence > 0 {
			p.PreviousSHA256 = ""
		}
	case "gap":
		p.Events = nil
		p.Deltas = nil
		p.Gaps = []Gap{{0, 10, "unknown"}}
	case "absent":
		p.Events = nil
		p.Deltas = nil
	case "source":
		p.Capability.Evidence = "engine"
	case "match":
		p.Match = "wrong"
	case "digest":
		p.OriginalSHA256 = p.ManifestSHA256
	case "save":
		p.Capability.Query.SaveCode++
	case "view":
		p.Capability.Query.View = "player"
	case "order":
		p.Events = append(p.Events, p.Events[0])
	case "future":
		p.Deltas[0].KnownMS = s.req.CutoffMS + 1
	case "clock":
		p.FromMS--
	case "cursor":
		p.Next.RunID = "wrong"
	case "corrupt":
		p.Events[0].Value = "changed"
		return p, nil
	}
	p.SHA256, _ = checksum(p)
	return p, nil
}

func TestStubFailures(t *testing.T) {
	ctx := t.Context()
	for _, fault := range []string{"version", "unsupported", "license", "provider"} {
		s := &stub{fake: fake{req: synthetic("stub")}, fault: fault}
		g := isolated("stub", s)
		if _, err := g.Probe(ctx, g.grant.Capability.Query); err == nil {
			t.Fatal("probe accepted", fault)
		}
		if _, err := g.Start(ctx, g.grant); !errors.Is(err, ErrUnsupported) {
			t.Fatal("failed probe allowed start", fault)
		}
	}
	for _, fault := range []string{"source", "match", "digest", "save", "view", "order", "future", "clock", "cursor", "corrupt", "absent", "timeout", "chain", "gap", "retry", "budget"} {
		s := &stub{fake: fake{req: synthetic("stub")}, fault: fault}
		g := isolated("stub", s)
		if fault == "budget" {
			g.grant.MaxBytes = 1
			s.req = g.grant
		}
		ref := begin(t, g)
		cur := ref.Initial
		if fault == "chain" || fault == "retry" {
			first, err := g.Next(ctx, ref, cur)
			if err != nil {
				t.Fatal("failed before fault", fault, err)
			}
			cur = first.Next
		}
		read := ctx
		if fault == "timeout" {
			var cancel context.CancelFunc
			read, cancel = context.WithTimeout(ctx, 25*time.Millisecond)
			defer cancel()
		}
		page, err := g.Next(read, ref, cur)
		if fault == "gap" {
			if err != nil || len(page.Gaps) != 1 || len(page.Deltas) != 0 {
				t.Fatal("lost explicit unknown interval")
			}
			continue
		}
		var f *Failure
		if !errors.As(err, &f) || f.LastTrusted != cur || f.Track != "position" || f.Retryable != (fault == "retry") ||
			fault == "timeout" && !errors.Is(err, context.DeadlineExceeded) || fault == "chain" && f.Field != "previous" ||
			fault == "budget" && !errors.Is(err, ErrLimit) || page.SHA256 != "" {
			t.Fatal("bad failure scope", fault, err)
		}
		again, err := g.Next(ctx, ref, cur)
		if fault == "retry" {
			if err != nil || !again.End || s.next != 3 {
				t.Fatal("checkpoint retry failed", err)
			}
		} else if !errors.Is(err, f) {
			t.Fatal("terminal failure revived", fault)
		}
	}
}

// Hold one provider call even after it observes cancellation. The response
// must be discarded whether it arrives before or after the issuing call exits.
type mock struct {
	fake
	calls                               []string
	entered, aborted, release, returned chan struct{}
}

func (m *mock) Probe(ctx context.Context, q CapabilityQuery) (CapabilitySet, error) {
	m.calls = append(m.calls, "probe")
	return m.fake.Probe(ctx, q)
}
func (m *mock) Start(ctx context.Context, q ReplayRequest) (RunRef, error) {
	m.calls = append(m.calls, "start")
	return m.fake.Start(ctx, q)
}
func (m *mock) Next(ctx context.Context, r RunRef, c Cursor) (ReplayPage, error) {
	m.calls = append(m.calls, "next")
	close(m.entered)
	<-ctx.Done()
	close(m.aborted)
	<-m.release
	defer close(m.returned)
	return fixture(m.req, r, c), nil
}
func (m *mock) Cancel(ctx context.Context, r RunRef) error {
	m.calls = append(m.calls, "cancel")
	return m.fake.Cancel(ctx, r)
}

func TestMockCancellation(t *testing.T) {
	ctx, stop := context.WithTimeout(t.Context(), 5*time.Second)
	defer stop()
	for _, revoked := range []bool{false, true} {
		m := &mock{fake: fake{req: synthetic("mock")}, entered: make(chan struct{}), aborted: make(chan struct{}), release: make(chan struct{}), returned: make(chan struct{})}
		g := isolated("mock", m)
		ref := begin(t, g)
		done := make(chan error, 1)
		go func() { _, err := g.Next(ctx, ref, ref.Initial); done <- err }()
		select {
		case <-m.entered:
		case <-ctx.Done():
			t.Fatal("provider did not start")
		}
		want := context.Canceled
		calls := []string{"probe", "start", "next"}
		if revoked {
			g.revoke()
			want = ErrRevoked
		} else {
			for range 2 {
				if err := g.Cancel(ctx, ref); err != nil {
					t.Fatal("cancel", err)
				}
			}
			calls = append(calls, "cancel")
		}
		select {
		case <-m.aborted:
		case <-ctx.Done():
			t.Fatal("context not canceled")
		}
		select {
		case err := <-done:
			if !errors.Is(err, want) {
				t.Fatal("late write accepted", err)
			}
		case <-ctx.Done():
			t.Fatal("blocked on late provider")
		}
		close(m.release)
		select {
		case <-m.returned:
		case <-ctx.Done():
			t.Fatal("late provider did not finish")
		}
		if _, err := g.Next(ctx, ref, ref.Initial); !errors.Is(err, want) || len(g.runs[ref.ID].pages) > 0 || !slices.Equal(m.calls, calls) {
			t.Fatal("terminal state or call order changed", m.calls)
		}
	}
}
