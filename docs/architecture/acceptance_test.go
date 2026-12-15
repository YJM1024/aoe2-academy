package architecture

import (
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"testing"
)

// This is an inventory of historical implementations. There is no trusted
// product sign-off source for V0.1. A link cannot promote a row to accepted.
func TestDeliveryLedger(t *testing.T) {
	plan := map[string]string{}
	id := regexp.MustCompile(`<a id="ref-([A-Z][0-9]+)"></a>`)
	for _, line := range strings.Split(read(t, "../../BUILD-PLAN.md"), "\n") {
		if match := id.FindStringSubmatch(line); match != nil {
			fields := strings.Split(id.ReplaceAllString(line, ""), "|")
			plan[match[1]] = strings.Join(fields[1:5], "|")
		}
	}
	file := read(t, "acceptance.md")
	links := regexp.MustCompile(`\]\(([^)]+)\)`)
	row := regexp.MustCompile(`^\| ([A-Z][0-9]+) \|`)
	totals := map[bool]map[string]int{true: {}, false: {}}
	missing, extra := 0, 0
	for _, line := range strings.Split(file, "\n") {
		match := row.FindStringSubmatch(line)
		if match == nil {
			continue
		}
		key := match[1]
		fields := strings.Split(line, "|")
		if key[0] == 'R' {
			extra++
			if key != fmt.Sprintf("R%02d", extra) || len(fields) != 5 || strings.TrimSpace(fields[2]) == "" || strings.TrimSpace(fields[3]) == "" {
				t.Fatalf("invalid release check %s", key)
			}
			if strings.Contains(fields[3], "已验收") || strings.Contains(fields[3], "已交付") {
				t.Fatalf("%s: release claims require independent evidence outside the inventory", key)
			}
			missing++
			continue
		} else {
			if len(fields) != 8 || plan[key] != strings.Join(fields[1:5], "|") {
				t.Fatalf("unknown, duplicate or changed item %s", key)
			}
			delete(plan, key)
			status := strings.TrimSpace(fields[5])
			if strings.TrimSpace(fields[6]) == "" {
				t.Errorf("%s has no review", key)
			}
			totals[key[0] == 'F'][status]++
			switch status {
			case "部分", "未见":
				missing++
				continue
			case "有样例":
				missing++
			default:
				t.Fatalf("%s invalid status %q", key, status)
			}
		}
		link := links.FindStringSubmatch(fields[len(fields)-2])
		if link == nil {
			t.Fatalf("%s requires an evidence link", key)
		}
		path := filepath.Clean(link[1])
		rel, err := filepath.Rel("../..", path)
		if err != nil || !filepath.IsLocal(rel) {
			t.Fatalf("%s evidence outside project", key)
		}
		if strings.TrimSpace(read(t, path)) == "" {
			t.Errorf("%s empty evidence", key)
		}
	}
	if len(plan) != 0 || extra != 6 {
		t.Fatalf("omitted rows %v, release checks %d", plan, extra)
	}
	for product, count := range totals {
		scope := "技术 73 项"
		if product {
			scope = "产品 80 项"
		}
		expected := fmt.Sprintf("| %s | %d | %d | %d |", scope, count["有样例"], count["部分"], count["未见"])
		if !strings.Contains(file, expected) {
			t.Errorf("update summary %s", expected)
		}
	}
	scope := loadScope(t)
	if err := scope.check(readPlanCSV(t, "assignments.csv")); err != nil {
		t.Fatal(err)
	}
	supplements := 0
	for id := range scope {
		if strings.HasPrefix(id, "SUP-") {
			supplements++
		}
	}
	if missing+supplements != len(scope) {
		t.Fatal("inventory does not reconcile to scope")
	}
	t.Logf("unsigned checks: %d (including six release scenarios) + %d supplements", missing, supplements)
	if os.Getenv("ACADEMY_REQUIRE_COMPLETE") == "1" && missing+supplements > 0 {
		t.Errorf("incomplete delivery: %d unsigned checks (80 product, 73 technical, R01–R06) + %d supplements (SUP-01–09)", missing, supplements)
	}
}
