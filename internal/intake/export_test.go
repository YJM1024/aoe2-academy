//go:build darwin || linux

package intake

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"os/exec"
	"path/filepath"
	"testing"
)

// Kill a real child at each of three publication boundaries. The child
// carries no incoming application token and operates on this test's copy.
func TestStagedExportRecovery(t *testing.T) {
	const key = "ACADEMY_EXPORT_CRASH_PHASE"
	if phase := os.Getenv(key); phase != "" {
		work := os.Getenv("ACADEMY_EXPORT_CRASH_DIR")
		l, e := openLibrary(t.Context(), filepath.Join(work, "library"))
		if e != nil {
			t.Fatal(e)
		}
		p, e := l.stageExport(t.Context())
		if e != nil {
			t.Fatal(e)
		}
		f, e := os.Open(filepath.Join(work, "input.pack"))
		if e != nil {
			t.Fatal(e)
		}
		if _, e = io.Copy(p, f); e != nil {
			t.Fatal(e)
		}
		if phase != "verify" {
			if e = p.seal(); e != nil {
				t.Fatal(e)
			}
		}
		if phase == "linked" {
			src, e := pinDirectory(l.home)
			if e != nil {
				t.Fatal(e)
			}
			target, e := pinDirectory(filepath.Join(work, "shared"))
			if e != nil {
				t.Fatal(e)
			}
			if e = linkExport(src, p.tmp, target, "final.pack"); e != nil {
				t.Fatal(e)
			}
		}
		fmt.Println(p.tmp)
		var b [1]byte
		os.Stdin.Read(b[:])
		return
	}
	old, sum := os.Getenv("ACADEMY_OBS"), os.Getenv("ACADEMY_OBS_SHA256")
	if old == "" || sum == "" {
		t.Skip("requires approved SAGEOBS1 and digest")
	}
	d := t.TempDir()
	home, shared := filepath.Join(d, "library"), filepath.Join(d, "shared")
	if e := os.Mkdir(shared, 0755); e != nil {
		t.Fatal(e)
	}
	u := client{home: filepath.Join(d, "elsewhere")}
	m := u.call(t, true, "migrate", "-sha256", sum, old, filepath.Join(d, "input.pack")).Migrate
	reopen := func() {
		l, e := openLibrary(t.Context(), home)
		if e != nil {
			t.Fatal(e)
		}
		l.db.Close()
	}
	for _, phase := range []string{"verify", "sealed", "linked"} {
		child := exec.CommandContext(t.Context(), os.Args[0], "-test.run=^TestStagedExportRecovery$")
		child.Env = []string{key + "=" + phase, "ACADEMY_EXPORT_CRASH_DIR=" + d}
		stdout, e := child.StdoutPipe()
		if e != nil {
			t.Fatal(e)
		}
		stdin, e := child.StdinPipe()
		if e != nil {
			t.Fatal(e)
		}
		if e = child.Start(); e != nil {
			t.Fatal(e)
		}
		t.Cleanup(func() { child.Process.Kill() })
		lines := bufio.NewScanner(stdout)
		if !lines.Scan() {
			t.Fatal("child failed before crash boundary")
		}
		tmp := filepath.Join(home, lines.Text())
		reopen()
		st, e := os.Stat(tmp)
		if e != nil || st.Mode().Perm() != 0600 {
			t.Fatal("removed live or unprotected staging file", phase)
		}
		names, e := os.ReadDir(shared)
		if e != nil || (phase != "linked" && len(names) != 0) {
			t.Fatal("unpublished bytes in shared directory")
		}
		if e = child.Process.Kill(); e != nil {
			t.Fatal(e)
		}
		stdin.Close()
		if child.Wait() == nil {
			t.Fatal("child did not crash")
		}
		u.call(t, false, "offline", tmp)
		reopen()
		if _, e = os.Stat(tmp); !os.IsNotExist(e) {
			t.Fatal("interrupted export not reclaimed")
		}
	}
	dst := filepath.Join(shared, "final.pack")
	if u.call(t, true, "offline", dst).Offline.Manifest.RootSHA256 != m.RootSHA256 {
		t.Fatal("lost committed output during recovery")
	}
	source, e := pinDirectory(d)
	if e != nil {
		t.Fatal(e)
	}
	defer source.Close()
	target, e := pinDirectory(shared)
	if e != nil {
		t.Fatal(e)
	}
	defer target.Close()
	if linkExport(source, "input.pack", target, "final.pack") == nil {
		t.Fatal("overwrote concurrent winner")
	}
	if e = os.Rename(shared, shared+".old"); e != nil {
		t.Fatal(e)
	}
	if e = os.Mkdir(shared, 0700); e != nil {
		t.Fatal(e)
	}
	if sameDirectory(target, shared) {
		t.Fatal("accepted substituted parent")
	}
}
