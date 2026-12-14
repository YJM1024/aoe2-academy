package academy

import (
	"os"
	"reflect"
	"strings"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

func TestStudyFromFacts(t *testing.T) {
	s, err := Open(t.TempDir())
	if err != nil {
		t.Fatal(err)
	}
	defer s.Close()
	for _, prefix := range []string{"1", "2"} {
		x := exampleFacts()
		x.ID = strings.Repeat(prefix, 64)
		x.Tracks["commands"] = 3
		for i := 1; i <= 3; i++ {
			x.Events = append(x.Events, engine.Event{Source: "commands", Kind: "queue", At: int64(i * 100), Row: i, Side: 1})
		}
		r, err := engine.Analyze(x)
		if err != nil {
			t.Fatal(err)
		}
		if err = s.repo.Commit(keyFor(x.ID), x.Source, x, nil, r); err != nil {
			t.Fatal(err)
		}
		a, err := s.Study(x.ID, 10000, true)
		if err != nil {
			t.Fatal(err)
		}
		hit, err := s.Study(x.ID, 10000, true)
		if err != nil || !reflect.DeepEqual(hit, a) {
			t.Fatal("cache", err)
		}
		c, err := s.Study(x.ID, 100, false)
		if err != nil || len(c.Blocks) <= len(a.Blocks) || !reflect.DeepEqual(c.Tactics, a.Tactics) || !reflect.DeepEqual(c.Features, a.Features) {
			t.Fatal("width affected result", err)
		}
		if _, err = s.Study(x.ID, 0, true); err == nil {
			t.Fatal("accepted bad width")
		}
	}
	groups, err := s.Cohort(5000)
	if err != nil {
		t.Fatal(err)
	}
	for _, g := range groups {
		if g.Pattern == "repeat_queue" && g.Matches == 2 && len(g.Examples) == 2 && g.Instances == 2 {
			return
		}
	}
	t.Fatal(groups)
}

func TestStudyCorpus(t *testing.T) {
	path := os.Getenv("ACADEMY_STUDY_STORE")
	if path == "" {
		t.Skip("requires imported corpus")
	}
	s, err := Open(path)
	if err != nil {
		t.Fatal(err)
	}
	defer s.Close()
	matches, err := s.List()
	if err != nil || len(matches) == 0 {
		t.Fatal("empty corpus", err)
	}
	for _, m := range matches {
		a, err := s.Study(m.ID, 10000, false)
		if err != nil {
			t.Fatal(err)
		}
		b, err := s.Study(m.ID, 20000, false)
		if err != nil {
			t.Fatal(err)
		}
		if !reflect.DeepEqual(a.Behaviors, b.Behaviors) || !reflect.DeepEqual(a.Features, b.Features) || !reflect.DeepEqual(a.Tactics, b.Tactics) {
			t.Fatal(m.ID, "block-dependent")
		}
		t.Log(m.ID[:8], a.Tactics.Counts)
	}
}
