// Package academy coordinates the offline use cases. The command and future
// HTTP endpoints use this API without knowing the input format or SQL schema.
package academy

import (
	"context"
	"errors"
	"io"
	"slices"
	"sync"

	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/exchange"
	"github.com/YJM1024/aoe2-academy/internal/ingest"
	"github.com/YJM1024/aoe2-academy/internal/recording"
	"github.com/YJM1024/aoe2-academy/internal/store"
)

var ErrMissing = store.ErrMissing

type Match = store.Match
type Result struct {
	ID                        string
	ReusedFacts, ReusedReport bool
	Report                    *engine.Report
}
type Service struct {
	root string
	repo *store.DB
	// Bound the number of in-flight decode locks even for a long-running server.
	imports      [64]sync.Mutex
	explanations [64]sync.Mutex
}

func Open(root string) (*Service, error) {
	repo, err := store.Open(root)
	if err != nil {
		return nil, err
	}
	return &Service{root: root, repo: repo}, nil
}
func (s *Service) Close() error { return s.repo.Close() }
func keyFor(id string) store.Key {
	return store.Key{ID: id, Parser: ingest.Version, Rules: engine.Rules}
}

// Resolve once per operation. A concurrent upgrade must not mix revisions.
func (s *Service) resolve(id string) (store.Key, error) {
	k := keyFor(id)
	parser, err := s.repo.PreferredParser(id, k.Parser, ingest.LegacyVersion)
	k.Parser = parser
	return k, err
}
func (s *Service) List() ([]Match, error) {
	return s.repo.ListPreferred(ingest.Version, ingest.LegacyVersion)
}
func (s *Service) Recording(id string) (recording.Report, error) {
	var r recording.Report
	k, err := s.resolve(id)
	if err == nil {
		err = s.repo.Recording(k, &r)
	}
	return r, err
}
func (s *Service) Facts(id string) (*engine.Facts, error) {
	k, err := s.resolve(id)
	if err != nil {
		return nil, err
	}
	return s.facts(k)
}
func (s *Service) facts(k store.Key) (*engine.Facts, error) {
	var x engine.Facts
	if err := s.repo.Facts(k, &x); err != nil {
		return nil, err
	}
	if x.ID != k.ID {
		return nil, errors.New("source identity mismatch")
	}
	return &x, nil
}
func (s *Service) Report(id string) (*engine.Report, error) {
	k, err := s.resolve(id)
	if err != nil {
		return nil, err
	}
	return s.report(k)
}
func (s *Service) report(k store.Key) (*engine.Report, error) {
	var r engine.Report
	if err := s.repo.Report(k, &r); err != nil {
		return nil, err
	}
	if r.Summary.Match != k.ID || r.Summary.Rules != k.Rules {
		return nil, errors.New("report identity mismatch")
	}
	return &r, nil
}
func (s *Service) Import(path string) (Result, error) {
	src, err := ingest.Open(path)
	if err != nil {
		return Result{}, err
	}
	defer src.Close()
	return s.importSource(context.Background(), src, nil)
}

// importSource uses one snapshot for both the identity check and the import.
// Cancellation can stop publication up to the last check before Commit. Once
// the transaction begins, report its actual outcome even if the caller stops.
func (s *Service) importSource(ctx context.Context, src *ingest.Source, waiting func() error) (Result, error) {
	id := src.Digest
	lock := &s.imports[(id[0]^id[1])%64]
	lock.Lock()
	defer lock.Unlock()
	out := Result{ID: id}
	if err := ctx.Err(); err != nil {
		return out, err
	}
	k, err := s.resolve(id)
	if err != nil {
		return out, err
	}
	r, err := s.report(k)
	if err != nil && !errors.Is(err, ErrMissing) {
		return out, err
	}
	// A legacy header-only projection can become readable. Check its
	// exact wire version before decoding, leaving other old rows intact.
	upgrade := false
	if k.Parser == ingest.LegacyVersion && src.Format == "recording" && (r == nil || r.Summary.Tracks["commands"] == 0) {
		var old recording.Report
		if err := s.repo.Recording(k, &old); err != nil {
			return out, err
		}
		upgrade = len(old.Timeline) == 0 && !slices.Contains(old.Capabilities, "stream_clock_ms") && recording.SupportsStream(old.Build, old.SaveCode)
	}
	var x *engine.Facts
	if !upgrade {
		if r != nil {
			return Result{id, true, true, r}, ctx.Err()
		}
		x, err = s.facts(k)
		if err == nil {
			out.ReusedFacts = true
		} else if !errors.Is(err, ErrMissing) {
			return out, err
		}
	}
	var rec *recording.Report
	if !out.ReusedFacts {
		x, rec, err = src.Decode()
		if err != nil {
			return out, err
		}
	}
	if err := ctx.Err(); err != nil {
		return out, err
	}
	if waiting != nil {
		if err := waiting(); err != nil {
			return out, err
		}
	}
	if err := ctx.Err(); err != nil {
		return out, err
	}
	if out.ReusedFacts {
		out.Report, err = s.recompute(ctx, k, x)
		return out, err
	}
	evaluation, err := s.Evaluate(x)
	out.Report = evaluation.Report
	if err != nil {
		return out, err
	}
	if err = ctx.Err(); err != nil {
		return out, err
	}
	if err = src.Archive(s.root); err != nil {
		return out, err
	}
	var attachment any
	if rec != nil {
		attachment = rec
	}
	if err = ctx.Err(); err != nil {
		return out, err
	}
	return out, s.repo.Commit(keyFor(id), src.Format, x, attachment, out.Report)
}
func (s *Service) recompute(ctx context.Context, k store.Key, x *engine.Facts) (*engine.Report, error) {
	evaluation, err := s.Evaluate(x)
	r := evaluation.Report
	if err != nil {
		return nil, err
	}
	if err = ctx.Err(); err != nil {
		return nil, err
	}
	return r, s.repo.Commit(k, x.Source, nil, nil, r)
}
func (s *Service) Rebuild(id string) (*engine.Report, error) {
	k, err := s.resolve(id)
	if err != nil {
		return nil, err
	}
	x, err := s.facts(k)
	if err != nil {
		return nil, err
	}
	return s.recompute(context.Background(), k, x)
}
func (s *Service) Clip(id, point string, pad int64) (engine.Clip, error) {
	k, err := s.resolve(id)
	if err != nil {
		return engine.Clip{}, err
	}
	r, err := s.report(k)
	if err != nil {
		return engine.Clip{}, err
	}
	c, err := r.Find(point)
	if err != nil {
		return engine.Clip{}, err
	}
	x, err := s.facts(k)
	if err != nil {
		return engine.Clip{}, err
	}
	return x.Clip(c, pad)
}

func (s *Service) Export(id string, w io.Writer) error {
	k, e := s.resolve(id)
	if e != nil {
		return e
	}
	x, e := s.facts(k)
	if e != nil {
		return e
	}
	return exchange.Write(w, x, k.Parser)
}
