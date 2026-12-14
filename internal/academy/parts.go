package academy

import (
	"errors"

	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/store"
)

type Decision struct {
	engine.Dependency
	Reused bool
}
type partCache struct {
	repo      *store.DB
	decisions []Decision
}

func (c *partCache) Lookup(d engine.Dependency) (*engine.Part, error) {
	var part engine.Part
	err := c.repo.Part(d.Match, d.Scope, d.Version, d.Digest, &part)
	c.decisions = append(c.decisions, Decision{d, err == nil})
	if errors.Is(err, store.ErrMissing) {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	return &part, nil
}
func (c *partCache) Save(d engine.Dependency, p *engine.Part) error {
	return c.repo.PutPart(d.Match, d.Scope, d.Version, d.Digest, p)
}

type Revision struct {
	Dependencies []Decision
	Report       *engine.Report
}

// Evaluate reuses matching scopes. An alternative projection is never
// published as the original match or allowed to replace its observations.
func (s *Service) Evaluate(x *engine.Facts) (Revision, error) {
	c := &partCache{repo: s.repo}
	r, err := engine.AnalyzeCached(x, c)
	return Revision{c.decisions, r}, err
}
