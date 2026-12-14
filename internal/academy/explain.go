package academy

import (
	"crypto/sha256"
	"encoding/json"
	"errors"
	"fmt"

	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/store"
)

type Answer struct {
	Key                      string
	Cached                   bool
	InputBytes               int
	Attempts, SubmittedBytes int
	Result                   engine.Explanation
}

func (d *Service) Explain(id, mode, point, question string, budget int) (Answer, error) {
	return d.explain(id, mode, point, question, budget, func(c engine.Card) (engine.Explanation, error) {
		return engine.Mock(c), nil
	})
}

// A transient failure can be retried once, within the original byte budget.
// The transport is deliberately private until a real provider has its own
// validation policy, deadline and cache namespace.
var errTemporary = errors.New("temporary model failure")

type generator func(engine.Card) (engine.Explanation, error)

func (d *Service) explain(id, mode, point, question string, budget int, generate generator) (Answer, error) {
	k, e := d.resolve(id)
	if e != nil {
		return Answer{}, e
	}
	r, e := d.report(k)
	if e != nil {
		return Answer{}, e
	}
	card, e := r.Card(mode, point, question)
	if e != nil {
		return Answer{}, e
	}
	data, digest, e := encodeCard(k.Parser, card)
	if e != nil {
		return Answer{}, e
	}
	key := fmt.Sprintf("%x", digest)
	lock := &d.explanations[digest[0]%64]
	lock.Lock()
	defer lock.Unlock()
	out := Answer{Key: key, InputBytes: len(data)}
	result, e := d.repo.Cached(key)
	if e == nil {
		out.Cached = true
		if e = json.Unmarshal(result, &out.Result); e != nil {
			return out, e
		}
		return out, engine.Check(card, out.Result)
	}
	if !errors.Is(e, store.ErrMissing) {
		return out, e
	}
	for {
		if budget-out.SubmittedBytes < len(data) {
			return out, fmt.Errorf("card needs %d bytes, remaining budget %d", len(data), budget-out.SubmittedBytes)
		}
		// Do not share mutable slices with the answer validator or a retry.
		var request engine.Card
		if e = json.Unmarshal(data, &request); e != nil {
			return out, e
		}
		out.Attempts++
		out.SubmittedBytes += len(data)
		answer, err := generate(request)
		if errors.Is(err, errTemporary) && out.Attempts < 2 {
			continue
		}
		if err != nil {
			return out, err
		}
		out.Result = answer
		break
	}
	if e = engine.Check(card, out.Result); e != nil {
		out.Result = engine.Explanation{}
		return out, e
	}
	result, e = json.Marshal(out.Result)
	if e != nil {
		return out, e
	}
	return out, d.repo.SaveAnswer(k, key, mode, point, data, result)
}

func encodeCard(parser string, card engine.Card) ([]byte, [32]byte, error) {
	data, err := json.Marshal(card)
	if err != nil {
		return nil, [32]byte{}, err
	}
	digest := sha256.Sum256(append([]byte(parser+"/local-mock-v1/"), data...))
	return data, digest, nil
}
