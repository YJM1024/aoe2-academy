// Package architecture checks the design inventory, not implementation quality.
package architecture

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"slices"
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

func tableRows(t *testing.T, doc, pattern string, columns int) [][]string {
	t.Helper()
	row := regexp.MustCompile("^\\| " + pattern)
	var rows [][]string
	for _, line := range strings.Split(doc, "\n") {
		if !row.MatchString(line) {
			continue
		}
		fields := strings.Split(strings.TrimSuffix(strings.TrimPrefix(line, "|"), "|"), "|")
		if len(fields) != columns {
			t.Fatalf("want %d columns: %s", columns, line)
		}
		for i := range fields {
			fields[i] = strings.TrimSpace(fields[i])
			if fields[i] == "" {
				t.Fatalf("empty column %d: %s", i+1, line)
			}
		}
		rows = append(rows, fields)
	}
	return rows
}

func TestDomainMap(t *testing.T) {
	doc := read(t, "des-01-02.md")
	modules := tableRows(t, doc, `[^|]+，F\d{2}–\d{2} [|]`, 4)
	if len(modules) != 4 || !strings.Contains(doc, "共享领域覆盖 F74–80") {
		t.Fatal("review four module boundaries and shared responsibilities")
	}
	owners := map[string]string{}
	for _, row := range modules {
		module, span, _ := strings.Cut(row[0], "，")
		var first, last int
		if _, err := fmt.Sscanf(span, "F%d–%d", &first, &last); err != nil || first < 1 || first > last || last > 73 {
			t.Fatal("bad module span", row[0])
		}
		for i := first; i <= last; i++ {
			id := fmt.Sprintf("product.F%02d", i)
			if owners[id] != "" {
				t.Fatal("conflicting owners", id)
			}
			owners[id] = module
		}
	}
	for i := 74; i <= 80; i++ {
		owners[fmt.Sprintf("product.F%02d", i)] = "跨模块"
	}
	for _, row := range readPlanCSV(t, "../imperial-code/trace/baseline.csv")[1:] {
		if strings.HasPrefix(row[0], "product.") && owners[row[0]] != row[1] {
			t.Fatal("wrong domain", row[0], owners[row[0]], row[1])
		}
	}
}

func TestInventory(t *testing.T) {
	coverage := read(t, "coverage.md")
	scope := loadScope(t)
	if err := scope.check(readPlanCSV(t, "assignments.csv")); err != nil {
		t.Fatal(err)
	}
	for _, item := range []struct {
		file, prefix string
		start, n     int
	}{
		{"tactics.md", "### L%d", 0, 8},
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
	layers, sources, found := strings.Cut(read(t, "match.md"), "### 每层怎样回到来源")
	if !found {
		t.Fatal("missing source index")
	}
	for _, part := range []struct {
		text, prefix  string
		rows, columns int
	}{
		{layers, "M", 7, 4}, {sources, "M", 7, 3},
		{read(t, "tactics.md"), "L", 8, 3}, {read(t, "knowledge.md"), "K", 8, 5},
	} {
		rows := tableRows(t, part.text, part.prefix+`[0-9]+ `, part.columns)
		if len(rows) != part.rows {
			t.Fatal("incomplete layer table", part.prefix)
		}
		for i, row := range rows {
			id, _, _ := strings.Cut(row[0], " ")
			if id != fmt.Sprintf("%s%d", part.prefix, i) {
				t.Fatal("unexpected or duplicate layer", id)
			}
		}
	}
	integration := map[string]bool{}
	for _, m := range []struct {
		section       string
		rows, columns int
	}{{"A", 24, 7}, {"B", 23, 5}, {"C", 6, 4}, {"D", 7, 5}, {"E", 10, 4}} {
		_, body, found := strings.Cut(coverage, "\n## "+m.section+"　")
		body, _, _ = strings.Cut(body, "\n## ")
		rows := tableRows(t, body, "", m.columns)
		if !found || len(rows) != m.rows+1 {
			t.Fatalf("review coverage matrix %s: expected %d data rows and header", m.section, m.rows)
		}
		seen := map[string]bool{}
		last := 0
		for _, row := range rows[1:] {
			if seen[row[0]] {
				t.Fatal("duplicate row", row[0])
			}
			seen[row[0]] = true
			if m.section >= "C" {
				// Each sample family, lifecycle and product group must lead to
				// an actual assigned AC. Bare titles cannot stand in for a test.
				for _, ref := range strings.Fields(row[len(row)-1]) {
					if _, ok := scope[ref]; !ok {
						t.Fatal("unknown coverage target", m.section, row[0], ref)
					}
				}
			}
			if m.section == "E" {
				var start, end int
				if _, err := fmt.Sscanf(row[0], "F%d–F%d", &start, &end); err != nil || start != last+1 || end < start {
					t.Fatal("missing or overlapping product range", row[0])
				}
				last = end
				for _, ref := range strings.Fields(row[len(row)-1]) {
					if !strings.HasPrefix(ref, "tech.") {
						integration[ref] = true
						continue
					}
					linked := false
					for i := start; i <= end; i++ {
						if slices.Contains(scope[fmt.Sprintf("product.F%02d", i)], ref) {
							linked = true
						}
					}
					if !linked {
						t.Fatal("technology outside product group", row[0], ref)
					}
				}
			}
		}
		if m.section == "E" && last != 80 {
			t.Fatal("expected coverage through F80")
		}
	}
	for id := range scope {
		if (strings.HasPrefix(id, "release.") || strings.HasPrefix(id, "SUP-")) && !integration[id] {
			t.Fatal("missing integration entry in E", id)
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

// Check the links between K entry points, the source tables and the offline
// handbook. build_knowledge_atlas.py separately checks graph depth and cycles.
func TestKnowledgeTrace(t *testing.T) {
	var atlas struct {
		Towers map[string]struct {
			Title, Document string
			Nodes           []string
		}
		Nodes map[string]struct {
			Name, Tower, Output, Check, Extra string
			Dimensions, Inputs                []string
		}
		UsedBy map[string][]string `json:"used_by"`
	}
	if err := json.Unmarshal([]byte(read(t, "../../research/knowledge_atlas.json")), &atlas); err != nil {
		t.Fatal(err)
	}
	if len(atlas.Towers) != 43 || len(atlas.Nodes) != 182 || len(atlas.UsedBy) != 182 {
		t.Fatal("review the 19 P types, 24 X questions and their node inventories")
	}
	entry := tableRows(t, read(t, "knowledge.md"), `\[P[0-9]{2} `, 4)
	if len(entry) != 19 {
		t.Fatal("expected 19 knowledge entry points")
	}
	validK := regexp.MustCompile(`^K[0-7](、K[0-7])*$`)
	example := regexp.MustCompile(`\[(P\d{2}\.\d+) → (X\d{2}\.[a-z])\]\(\.\./\.\./KNOWLEDGE-COMBINATIONS\.md#(x\d{2})\)`)
	linked := map[string]bool{}
	for i, row := range entry {
		id := fmt.Sprintf("P%02d", i+1)
		tower := atlas.Towers[id]
		link := fmt.Sprintf("[%s %s](../../%s#%s)", id, tower.Title, tower.Document, strings.ToLower(id))
		if row[0] != link || !validK.MatchString(row[1]) || strings.Count(row[2], "→")+1 != len(tower.Nodes) {
			t.Fatalf("%s: check K entries, source link or local layer count", id)
		}
		refs := example.FindAllStringSubmatch(row[3], -1)
		if len(refs) == 0 {
			t.Fatal("missing local-to-composite example", id)
		}
		for _, ref := range refs {
			child, parent := atlas.Nodes[ref[1]], atlas.Nodes[ref[2]]
			if child.Tower != id || !slices.Contains(parent.Inputs, ref[1]) ||
				strings.ToLower(parent.Tower) != ref[3] || linked[parent.Tower] {
				t.Fatalf("%s: invalid or repeated composite example %s", id, ref[0])
			}
			linked[parent.Tower] = true
		}
	}
	if len(linked) != 24 {
		t.Fatalf("expected an example for each X tower, got %d", len(linked))
	}
	members, reverse := map[string][]string{}, map[string][]string{}
	seen := map[string]bool{}
	pInputs, xInputs := 0, 0
	for _, source := range []struct {
		path, prefix           string
		towers, nodes, columns int
	}{
		{"KNOWLEDGE-LAYERS.md", "P", 19, 99, 5},
		{"KNOWLEDGE-COMBINATIONS.md", "X", 24, 83, 6},
	} {
		doc := read(t, "../../"+source.path)
		rows := tableRows(t, doc, source.prefix+`[0-9]{2}\.`, source.columns)
		if len(rows) != source.nodes {
			t.Fatalf("%s: expected %d rows", source.path, source.nodes)
		}
		for _, row := range rows {
			id, name, _ := strings.Cut(row[0], " ")
			tower, _, _ := strings.Cut(id, ".")
			node, ok := atlas.Nodes[id]
			if !ok || seen[id] || node.Tower != tower || node.Name != name || node.Check != row[len(row)-1] {
				t.Fatalf("%s: stale or duplicate node or acceptance condition", id)
			}
			seen[id] = true
			members[tower] = append(members[tower], id)
			if source.prefix == "P" {
				if row[1] != node.Output || row[2] != strings.Join(node.Dimensions, "、") || row[3] != node.Extra || len(node.Inputs) != 0 {
					t.Fatal("local definition differs from handbook", id)
				}
				continue
			}
			if row[2] != strings.Join(node.Inputs, "、") || row[3] != strings.Join(node.Dimensions, "、") || row[4] != node.Output || len(node.Inputs) < 2 {
				t.Fatal("combined definition differs from handbook", id)
			}
			for _, dep := range node.Inputs {
				if _, ok := atlas.Nodes[dep]; !ok || slices.Contains(reverse[dep], id) {
					t.Fatal("missing or duplicate input", id, dep)
				}
				reverse[dep] = append(reverse[dep], id)
				if strings.HasPrefix(dep, "P") {
					pInputs++
				} else {
					xInputs++
				}
			}
		}
		for i := 1; i <= source.towers; i++ {
			id := fmt.Sprintf("%s%02d", source.prefix, i)
			tower := atlas.Towers[id]
			heading := fmt.Sprintf("<a id=\"%s\"></a>\n## %s　%s\n", strings.ToLower(id), id, tower.Title)
			if tower.Document != source.path || strings.Count(doc, heading) != 1 || len(members[id]) == 0 || !slices.Equal(members[id], tower.Nodes) {
				t.Fatal("inconsistent source anchor or membership", id)
			}
		}
	}
	usedLayers := 0
	usedTypes := map[string]bool{}
	for id, node := range atlas.Nodes {
		if consumers, ok := atlas.UsedBy[id]; !ok || !slices.Equal(reverse[id], consumers) {
			t.Fatal("stale reverse references", id)
		}
		if strings.HasPrefix(id, "P") && len(reverse[id]) > 0 {
			usedLayers++
			usedTypes[node.Tower] = true
		}
	}
	if usedLayers != 87 || len(usedTypes) != 19 || pInputs != 146 || xInputs != 84 {
		t.Fatalf("review coverage: %d layers, %d types, %d P and %d X inputs", usedLayers, len(usedTypes), pInputs, xInputs)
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
	scope := loadScope(t)
	for k, refs := range edges {
		if k[0] == 'F' {
			fromCSV := scope["product."+k]
			if len(fromCSV) != len(refs) {
				t.Fatal("dependency count differs from frozen links.csv", k)
			}
			for _, dep := range fromCSV {
				if !refs[strings.TrimPrefix(dep, "tech.")] {
					t.Fatalf("frozen edge %s -> %s differs from BUILD-PLAN", k, dep)
				}
			}
		}
		for ref := range refs {
			if !edges[ref][k] {
				t.Errorf("%s missing reverse link to %s", ref, k)
			}
		}
	}
}
