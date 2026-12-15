package replayport

import (
	"context"
	"crypto/sha256"
	"encoding/json"
	"errors"
	"fmt"
	"slices"
	"sync"
	"time"
)

// Each gate is scoped to a single trusted registration and authorization grant.
// Only the contract tests assemble a gate with a provider. There is deliberately
// no exported constructor or transport for a caller to supply a client or grant.
type gate struct {
	provider           ReplayPort
	evidence, revision string
	grant              ReplayRequest
	registration       sync.Mutex
	mu                 sync.Mutex
	probed             CapabilitySet
	revoked            bool
	keys               map[string]*run
	runs               map[string]*run
}

type run struct {
	request  ReplayRequest
	ref      RunRef
	pages    []ReplayPage
	bytes    int
	reading  bool
	stop     context.CancelFunc
	terminal error
}

func (g *gate) check(ctx context.Context) error {
	if err := ctx.Err(); err != nil {
		return err
	}
	if g.provider == nil {
		return ErrUnsupported
	}
	if g.revoked {
		return ErrRevoked
	}
	return nil
}

func (g *gate) Probe(ctx context.Context, q CapabilityQuery) (_ CapabilitySet, err error) {
	defer stageError("probe", q.Track, 0, 0, &err)
	g.registration.Lock()
	defer g.registration.Unlock()
	g.mu.Lock()
	err = g.check(ctx)
	if q == g.grant.Capability.Query {
		g.probed = CapabilitySet{}
	}
	g.mu.Unlock()
	if err != nil {
		return CapabilitySet{}, err
	}
	if q != g.grant.Capability.Query || q.Protocol != Protocol || q.Build == 0 || q.SaveCode == 0 {
		return CapabilitySet{}, ErrUnsupported
	}
	for _, v := range []string{q.Platform, q.Format, q.RulesRevision, q.ModRevision, q.Mode, q.Competition, q.RosterRevision, q.View, q.Observer, q.Track} {
		if v == "" || v == "unknown" {
			return CapabilitySet{}, ErrUnsupported
		}
	}
	c, err := invoke(ctx, g.grant.Timeout, func(c context.Context) (CapabilitySet, error) { return g.provider.Probe(c, q) })
	if err != nil {
		return CapabilitySet{}, err
	}
	g.mu.Lock()
	defer g.mu.Unlock()
	if err := g.check(ctx); err != nil {
		return CapabilitySet{}, err
	}
	if c.Query != q || c.Evidence != g.evidence || c.ProviderRevision != g.revision ||
		c.Clock.Revision == "" || c.Clock.Unit != "game_ms" || c.Clock.ErrorMS < 0 || c.Precision == "" {
		return CapabilitySet{}, ErrIdentity
	}
	if !c.Licensed {
		return CapabilitySet{}, ErrUnsupported
	}
	g.probed = c
	return c, nil
}

// Start serializes registration with key lookup. No run can be read until the
// full request and provider echoes match the authorized scope.
func (g *gate) Start(ctx context.Context, req ReplayRequest) (_ RunRef, err error) {
	defer stageError("start", req.Capability.Query.Track, req.FromMS, req.ToMS, &err)
	g.registration.Lock()
	defer g.registration.Unlock()
	g.mu.Lock()
	defer g.mu.Unlock()
	if err := g.check(ctx); err != nil {
		return RunRef{}, err
	}
	if old := g.keys[req.Key]; old != nil {
		if old.request != req {
			return RunRef{}, ErrConflict
		}
		return old.ref, nil
	}
	allowed := g.grant
	allowed.Key = req.Key
	if req != allowed || req.Key == "" || req.OriginalRef == "" || req.Recipient == "" ||
		req.Tenant == "" || req.Purpose == "" || req.GrantRevision == 0 ||
		!digest(req.OriginalSHA256) || !digest(req.ManifestSHA256) ||
		req.Match == "" || req.MatchRevision == "" || req.ClockRevision != req.Capability.Clock.Revision ||
		req.Capability.Evidence != g.evidence || req.Capability.ProviderRevision != g.revision {
		return RunRef{}, ErrIdentity
	}
	if req.Capability != g.probed || !req.Capability.Replayable || !req.Capability.Licensed {
		return RunRef{}, ErrUnsupported
	}
	if req.FromMS < 0 || req.ToMS <= req.FromMS || req.ToMS-1 > req.CutoffMS ||
		req.MaxPages <= 0 || req.MaxBytes <= 0 || req.Timeout <= 0 {
		return RunRef{}, ErrLimit
	}
	// Keep revocation and cancellation of existing runs available during I/O.
	g.mu.Unlock()
	ref, err := invoke(ctx, req.Timeout, func(c context.Context) (RunRef, error) { return g.provider.Start(c, req) })
	g.mu.Lock()
	if err != nil {
		return RunRef{}, err
	}
	if err := g.check(ctx); err != nil {
		return RunRef{}, err
	}
	if ref.ID == "" || ref.Initial != (Cursor{RunID: ref.ID}) || ref.Evidence != g.evidence || g.runs[ref.ID] != nil {
		return RunRef{}, ErrIdentity
	}
	r := &run{request: req, ref: ref}
	g.keys[req.Key], g.runs[ref.ID] = r, r
	return ref, nil
}

// revoke closes this whole authorization generation. Subsequent grants must
// use a new gate so that old cursors, retries and cached pages cannot revive.
func (g *gate) revoke() {
	g.mu.Lock()
	defer g.mu.Unlock()
	g.revoked = true
	for _, r := range g.runs {
		r.pages = nil
		r.terminal = ErrRevoked
		if r.stop != nil {
			r.stop()
		}
	}
}

// invoke also bounds an uncooperative provider. The buffered result channel has
// no access to the run's staging area. Late results cannot become visible.
func invoke[T any](ctx context.Context, timeout time.Duration, call func(context.Context) (T, error)) (T, error) {
	ctx, cancel := context.WithTimeout(ctx, timeout)
	defer cancel()
	type result struct {
		value T
		err   error
	}
	out := make(chan result, 1)
	go func() {
		if ctx.Err() != nil {
			return
		}
		v, e := call(ctx)
		out <- result{v, e}
	}()
	var zero T
	select {
	case <-ctx.Done():
		return zero, ctx.Err()
	case v := <-out:
		if err := ctx.Err(); err != nil {
			return zero, err
		}
		if v.err != nil {
			return zero, v.err
		}
		return v.value, nil
	}
}

func (g *gate) Next(ctx context.Context, ref RunRef, cur Cursor) (_ ReplayPage, err error) {
	defer stageError("next", g.grant.Capability.Query.Track, g.grant.FromMS, g.grant.ToMS, &err)
	g.mu.Lock()
	defer g.mu.Unlock()
	if err := g.check(ctx); err != nil {
		return ReplayPage{}, err
	}
	r := g.runs[ref.ID]
	if r == nil || r.ref != ref {
		return ReplayPage{}, ErrIdentity
	}
	if r.terminal != nil {
		return ReplayPage{}, r.terminal
	}
	n := len(r.pages)
	if cur.RunID != ref.ID || cur.Sequence > uint64(n) {
		return ReplayPage{}, ErrCursor
	}
	if cur.Sequence < uint64(n) {
		return clone(r.pages[cur.Sequence]), nil
	}
	if n > 0 && r.pages[n-1].End {
		return ReplayPage{}, ErrClosed
	}
	if r.reading {
		return ReplayPage{}, ErrConflict
	}
	if n >= r.request.MaxPages {
		return ReplayPage{}, r.fail(ErrLimit, "pages", "", "")
	}
	call, stop := context.WithCancel(ctx)
	r.stop, r.reading = stop, true
	g.mu.Unlock()
	page, err := invoke(call, r.request.Timeout, func(c context.Context) (ReplayPage, error) { return g.provider.Next(c, ref, cur) })
	stop()
	g.mu.Lock()
	r.stop, r.reading = nil, false
	if r.terminal != nil {
		return ReplayPage{}, r.terminal
	}
	if revoked := g.check(ctx); revoked != nil {
		err = revoked
	}
	if err != nil {
		return ReplayPage{}, r.fail(err, "provider", "", "")
	}
	size, err := r.verify(cur, page)
	if err != nil {
		return ReplayPage{}, err
	}
	if err := g.check(ctx); err != nil {
		return ReplayPage{}, r.fail(err, "authorization", "", "")
	}
	r.pages = append(r.pages, clone(page))
	r.bytes += size
	return page, nil
}

func (r *run) fail(cause error, field, want, got string) error {
	last, from := r.ref.Initial, r.request.FromMS
	if n := len(r.pages); n > 0 {
		last, from = r.pages[n-1].Next, r.pages[n-1].ToMS
	}
	f := failure("next", r.request.Capability.Query.Track, from, r.request.ToMS, cause)
	f.LastTrusted, f.Field, f.Expected, f.Actual = last, field, want, got
	if !f.Retryable {
		r.terminal = f
		r.pages = nil
	}
	return f
}

func stageError(stage, track string, from, to int64, result *error) {
	if _, ok := (*result).(*Failure); *result != nil && !ok {
		*result = failure(stage, track, from, to, *result)
	}
}

func failure(stage, track string, from, to int64, cause error) *Failure {
	f := &Failure{Stage: stage, Category: "rejected", Track: track, FromMS: from, ToMS: to,
		Retryable: errors.Is(cause, ErrTemporary), cause: cause}
	switch {
	case f.Retryable:
		f.Category = "temporary"
	case errors.Is(cause, context.DeadlineExceeded):
		f.Category = "timeout"
	case errors.Is(cause, context.Canceled):
		f.Category = "canceled"
	case errors.Is(cause, ErrRevoked):
		f.Category = "revoked"
	case errors.Is(cause, ErrIdentity):
		f.Category = "identity"
	case errors.Is(cause, ErrLimit):
		f.Category = "budget"
	case errors.Is(cause, ErrUnsupported):
		f.Category = "unsupported"
	case errors.Is(cause, ErrConflict):
		f.Category = "conflict"
	}
	return f
}

func (g *gate) Cancel(ctx context.Context, ref RunRef) (err error) {
	defer stageError("cancel", g.grant.Capability.Query.Track, g.grant.FromMS, g.grant.ToMS, &err)
	g.mu.Lock()
	if err := g.check(ctx); err != nil {
		g.mu.Unlock()
		return err
	}
	r := g.runs[ref.ID]
	if r == nil || r.ref != ref {
		g.mu.Unlock()
		return ErrIdentity
	}
	if terminal := r.terminal; terminal != nil {
		g.mu.Unlock()
		if errors.Is(terminal, context.Canceled) {
			return nil
		}
		return terminal
	}
	if len(r.pages) > 0 && r.pages[len(r.pages)-1].End {
		g.mu.Unlock()
		return nil
	}
	r.terminal = context.Canceled
	r.pages = nil
	if r.stop != nil {
		r.stop()
	}
	g.mu.Unlock()
	_, err = invoke(ctx, r.request.Timeout, func(c context.Context) (struct{}, error) { return struct{}{}, g.provider.Cancel(c, ref) })
	return err
}

func clone(p ReplayPage) ReplayPage {
	p.Events, p.Deltas, p.Gaps = slices.Clone(p.Events), slices.Clone(p.Deltas), slices.Clone(p.Gaps)
	return p
}

// The checksum covers every wire field except itself, including the preceding
// checksum, unknown intervals, run identity, issuer and source evidence.
func checksum(p ReplayPage) (string, int) {
	p.SHA256 = ""
	data, _ := json.Marshal(p)
	return fmt.Sprintf("%x", sha256.Sum256(data)), len(data) + 64
}

func (r *run) verify(cur Cursor, p ReplayPage) (int, error) {
	req := r.request
	if p.Capability != req.Capability || p.OriginalSHA256 != req.OriginalSHA256 ||
		p.ManifestSHA256 != req.ManifestSHA256 || p.Match != req.Match || p.MatchRevision != req.MatchRevision {
		return 0, r.fail(ErrIdentity, "source", "registered", "mismatch")
	}
	from, prev := req.FromMS, ""
	if n := len(r.pages); n > 0 {
		from, prev = r.pages[n-1].ToMS, r.pages[n-1].SHA256
	}
	next := Cursor{cur.RunID, cur.Sequence + 1}
	if p.End {
		next = Cursor{}
	}
	if p.Cursor != cur || p.Next != next || p.Checkpoint == "" {
		return 0, r.fail(ErrPage, "cursor", fmt.Sprint(cur), fmt.Sprint(p.Cursor))
	}
	if p.PreviousSHA256 != prev {
		return 0, r.fail(ErrPage, "previous", prev, p.PreviousSHA256)
	}
	if p.FromMS != from || p.FromMS >= p.ToMS || p.ToMS > req.ToMS || p.End != (p.ToMS == req.ToMS) {
		return 0, r.fail(ErrPage, "interval", fmt.Sprint(from, req.ToMS), fmt.Sprint(p.FromMS, p.ToMS))
	}
	if len(p.Events)+len(p.Deltas)+len(p.Gaps) == 0 {
		return 0, r.fail(ErrPage, "track", "records or explicit gap", "empty")
	}
	for _, records := range [][]Record{p.Events, p.Deltas} {
		for i, v := range records {
			if v.AtMS < from || v.AtMS >= p.ToMS || v.KnownMS < v.AtMS || v.KnownMS > req.CutoffMS ||
				v.Field == "" || v.Entity == "" || v.Generation == "" ||
				i > 0 && (records[i-1].AtMS > v.AtMS || records[i-1].AtMS == v.AtMS && records[i-1].Order >= v.Order) {
				return 0, r.fail(ErrPage, "record", "ordered in interval", fmt.Sprint(v.AtMS))
			}
		}
	}
	for _, gap := range p.Gaps {
		if gap.FromMS < from || gap.ToMS > p.ToMS || gap.ToMS <= gap.FromMS || gap.Reason == "" {
			return 0, r.fail(ErrPage, "gap", "within page", "invalid")
		}
		from = gap.ToMS
	}
	hash, size := checksum(p)
	if hash != p.SHA256 {
		return 0, r.fail(ErrPage, "checksum", hash, p.SHA256)
	}
	if size > req.MaxBytes-r.bytes {
		return 0, r.fail(ErrLimit, "bytes", "", "")
	}
	return size, nil
}
