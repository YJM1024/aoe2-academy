package academy

import (
	"cmp"
	"errors"
	"fmt"
	"slices"

	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/store"
)

// A study is a disposable projection. Neither a simulated review nor a block
// layout can change facts/1, a recording, or a published observation report.
type Study struct {
	Version, Match string
	BlockMS        int64
	Blocks         []engine.TimeBlock
	Behaviors      engine.BehaviorSet
	Features       engine.FeatureSet
	Tactics        engine.Hierarchy
}

func BuildStudy(x *engine.Facts, r *engine.Report, width int64) (*Study, error) {
	x, err := x.Ordered()
	if err != nil {
		return nil, err
	}
	if _, err = engine.Verify(x, r); err != nil {
		return nil, err
	}
	out := &Study{Version: engine.StudyVersion, Match: x.ID, BlockMS: width}
	out.Blocks, err = engine.BuildBlocks(x, width)
	if err != nil {
		return nil, err
	}
	if err = engine.VerifyBlocks(x, out.Blocks, width); err != nil {
		return nil, err
	}
	out.Behaviors, err = engine.DeriveBehaviors(x)
	if err != nil {
		return nil, err
	}
	out.Features, err = engine.ExtractFeatures(x, r)
	if err != nil {
		return nil, err
	}
	out.Tactics, err = engine.MockHierarchy(r, out.Behaviors)
	if err != nil {
		return nil, err
	}
	return out, nil
}

func (s *Service) Study(id string, width int64, cache bool) (*Study, error) {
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
	return s.studyProjection(k, r, nil, width, cache)
}

// All consumers use the same resolved parser and rules. A cache hit for a
// normal Study request need not deserialize the original facts.
func (s *Service) studyProjection(k store.Key, r *engine.Report, x *engine.Facts, width int64, cache bool) (*Study, error) {
	id := k.ID
	key := fmt.Sprintf("%s/%s/%d", k.Parser, k.Rules, width)
	if cache {
		var hit Study
		err := s.repo.Part(id, "study", engine.StudyVersion, key, &hit)
		if err == nil {
			if hit.Match != id || hit.BlockMS != width || hit.Version != engine.StudyVersion {
				return nil, errors.New("study cache mismatch")
			}
			if err = engine.VerifyHierarchy(r, hit.Behaviors, hit.Tactics); err != nil {
				return nil, err
			}
			return &hit, nil
		}
		if !errors.Is(err, store.ErrMissing) {
			return nil, err
		}
	}
	if x == nil {
		var err error
		x, err = s.facts(k)
		if err != nil {
			return nil, err
		}
	}
	out, err := BuildStudy(x, r, width)
	if err != nil {
		return nil, err
	}
	if cache {
		err = s.repo.PutPart(id, "study", engine.StudyVersion, key, out)
	}
	return out, err
}

// A coarse grouping proposes comparable examples; agreement on these columns
// never reuses an explanation or assigns tactical intent.
type Group struct {
	Pattern                     string
	DurationBin                 int64
	Actions, Instances, Matches int
	Examples                    []ExampleRef
}
type ExampleRef struct{ Match, PatternID string }

func (s *Service) Cohort(binMS int64) ([]Group, error) {
	if binMS <= 0 {
		return nil, errors.New("positive duration bin required")
	}
	matches, err := s.List()
	if err != nil {
		return nil, err
	}
	type groupKey struct {
		kind string
		bin  int64
		n    int
	}
	groups := map[groupKey]*Group{}
	for _, m := range matches {
		study, err := s.Study(m.ID, 10000, true)
		if err != nil {
			return nil, err
		}
		seen := map[groupKey]bool{}
		for _, p := range study.Behaviors.Patterns {
			k := groupKey{p.Kind, (p.End - p.Start) / binMS, len(p.ActionIDs)}
			g := groups[k]
			if g == nil {
				g = &Group{Pattern: k.kind, DurationBin: k.bin, Actions: k.n}
				groups[k] = g
			}
			g.Instances++
			if seen[k] {
				continue
			}
			g.Matches++
			seen[k] = true
			g.Examples = append(g.Examples, ExampleRef{m.ID, p.ID})
		}
	}
	out := []Group{}
	for _, g := range groups {
		out = append(out, *g)
	}
	slices.SortFunc(out, func(a, b Group) int {
		return cmp.Or(cmp.Compare(b.Matches, a.Matches), cmp.Compare(a.Pattern, b.Pattern), cmp.Compare(a.DurationBin, b.DurationBin), cmp.Compare(a.Actions, b.Actions))
	})
	return out, nil
}
