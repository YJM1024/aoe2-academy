package architecture

import (
	"encoding/csv"
	"fmt"
	"regexp"
	"slices"
	"strings"
	"testing"
)

// Only the trace snapshot determines which assignments are required.
type frozenScope map[string][]string

func readPlanCSV(t *testing.T, path string) [][]string {
	t.Helper()
	rows, err := csv.NewReader(strings.NewReader(read(t, path))).ReadAll()
	if err != nil || len(rows) < 2 {
		t.Fatalf("cannot read %s: %v", path, err)
	}
	return rows
}

func loadScope(t *testing.T) frozenScope {
	t.Helper()
	const dir = "../imperial-code/trace/"
	scope := frozenScope{}
	for _, row := range readPlanCSV(t, dir+"baseline.csv")[1:] {
		if _, exists := scope[row[0]]; exists || row[8] != "未签收" {
			t.Fatalf("check frozen row %s", row[0])
		}
		scope[row[0]] = nil
	}
	if len(scope) != 159 {
		t.Fatal("check frozen scope", len(scope))
	}
	supplements := regexp.MustCompile(`(?m)^\| (SUP-\d+) \|`).FindAllStringSubmatch(read(t, dir+"README.md"), -1)
	for _, match := range supplements {
		scope[match[1]] = nil
	}
	edges := readPlanCSV(t, dir+"links.csv")[1:]
	if len(supplements) != 9 || len(scope) != 168 || len(edges) != 223 {
		t.Fatal("review changes to the frozen scope or dependencies")
	}
	for _, edge := range edges {
		scope[edge[0]] = append(scope[edge[0]], edge[1])
	}
	// The two end-to-end examples in EXAMPLE.md are outside links.csv.
	scope["release.R01"] = []string{"product.F07", "tech.E2"}
	scope["release.R04"] = []string{"product.F76", "tech.D6", "tech.S5"}
	return scope
}

func (scope frozenScope) check(rows [][]string) error {
	stages := strings.Fields("V0.2 V0.3 V1.0 V2.0 V2.2 V3.0 V4.0 正式发行")
	inputs := strings.Fields("@材料 @词典 @授权 @版本 @环境 @界面")
	designs := strings.Fields("A01 A02 A03 A04 A05 A06 A07 A08 A09 A10 DES-05 Q5")
	if strings.Join(rows[0], ",") != "需求,目标期,主责岗位,设计入口,依赖,验收用例,拒收反例,验证状态" {
		return fmt.Errorf("unexpected assignment columns")
	}
	phase := map[string]int{}
	deps := map[string][]string{}
	for _, row := range rows[1:] {
		id := row[0]
		if _, exists := scope[id]; !exists || deps[id] != nil {
			return fmt.Errorf("%s: orphan or duplicate", id)
		}
		for i, field := range row {
			if strings.TrimSpace(field) == "" {
				return fmt.Errorf("%s: missing %s", id, rows[0][i])
			}
		}
		if !strings.HasSuffix(row[2], "负责人") && row[2] != "独立验收人" {
			return fmt.Errorf("%s: missing accountable role", id)
		}
		phase[id] = slices.Index(stages, row[1])
		if phase[id] < 0 || !slices.Contains(designs, row[3]) {
			return fmt.Errorf("%s: unknown stage or design", id)
		}
		state := "待验证"
		switch id {
		case "product.F07", "tech.E1", "tech.E2", "tech.E3", "product.F73", "tech.E5", "SUP-08":
			state = "仅调研"
		case "release.R01":
			state = "阻塞"
		case "product.F35", "tech.E4", "SUP-03":
			state = "待制作"
			if row[1] != "V2.2" {
				return fmt.Errorf("%s: media schedule", id)
			}
		}
		if row[7] != state {
			return fmt.Errorf("%s: expected %s", id, state)
		}
		deps[id] = strings.Fields(row[4])
	}
	for id, required := range scope {
		got := deps[id]
		if got == nil {
			return fmt.Errorf("%s: unassigned", id)
		}
		for _, dep := range required {
			if !slices.Contains(got, dep) {
				return fmt.Errorf("%s: missing %s", id, dep)
			}
		}
		if strings.HasPrefix(id, "product.") && len(got) != len(required) {
			return fmt.Errorf("%s: unexpected product dependency", id)
		}
	}
	// An earlier consumer must be able to reach every prerequisite in time.
	// Walk same-stage dependencies too so a cycle cannot hide behind equal dates.
	visiting, done := map[string]bool{}, map[string]bool{}
	var visit func(string) error
	visit = func(id string) error {
		if visiting[id] {
			return fmt.Errorf("%s: circular dependency", id)
		}
		if done[id] {
			return nil
		}
		visiting[id] = true
		for i, d := range deps[id] {
			if slices.Contains(deps[id][:i], d) {
				return fmt.Errorf("%s: duplicate %s", id, d)
			}
			if slices.Contains(inputs, d) {
				continue
			}
			if deps[d] == nil || phase[d] > phase[id] {
				return fmt.Errorf("%s: unavailable prerequisite %s", id, d)
			}
			if err := visit(d); err != nil {
				return err
			}
		}
		visiting[id], done[id] = false, true
		return nil
	}
	// Reading a supplied state package can be verified while replay is blocked.
	if err := visit("tech.V7"); err != nil {
		return err
	}
	if done["tech.E2"] || done["product.F07"] {
		return fmt.Errorf("tech.V7: package reading depends on replay")
	}
	for id := range deps {
		if err := visit(id); err != nil {
			return err
		}
	}
	return nil
}

func TestAssignments(t *testing.T) {
	scope := loadScope(t)
	rows := readPlanCSV(t, "assignments.csv")
	if err := scope.check(rows); err != nil {
		t.Fatal(err)
	}
	// Each fault mutates a copy of the proposed work, never the frozen baseline.
	for _, fault := range []struct {
		id           string
		column       int
		value, cause string
	}{
		{"tech.E2", -1, "", "unassigned"},
		{"SUP-09", -1, "", "unassigned"},
		{"release.R01", -1, "", "unassigned"},
		{"tech.S5", 2, " ", "主责岗位"},
		{"product.F76", 4, "tech.V1 tech.S5 tech.D5", "missing tech.D6"},
		{"release.R04", 4, "product.F76 tech.S5", "missing tech.D6"},
		{"release.R01", 4, "tech.V7 tech.E2", "missing product.F07"},
		{"tech.V3", 4, "tech.D1 tech.D2 tech.E2", "package reading depends on replay"},
		{"product.F76", 6, "", "拒收反例"},
		{"tech.D6", 5, "", "验收用例"},
		{"tech.I1", 4, "tech.I2", "circular dependency"},
		{"tech.K2", 1, "V3.0", "unavailable prerequisite tech.K2"},
		{"tech.V7", 7, "已验收", "待验证"},
		{"tech.E2", 7, "待验证", "仅调研"},
		{"SUP-03", 1, "V2.0", "media schedule"},
		{"SUP-04", 0, "SUP-02", "orphan or duplicate"},
	} {
		t.Run(fault.id+"/"+fault.cause, func(t *testing.T) {
			bad := slices.Clone(rows)
			i := slices.IndexFunc(rows, func(row []string) bool { return row[0] == fault.id })
			if fault.column < 0 {
				bad = slices.Delete(bad, i, i+1)
			} else {
				bad[i] = slices.Clone(rows[i])
				bad[i][fault.column] = fault.value
			}
			if err := scope.check(bad); err == nil || !strings.Contains(err.Error(), fault.cause) {
				t.Fatalf("want %q, got %v", fault.cause, err)
			}
		})
	}
}
