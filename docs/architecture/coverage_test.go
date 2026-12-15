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
	for _, m := range []struct {
		section       string
		rows, columns int
	}{{"A", 24, 7}, {"B", 23, 5}, {"C", 6, 3}, {"D", 7, 4}, {"E", 10, 3}} {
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
			if m.section == "E" {
				var start, end int
				if _, err := fmt.Sscanf(row[0], "F%d–F%d", &start, &end); err != nil || start != last+1 || end < start {
					t.Fatal("missing or overlapping product range", row[0])
				}
				last = end
			}
		}
		if m.section == "E" && last != 80 {
			t.Fatal("expected coverage through F80")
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
	for i, row := range entry {
		id := fmt.Sprintf("P%02d", i+1)
		tower := atlas.Towers[id]
		link := fmt.Sprintf("[%s %s](../../%s#%s)", id, tower.Title, tower.Document, strings.ToLower(id))
		if row[0] != link || !validK.MatchString(row[1]) || strings.Count(row[2], "→")+1 != len(tower.Nodes) {
			t.Fatalf("%s: check K entries, source link or local layer count", id)
		}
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
	for k, refs := range edges {
		for ref := range refs {
			if !edges[ref][k] {
				t.Errorf("%s missing reverse link to %s", ref, k)
			}
		}
	}
}
