// Package architecture checks the design inventory, not implementation quality.
package architecture

import (
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"testing"
)

func read(t *testing.T, path string) string {
	t.Helper()
	b, err := os.ReadFile(path)
	if err != nil {
		t.Fatal(err)
	}
	return string(b)
}

func TestInventory(t *testing.T) {
	coverage := read(t, "coverage.md")
	for _, item := range []struct {
		file, prefix string
		start, n     int
	}{
		{"match.md", "| M%d ", 0, 7}, {"tactics.md", "### L%d", 0, 8}, {"knowledge.md", "| K%d ", 0, 8},
		{"knowledge.md", "| [P%02d ", 1, 19}, {"match.md", "| `metric.M%02d`", 1, 16},
		{"coverage.md", "| C%02d ", 1, 24}, {"coverage.md", "| M%d |", 0, 7}, {"coverage.md", "| L%d |", 0, 8}, {"coverage.md", "| K%d |", 0, 8},
	} {
		doc := read(t, item.file)
		for i := item.start; i < item.start+item.n; i++ {
			marker := "\n" + fmt.Sprintf(item.prefix, i)
			if strings.Count(doc, marker) != 1 {
				t.Errorf("%s expected one %s", item.file, marker)
			}
		}
	}
	for _, line := range strings.Split(coverage, "\n") {
		if strings.HasPrefix(line, "| C0") || strings.HasPrefix(line, "| C1") || strings.HasPrefix(line, "| C2") {
			fields := strings.Split(line, "|")
			if len(fields) != 6 {
				t.Fatal(line)
			}
			for _, v := range fields[1:5] {
				if strings.TrimSpace(v) == "" {
					t.Fatal(line)
				}
			}
		}
	}
	files, err := filepath.Glob("*.md")
	if err != nil {
		t.Fatal(err)
	}
	for _, f := range files {
		for _, link := range regexp.MustCompile(`\]\(([^)]+)\)`).FindAllStringSubmatch(read(t, f), -1) {
			path, anchor, _ := strings.Cut(link[1], "#")
			if strings.Contains(path, "://") {
				continue
			}
			if path == "" {
				path = f
			}
			if _, e := os.Stat(path); e != nil {
				t.Errorf("%s: %s", f, e)
				continue
			}
			if anchor != "" && !strings.Contains(read(t, path), `id="`+anchor+`"`) {
				t.Errorf("%s missing %s", f, link[1])
			}
		}
	}
}

func TestBidirectionalProductMapping(t *testing.T) {
	plan := read(t, "../../BUILD-PLAN.md")
	id := regexp.MustCompile(`<a id="ref-([A-Z][0-9]+)">`)
	dep := regexp.MustCompile(`\(#ref-([A-Z][0-9]+)\)`)
	edges := map[string]map[string]bool{}
	products, count := 0, 0
	for _, line := range strings.Split(plan, "\n") {
		m := id.FindStringSubmatch(line)
		if m == nil {
			continue
		}
		k := m[1]
		if edges[k] != nil {
			t.Fatal("duplicate", k)
		}
		edges[k] = map[string]bool{}
		if k[0] == 'F' {
			products++
		}
		for _, d := range dep.FindAllStringSubmatch(line, -1) {
			if d[1][0] == k[0] || edges[k][d[1]] {
				t.Fatal("bad edge", k, d[1])
			}
			edges[k][d[1]] = true
			if k[0] == 'F' {
				count++
			}
		}
		if len(edges[k]) == 0 {
			t.Error("orphan", k)
		}
	}
	if products != 80 || len(edges)-products != 73 || count != 223 {
		t.Errorf("review inventory: %d products %d capabilities %d links", products, len(edges)-products, count)
	}
	for k, refs := range edges {
		for ref := range refs {
			if !edges[ref][k] {
				t.Errorf("%s missing reverse link to %s", ref, k)
			}
		}
	}
}
