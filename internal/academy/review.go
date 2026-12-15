package academy

import (
	"errors"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

// ReviewSession pins both the facts and the projection to one import revision.
// A subsequent parser upgrade cannot change an already selected review item.
type ReviewSession struct {
	Queue engine.ReviewQueue
	facts *engine.Facts
}

func (s *Service) ReviewQueue(id string, width int64, cache bool) (*ReviewSession, error) {
	if width < 100 || width > 60000 {
		return nil, errors.New("block size must be between 100 and 60000 game milliseconds")
	}
	k, err := s.resolve(id)
	if err != nil {
		return nil, err
	}
	r, err := s.report(k)
	if err != nil {
		return nil, err
	}
	x, err := s.facts(k)
	if err != nil {
		return nil, err
	}
	projection, err := s.studyProjection(k, r, x, width, cache)
	if err != nil {
		return nil, err
	}
	q, err := engine.BuildReviewQueue(x, r, projection.Behaviors, projection.Tactics)
	if err != nil {
		return nil, err
	}
	return &ReviewSession{q, x}, nil
}

func (s *ReviewSession) Clip(item string, pad int64) (engine.ReviewClip, error) {
	return s.Queue.Clip(s.facts, item, pad)
}
