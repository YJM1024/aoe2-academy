package architecture

import (
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"math"
	"strings"
	"testing"
)

// These types describe the synthetic worked example only. They do not extend facts/1.
type sampleRef struct {
	Kind, ID, Revision string
}

type sampleScope struct {
	Match       string `json:"match_id"`
	Source      string `json:"source_kind"`
	Digest      string `json:"source_sha256"`
	Build       string
	Ruleset     sampleRef
	Perspective string
	Cutoff      int64 `json:"cutoff_ms"`
}

type distanceExample struct {
	Schema, Status, Method, Unit string
	Scope                        sampleScope
	Feature, Subject             sampleRef
	At                           int64 `json:"at_ms"`
	Refs                         []sampleRef
	Rows                         []int
	Value                        float64
	Display                      struct {
		Layer, Priority string
		Precision       int
	}
}

func TestScopedFeatureExample(t *testing.T) {
	doc := read(t, "contracts.md")
	block := func(language string) string {
		t.Helper()
		_, rest, found := strings.Cut(doc, "```"+language+"\n")
		body, _, closed := strings.Cut(rest, "```")
		if !found || !closed {
			t.Fatalf("missing %s example", language)
		}
		return body
	}
	source := block("jsonl")
	lines := strings.Split(strings.TrimSuffix(source, "\n"), "\n")
	if len(lines) != 3 {
		t.Fatal("expected a manifest and two positions")
	}
	var manifest struct {
		sampleScope
		Unit string
	}
	if err := json.Unmarshal([]byte(lines[0]), &manifest); err != nil {
		t.Fatal(err)
	}
	want := manifest.sampleScope
	if want.Match == "" || want.Build == "" || want.Ruleset != (sampleRef{"ruleset", "grid", "1"}) || want.Perspective != "spectator" || manifest.Unit != "tile" {
		t.Fatal("incomplete synthetic manifest")
	}
	want.Digest = fmt.Sprintf("%x", sha256.Sum256([]byte(source)))
	want.Source = "synthetic"

	var points [2]struct {
		Ref   sampleRef
		At    int64 `json:"at_ms"`
		Known int64 `json:"known_ms"`
		X, Y  float64
	}
	for i := range points {
		if err := json.Unmarshal([]byte(lines[i+1]), &points[i]); err != nil {
			t.Fatal(err)
		}
		p := points[i]
		if p.Ref.Kind != []string{"site", "town_center"}[i] || p.Ref.ID == "" || p.Ref.Revision == "" || p.At != 200 || p.Known != 200 {
			t.Fatalf("invalid observation on row %d", i+2)
		}
	}
	valid := func(v distanceExample) bool {
		identity := v.Scope
		identity.Cutoff = 0 // Check the decision clock against both observations below.
		if identity != want || v.Schema != "feature-example/1" || v.Status != "observed" || v.Method != "euclidean_center_v1" ||
			v.Feature != (sampleRef{"feature", "match.distance_to_selected_tc", "1"}) || v.Subject != points[0].Ref ||
			v.Unit != manifest.Unit || len(v.Refs) != 2 || len(v.Rows) != 2 {
			return false
		}
		for i, p := range points {
			if v.Rows[i] != i+2 || v.Refs[i] != p.Ref || v.At != p.At || p.Known > v.Scope.Cutoff {
				return false
			}
		}
		return v.Value == 5 && v.Value == math.Hypot(points[1].X-points[0].X, points[1].Y-points[0].Y)
	}
	original := block("json")
	parse := func(s string) (distanceExample, error) {
		var v distanceExample
		decoder := json.NewDecoder(strings.NewReader(s))
		decoder.DisallowUnknownFields()
		err := decoder.Decode(&v)
		return v, err
	}
	decode := func() distanceExample {
		t.Helper()
		v, err := parse(original)
		if err != nil {
			t.Fatal(err)
		}
		return v
	}
	if v := decode(); !valid(v) || v.Scope.Cutoff != 200 || v.Display.Layer != "ruler" || v.Display.Priority != "P2" || v.Display.Precision != 1 {
		t.Fatal("cannot reproduce the documented projection from its source")
	}
	t.Run("inner reference overrides match", func(t *testing.T) {
		mixed := strings.Replace(original, `"id":"example-tc"`, `"id":"example-tc","match_id":"synthetic-2"`, 1)
		if _, err := parse(mixed); err == nil {
			t.Fatal("accepted cross-match reference")
		}
	})
	for name, alter := range map[string]func(*distanceExample){
		"other match, same IDs": func(v *distanceExample) { v.Scope.Match = "synthetic-2" },
		"other source":          func(v *distanceExample) { v.Scope.Digest = strings.Repeat("0", 64) },
		"missing build":         func(v *distanceExample) { v.Scope.Build = "" },
		"other ruleset":         func(v *distanceExample) { v.Scope.Ruleset.Revision = "2" },
		"other view":            func(v *distanceExample) { v.Scope.Perspective = "player" },
		"future evidence":       func(v *distanceExample) { v.Scope.Cutoff = 199 },
		"untyped ref":           func(v *distanceExample) { v.Refs[1].Kind = "" },
		"other revision":        func(v *distanceExample) { v.Refs[0].Revision = "2" },
		"wrong row":             func(v *distanceExample) { v.Rows[1] = 2 },
		"wrong value":           func(v *distanceExample) { v.Value++ },
	} {
		t.Run(name, func(t *testing.T) {
			bad := decode()
			alter(&bad)
			if valid(bad) || !valid(decode()) {
				t.Fatal("invalid projection accepted or original lost")
			}
		})
	}
}
