package architecture

import (
	"encoding/csv"
	"fmt"
	"regexp"
	"slices"
	"strings"
	"testing"
)

// The frozen trace determines membership, never the list of assigned work.
type frozenScope map[string][]string

var stages = strings.Fields("V0.1 V0.2 V0.3 V1.0 V2.0 V2.1 V2.2 V3.0 V4.0 正式发行")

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
	for i, match := range supplements {
		if match[1] != fmt.Sprintf("SUP-%02d", i+1) {
			t.Fatal("unknown or unordered supplement", match[1])
		}
		scope[match[1]] = nil
	}
	edges := readPlanCSV(t, dir+"links.csv")[1:]
	if len(supplements) != 9 || len(scope) != 168 || len(edges) != 223 {
		t.Fatal("review changes to the frozen scope or dependencies")
	}
	for _, edge := range edges {
		_, product := scope[edge[0]]
		_, tech := scope[edge[1]]
		if !product || !tech || !strings.HasPrefix(edge[0], "product.") || !strings.HasPrefix(edge[1], "tech.") || slices.Contains(scope[edge[0]], edge[1]) {
			t.Fatal("unknown or duplicate trace edge", edge)
		}
		scope[edge[0]] = append(scope[edge[0]], edge[1])
	}
	// Release checks and supplements are outside links.csv. Preserve their
	// minimum integration paths even if all 223 original links still exist.
	for id, dependencies := range map[string]string{
		"release.R01": "product.F07 tech.E2",
		"release.R02": "product.F29 product.F30 product.F35 SUP-02 SUP-03",
		"release.R03": "product.F19 product.F23 tech.G6 SUP-05 SUP-09",
		"release.R04": "product.F41 product.F76 product.F77 product.F80 tech.D6 tech.S5 tech.S7",
		"release.R05": "product.F58 product.F63 product.F70 SUP-01 SUP-04",
		"release.R06": "SUP-07 tech.S4",
		"SUP-01":      "product.F19 product.F52 product.F54 product.F58 product.F63 product.F67",
		"SUP-02":      "product.F07 product.F29 product.F30 product.F34",
		"SUP-03":      "product.F35 tech.E4",
		"SUP-04":      "product.F05 product.F18 product.F67 product.F68 product.F69 product.F70 product.F71 product.F72 product.F73 product.F80 tech.B3",
		"SUP-05":      "tech.T4 tech.D5 tech.G5",
		"SUP-06":      "tech.S3",
		"SUP-07":      "tech.S1 tech.S2 tech.S3 tech.S4 tech.S5 tech.S6 tech.S7 release.R04",
		"SUP-08":      "product.F73 tech.E5",
		"SUP-09":      "tech.G6 tech.S5",
	} {
		if _, ok := scope[id]; !ok {
			t.Fatal("unknown release scope", id)
		}
		scope[id] = strings.Fields(dependencies)
	}
	return scope
}

// CHG-SCOPE-03 fixes the product windows. Checking the DAG alone would
// allow a whole group (including all its prerequisites) to move together.
func productStage(id string) string {
	switch {
	case id <= "product.F03" || id == "product.F07":
		return "V0.2"
	case id == "product.F08":
		return "V0.3"
	case id <= "product.F26":
		return "V1.0"
	case id == "product.F35":
		return "V2.2"
	case id <= "product.F36" || (id >= "product.F74" && id <= "product.F77"):
		return "V2.0"
	case id <= "product.F46":
		return "V2.1"
	case id <= "product.F66" || id == "product.F78" || id == "product.F79":
		return "V3.0"
	default:
		return "V4.0"
	}
}

func (scope frozenScope) check(rows [][]string) error {
	inputs := strings.Fields("@材料 @词典 @授权 @版本 @环境 @界面")
	designs := strings.Fields("A01 A02 A03 A04 A05 A06 A07 A08 A09 A10 DES-05 Q5")
	// Keep the independent obligations visible when a real engine is absent.
	// These terms guard against omissions, not the truth of a future result.
	checkpoints := map[string][]string{
		"tech.E1":     {"实测", "导出表", "同局首差", "契约"},
		"product.F07": {"实测", "契约", "未见普通原件", "同局独立参考"},
		"product.F08": {"两个构建", "能力查询", "首差", "真实重演"},
		"SUP-04":      {"赛制", "模式", "人数", "阵营", "时点", "赛中调整建议", "局间修订"},
		"SUP-08":      {"可行性评估", "只读回放", "策略模拟", "可控续演"},
	}
	if len(rows) == 0 || strings.Join(rows[0], ",") != "需求,目标期,主责岗位,设计入口,依赖,验收用例,拒收反例,验证状态" {
		return fmt.Errorf("unexpected assignment columns")
	}
	phase := map[string]int{}
	deps := map[string][]string{}
	for _, row := range rows[1:] {
		if len(row) != len(rows[0]) {
			return fmt.Errorf("incomplete assignment row")
		}
		id := row[0]
		if _, exists := scope[id]; !exists || deps[id] != nil {
			return fmt.Errorf("%s: orphan or duplicate", id)
		}
		for i, field := range row {
			if slices.Contains([]string{"", "待定", "待补", "无", "—"}, strings.TrimSpace(field)) {
				return fmt.Errorf("%s: missing %s", id, rows[0][i])
			}
		}
		if strings.TrimSpace(row[5]) == strings.TrimSpace(row[6]) {
			return fmt.Errorf("%s: indistinguishable cases", id)
		}
		for _, term := range checkpoints[id] {
			if !strings.Contains(row[5], term) {
				return fmt.Errorf("%s: missing checkpoint %s", id, term)
			}
		}
		if strings.HasPrefix(id, "release.") != (row[2] == "独立验收人") ||
			(row[2] != "独立验收人" && (!strings.HasSuffix(row[2], "负责人") || row[2] == "负责人")) {
			return fmt.Errorf("%s: missing accountable role", id)
		}
		phase[id] = slices.Index(stages, row[1])
		if phase[id] <= 0 || !slices.Contains(designs, row[3]) {
			return fmt.Errorf("%s: unknown stage or design", id)
		}
		state := "待验证"
		switch id {
		case "tech.E1":
			state = "适配待验证，真实引擎仅调研"
		case "product.F07":
			state = "契约待验证，真实引擎仅调研"
		case "SUP-08":
			state = "评估待验证"
		case "tech.E2", "tech.E3", "product.F73", "tech.E5":
			state = "仅调研"
		case "release.R01":
			state = "阻塞"
		case "product.F35", "tech.E4", "SUP-03", "SUP-02", "release.R02":
			if id != "SUP-02" && id != "release.R02" {
				state = "待制作"
			}
			if row[1] != "V2.2" {
				return fmt.Errorf("%s: media schedule", id)
			}
		case "tech.A1", "tech.A2", "tech.A3", "tech.A4", "tech.A5", "tech.A6", "tech.B1", "tech.B2", "tech.B4":
			if row[1] != "V2.1" {
				return fmt.Errorf("%s: AR and AI review schedule", id)
			}
		}
		if strings.HasPrefix(id, "product.") && row[1] != productStage(id) {
			return fmt.Errorf("%s: expected %s", id, productStage(id))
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
		{"release.R04", 4, "product.F41 product.F76 product.F77 product.F80 tech.S5 tech.S7", "missing tech.D6"},
		{"release.R01", 4, "tech.V7 tech.E2", "missing product.F07"},
		{"tech.V3", 4, "tech.D1 tech.D2 tech.E2", "package reading depends on replay"},
		{"product.F76", 6, "", "拒收反例"},
		{"tech.D6", 5, "", "验收用例"},
		{"tech.I1", 4, "tech.I2", "circular dependency"},
		{"tech.K2", 1, "V3.0", "unavailable prerequisite tech.K2"},
		{"tech.V7", 7, "已验收", "待验证"},
		{"tech.E2", 7, "待验证", "仅调研"},
		{"tech.E1", 7, "仅调研", "适配待验证"},
		{"tech.E1", 5, "实测导出表和引擎契约", "missing checkpoint 同局首差"},
		{"product.F07", 7, "仅调研", "契约待验证"},
		{"product.F07", 5, "实测未见普通原件和同局独立参考", "missing checkpoint 契约"},
		{"product.F08", 7, "仅调研", "待验证"},
		{"SUP-04", 5, "按赛制核对模式、人数、阵营、时点和局间修订", "missing checkpoint 赛中调整建议"},
		{"SUP-04", 5, "按赛制核对模式、人数、阵营、赛中调整建议和局间修订", "missing checkpoint 时点"},
		{"SUP-08", 7, "仅调研", "评估待验证"},
		{"SUP-03", 1, "V2.0", "media schedule"},
		{"SUP-04", 0, "SUP-02", "orphan or duplicate"},
		{"SUP-04", 4, "product.F05 product.F18 product.F67 product.F68 product.F69 product.F70 product.F71 product.F72 product.F73 product.F80 tech.B2", "missing tech.B3"},
		{"SUP-02", 4, "product.F08 product.F29 product.F30 product.F34", "missing product.F07"},
		{"release.R02", 2, "音画负责人", "missing accountable role"},
		{"release.R03", 4, "product.F19 product.F22 tech.G6 SUP-05 SUP-09", "missing product.F23"},
		{"tech.D1", 5, "待补", "验收用例"},
		{"tech.D2", 1, "V0.1", "unknown stage"},
		{"product.F37", 1, "V2.0", "expected V2.1"},
		{"product.F46", 1, "V2.2", "expected V2.1"},
		{"tech.A4", 1, "V2.0", "AR and AI review schedule"},
		{"release.R02", 1, "V2.1", "media schedule"},
		{"product.F27", 1, "V2.1", "expected V2.0"},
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
