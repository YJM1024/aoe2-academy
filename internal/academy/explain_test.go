package academy

import (
	"sync"
	"sync/atomic"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

func TestModelGuardrails(t *testing.T) {
	s, err := Open(t.TempDir())
	if err != nil {
		t.Fatal(err)
	}
	defer s.Close()
	x := exampleFacts()
	r, err := engine.Analyze(x)
	if err != nil {
		t.Fatal(err)
	}
	if err = s.repo.Commit(keyFor(x.ID), x.Source, x, nil, r); err != nil {
		t.Fatal(err)
	}
	ask := func(budget int, g generator) (Answer, error) {
		return s.explain(x.ID, "point", r.Candidates[0].ID, "", budget, g)
	}
	fail := func(c engine.Card) (engine.Explanation, error) { return engine.Explanation{}, errTemporary }
	a, err := ask(1<<20, fail)
	if err == nil || a.Attempts != 2 || a.SubmittedBytes != 2*a.InputBytes {
		t.Fatal("unbounded retries", a, err)
	}
	n := a.InputBytes
	a, err = ask(n, fail)
	if err == nil || a.Attempts != 1 || a.SubmittedBytes != n {
		t.Fatal("budget ignored", a, err)
	}
	a, err = ask(n, func(c engine.Card) (engine.Explanation, error) {
		c.Claims[0].Refs[0].Row++
		return engine.Mock(c), nil
	})
	if err == nil || a.Attempts != 1 || len(a.Result.Claims) != 0 {
		t.Fatal("unsupported citation escaped", err)
	}
	calls := 0
	a, err = ask(2*n, func(c engine.Card) (engine.Explanation, error) {
		calls++
		if calls == 1 {
			c.Claims[0].Text = "changed"
			return fail(c)
		}
		return engine.Mock(c), nil
	})
	if err != nil || a.Cached || a.Attempts != 2 || calls != 2 {
		t.Fatal("failed retry or poisoned cache", a, err)
	}
	a, err = ask(0, fail)
	if err != nil || !a.Cached || a.Attempts != 0 || a.SubmittedBytes != 0 {
		t.Fatal("hit should cost zero", err)
	}
	var wg sync.WaitGroup
	var submitted atomic.Int32
	for range 8 {
		wg.Go(func() {
			_, err := s.explain(x.ID, "overview", "", "", 1<<20, func(c engine.Card) (engine.Explanation, error) {
				submitted.Add(1)
				return engine.Mock(c), nil
			})
			if err != nil {
				t.Error(err)
			}
		})
	}
	wg.Wait()
	if submitted.Load() != 1 {
		t.Errorf("%d concurrent submissions", submitted.Load())
	}
}
