package academy

import (
	"bytes"
	"encoding/json"
	"os"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/exchange"
	"github.com/YJM1024/aoe2-academy/internal/store"
)

// A previously generated store is an independent regression baseline.
func TestExistingStoreParity(t *testing.T) {
	dir := os.Getenv("ACADEMY_BASELINE")
	if dir == "" {
		t.Skip("set ACADEMY_BASELINE to a v4 corpus store")
	}
	service, e := Open(dir)
	if e != nil {
		t.Fatal(e)
	}
	defer service.Close()
	parser := os.Getenv("ACADEMY_BASELINE_PARSER")
	var matches []Match
	if parser == "" {
		matches, e = service.List()
	} else {
		matches, e = service.repo.List(parser)
	}
	if e != nil || len(matches) == 0 {
		t.Fatal("empty baseline", e)
	}
	for _, m := range matches {
		t.Run(m.ID[:12], func(t *testing.T) {
			k := store.Key{ID: m.ID, Parser: parser, Rules: engine.Rules}
			if parser == "" {
				var err error
				k, err = service.resolve(m.ID)
				if err != nil {
					t.Fatal(err)
				}
			}
			var prior engine.Report
			if e := service.repo.Report(k, &prior); e != nil {
				t.Fatal(e)
			}
			var original engine.Facts
			if e := service.repo.Facts(k, &original); e != nil {
				t.Fatal(e)
			}
			var buf bytes.Buffer
			if e := exchange.Write(&buf, &original, k.Parser); e != nil {
				t.Fatal(e)
			}
			size := buf.Len()
			facts, e := exchange.Read(&buf)
			if e != nil {
				t.Fatal(e)
			}
			replay, e := engine.Analyze(facts)
			if e != nil {
				t.Fatal(e)
			}
			a, e := json.Marshal(prior)
			if e != nil {
				t.Fatal(e)
			}
			b, e := json.Marshal(replay)
			if e != nil {
				t.Fatal(e)
			}
			if !bytes.Equal(a, b) {
				t.Fatal("standalone analysis differs from baseline")
			}
			t.Logf("wire=%d, candidates=%d, observations=%d", size, len(replay.Candidates), replay.Summary.Audit.Observations)
		})
	}
}
