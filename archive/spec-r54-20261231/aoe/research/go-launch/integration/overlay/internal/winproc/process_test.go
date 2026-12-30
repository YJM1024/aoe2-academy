package winproc

import (
	"testing"

	"golang.org/x/sys/windows"
)

func TestEnumerateToolhelpIncludesSelf(t *testing.T) {
	procs, err := EnumerateToolhelp()
	if err != nil {
		t.Fatalf("EnumerateToolhelp: %v", err)
	}
	if len(procs) == 0 {
		t.Fatal("EnumerateToolhelp returned no processes")
	}
	pid := windows.GetCurrentProcessId()
	found := false
	for _, p := range procs {
		if p.PID == pid {
			found = true
			break
		}
	}
	if !found {
		t.Fatalf("current pid %d not present in toolhelp list of %d", pid, len(procs))
	}
}

func TestFindByNameCaseInsensitive(t *testing.T) {
	procs := []Proc{
		{PID: 1, Name: "AoE2DE_s.exe"},
		{PID: 2, Name: "steam.exe"},
		{PID: 3, Name: "other.exe"},
	}
	got := FindByName(procs, "aoe2de_s.EXE")
	if len(got) != 1 || got[0].PID != 1 {
		t.Fatalf("FindByName = %+v, want pid 1", got)
	}
	if got := FindByName(procs); len(got) != 0 {
		t.Fatalf("FindByName with no names = %+v, want empty", got)
	}
}

func TestSelectStopTargetsMergesNamesAndPIDs(t *testing.T) {
	procs := []Proc{{PID: 10, Name: "AoE2DE_s.exe"}, {PID: 20, Name: "other.exe"}}
	targets := SelectStopTargets(procs, []string{"AoE2DE_s.exe"}, []uint32{20, 10})
	if len(targets) != 2 {
		t.Fatalf("targets = %+v, want 2", targets)
	}
	if targets[0].PID != 10 || targets[0].Source != "toolhelp-name" {
		t.Errorf("targets[0] = %+v", targets[0])
	}
	if targets[1].PID != 20 || targets[1].Source != "explicit-pid" {
		t.Errorf("targets[1] = %+v", targets[1])
	}
}

func TestQuoteExe(t *testing.T) {
	cases := map[string]string{
		`E:\Steam\steam.exe`:           `E:\Steam\steam.exe`,
		`C:\Program Files\Steam\x.exe`: `"C:\Program Files\Steam\x.exe"`,
		`"C:\quoted path\steam.exe"`:   `"C:\quoted path\steam.exe"`,
	}
	for in, want := range cases {
		if got := quoteExe(in); got != want {
			t.Errorf("quoteExe(%q) = %q, want %q", in, got, want)
		}
	}
}
