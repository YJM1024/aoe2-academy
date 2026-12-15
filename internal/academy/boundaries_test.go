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
		"sage":           {"engine", "observation", "github.com/parquet-go/parquet-go"},
		"observation":    {"engine"},
		"capability":     {"observation", "recording"},
		"alignment":      {"engine", "sage", "github.com/parquet-go/parquet-go"},
		"replayport":     {"recording"},
		"jobs":           {},
		"access":         {},
		"compat":         {"recording", "capability"},
		"synctime":       {"sage", "github.com/parquet-go/parquet-go"},
		"statefeed":      {"sage", "playback", "observation", "github.com/parquet-go/parquet-go"},
		"replaypack":     {"sage", "statefeed", "observation", "playback"},
		"projection":     {"statefeed"},
		"playclock":      {"statefeed"},
		"intake":         {"compat", "synctime", "statefeed", "replaypack", "projection", "playclock", "golang.org/x/sys/unix", "access", "alignment", "capability", "ingest", "jobs", "observation", "recording", "replayport", "sage", "modernc.org/sqlite"},
		"../cmd/intake":  {"intake", "golang.org/x/sys/unix"},
		"ingest":         {"engine", "recording", "sage"},
		"store":          {"modernc.org/sqlite"},
		"academy":        {"engine", "exchange", "ingest", "playback", "recording", "store"},
		"viewer":         {"academy", "engine", "playback", "lessons", "prep"},
		"../cmd/server":  {"viewer"},
		"../cmd/academy": {"academy", "engine", "exchange"},
	}
	permits := func(pkg, path string) bool {
		first, _, _ := strings.Cut(path, "/")
		switch {
		case first == "net":
			// intake uses url.URL only to escape the local SQLite filename.
			return pkg == "viewer" || pkg == "../cmd/server" || (pkg == "intake" && path == "net/url")
		case path == "database/sql":
			return pkg == "store" || pkg == "access" || pkg == "jobs" || pkg == "intake"
		case pkg == "engine" && (first == "os" || path == "io/fs"):
			return false
		case strings.Contains(first, "."):
			return slices.Contains(allowed[pkg], strings.TrimPrefix(path, root))
		}
		return true
	}
	// Even an unchanged edge count must not allow a lower layer to select
	// its own caller, inject a provider or bypass the catalog and ACL.
	for _, bad := range [][2]string{
		{"recording", root + "intake"}, {"observation", root + "sage"},
		{"replayport", root + "alignment"}, {"capability", root + "replayport"},
		{"jobs", root + "access"}, {"access", root + "jobs"}, {"sage", "database/sql"},
		{"projection", root + "replaypack"}, {"playclock", root + "access"},
		{"compat", root + "replayport"}, {"statefeed", root + "intake"},
		{"replaypack", "database/sql"}, {"synctime", root + "projection"},
		{"../cmd/intake", root + "replaypack"}, {"intake", "net/http"}, {"../cmd/intake", root + "ingest"},
	} {
		if permits(bad[0], bad[1]) {
			t.Errorf("%s must not import %s", bad[0], bad[1])
		}
	}
	for pkg := range allowed {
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
				if !permits(pkg, path) {
					t.Errorf("%s: forbidden dependency on %s", file, path)
				}
			}
		}
	}
}
