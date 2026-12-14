// Package academy coordinates the offline use cases. The command and future
// HTTP endpoints use this API without knowing the input format or SQL schema.
package academy

import (
	"errors"
	"io"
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
func (s *Service) List() ([]Match, error) { return s.repo.List(ingest.Version) }
func (s *Service) Recording(id string) (recording.Report, error) {
	var r recording.Report
	err := s.repo.Recording(keyFor(id), &r)
	return r, err
}
func (s *Service) Facts(id string) (*engine.Facts, error) {
	var x engine.Facts
	if err := s.repo.Facts(keyFor(id), &x); err != nil {
		return nil, err
	}
	if x.ID != id {
		return nil, errors.New("source identity mismatch")
	}
	return &x, nil
}
func (s *Service) Report(id string) (*engine.Report, error) {
	var r engine.Report
	if err := s.repo.Report(keyFor(id), &r); err != nil {
		return nil, err
	}
	if r.Summary.Match != id || r.Summary.Rules != engine.Rules {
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
	id := src.Digest
	lock := &s.imports[(id[0]^id[1])%64]
	lock.Lock()
	defer lock.Unlock()
	out := Result{ID: id}
	r, err := s.Report(id)
	if err == nil {
		return Result{id, true, true, r}, nil
	}
	if !errors.Is(err, ErrMissing) {
		return out, err
	}
	x, err := s.Facts(id)
	if err == nil {
		out.ReusedFacts = true
		out.Report, err = s.recompute(x)
		return out, err
	}
	if !errors.Is(err, ErrMissing) {
		return out, err
	}
	x, rec, err := src.Decode()
	if err != nil {
		return out, err
	}
	evaluation, err := s.Evaluate(x)
	out.Report = evaluation.Report
	if err != nil {
		return out, err
	}
	if err = src.Archive(s.root); err != nil {
		return out, err
	}
	var attachment any
	if rec != nil {
		attachment = rec
	}
	return out, s.repo.Commit(keyFor(id), src.Format, x, attachment, out.Report)
}
func (s *Service) recompute(x *engine.Facts) (*engine.Report, error) {
	evaluation, err := s.Evaluate(x)
	r := evaluation.Report
	if err != nil {
		return nil, err
	}
	return r, s.repo.Commit(keyFor(x.ID), x.Source, nil, nil, r)
}
func (s *Service) Rebuild(id string) (*engine.Report, error) {
	x, err := s.Facts(id)
	if err != nil {
		return nil, err
	}
	return s.recompute(x)
}
func (s *Service) Clip(id, point string, pad int64) (engine.Clip, error) {
	r, err := s.Report(id)
	if err != nil {
		return engine.Clip{}, err
	}
	c, err := r.Find(point)
	if err != nil {
		return engine.Clip{}, err
	}
	x, err := s.Facts(id)
	if err != nil {
		return engine.Clip{}, err
	}
	return x.Clip(c, pad)
}

func (s *Service) Export(id string, w io.Writer) error {
	x, e := s.Facts(id)
	if e != nil {
		return e
	}
	return exchange.Write(w, x, ingest.Version)
}
