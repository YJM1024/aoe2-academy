package academy

import (
	"go/parser"
	"go/token"
	"path/filepath"
	"slices"
	"strconv"
	"strings"
	"testing"
)

// Pin direct dependencies of production packages, independently of the
// integration tests (which intentionally exercise both sides of a boundary).
func TestPackageBoundaries(t *testing.T) {
	const root = "github.com/YJM1024/aoe2-academy/internal/"
	allowed := map[string][]string{
		"engine":         {},
		"lessons":        {},
		"prep":           {},
		"recording":      {},
		"exchange":       {"engine"},
		"playback":       {"github.com/parquet-go/parquet-go"},
		"sage":           {"engine", "github.com/parquet-go/parquet-go"},
		"ingest":         {"engine", "recording", "sage"},
		"store":          {"modernc.org/sqlite"},
		"academy":        {"engine", "exchange", "ingest", "playback", "recording", "store"},
		"viewer":         {"academy", "engine", "playback", "lessons", "prep"},
		"../cmd/server":  {"viewer"},
		"../cmd/academy": {"academy", "engine", "exchange"},
	}
	for pkg, edges := range allowed {
		files, err := filepath.Glob(filepath.Join("..", pkg, "*.go"))
		if err != nil || len(files) == 0 {
			t.Fatalf("%s: %v", pkg, err)
		}
		for _, file := range files {
			if strings.HasSuffix(file, "_test.go") {
				continue
			}
			f, err := parser.ParseFile(token.NewFileSet(), file, nil, parser.ImportsOnly)
			if err != nil {
				t.Fatal(err)
			}
			for _, spec := range f.Imports {
				path, err := strconv.Unquote(spec.Path.Value)
				if err != nil {
					t.Fatal(err)
				}
				first, _, _ := strings.Cut(path, "/")
				if (first == "net" && pkg != "viewer" && pkg != "../cmd/server") || (pkg != "store" && path == "database/sql") || (pkg == "engine" && (first == "os" || first == "io" && path == "io/fs")) {
					t.Errorf("%s: forbidden dependency on %s", file, path)
				}
				if strings.Contains(first, ".") && !slices.Contains(edges, strings.TrimPrefix(path, root)) {
					t.Errorf("%s: undeclared dependency on %s", file, path)
				}
			}
		}
	}
}
