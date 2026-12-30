// Package winproc contains side-effect-free process/TCP inspection helpers and
// opt-in launchers for the AoE2 DE engine. It talks to Win32 directly instead
// of spawning tasklist/netstat/taskkill/cmd.exe/rundll32.exe.
package winproc

import (
	"fmt"
	"path/filepath"
	"sort"
	"strings"
	"syscall"
	"time"
	"unsafe"

	"golang.org/x/sys/windows"
)

// Proc is one entry from a process snapshot.
type Proc struct {
	PID     uint32 `json:"pid"`
	PPID    uint32 `json:"ppid,omitempty"`
	Name    string `json:"name"`
	Threads uint32 `json:"threads,omitempty"`
}

// EnumerateToolhelp lists processes with CreateToolhelp32Snapshot +
// Process32FirstW/Process32NextW. It never spawns a helper process.
func EnumerateToolhelp() ([]Proc, error) {
	snap, err := windows.CreateToolhelp32Snapshot(windows.TH32CS_SNAPPROCESS, 0)
	if err != nil {
		return nil, fmt.Errorf("CreateToolhelp32Snapshot: %w", err)
	}
	defer windows.CloseHandle(snap)
	var e windows.ProcessEntry32
	e.Size = uint32(unsafe.Sizeof(e))
	if err := windows.Process32First(snap, &e); err != nil {
		return nil, fmt.Errorf("Process32First: %w", err)
	}
	var out []Proc
	for {
		out = append(out, Proc{
			PID:     e.ProcessID,
			PPID:    e.ParentProcessID,
			Name:    windows.UTF16ToString(e.ExeFile[:]),
			Threads: e.Threads,
		})
		err = windows.Process32Next(snap, &e)
		if err == windows.ERROR_NO_MORE_FILES {
			break
		}
		if err != nil {
			return out, fmt.Errorf("Process32Next: %w", err)
		}
	}
	sort.Slice(out, func(i, j int) bool { return out[i].PID < out[j].PID })
	return out, nil
}

// EnumerateEnumProcesses lists PIDs with PSAPI EnumProcesses. It is a second
// implementation path so the prototype can report whether both Win32 process
// enumeration APIs see the same world.
func EnumerateEnumProcesses() ([]uint32, error) {
	n := 4096
	for {
		ids := make([]uint32, n)
		var needed uint32
		if err := windows.EnumProcesses(ids, &needed); err != nil {
			return nil, fmt.Errorf("EnumProcesses: %w", err)
		}
		count := int(needed / 4)
		if count <= len(ids) {
			out := append([]uint32(nil), ids[:count]...)
			sort.Slice(out, func(i, j int) bool { return out[i] < out[j] })
			return out, nil
		}
		n = count + 64
	}
}

// ProcessPath returns the full image path using OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION)
// and QueryFullProcessImageNameW.
func ProcessPath(pid uint32) (string, error) {
	h, err := windows.OpenProcess(windows.PROCESS_QUERY_LIMITED_INFORMATION, false, pid)
	if err != nil {
		return "", err
	}
	defer windows.CloseHandle(h)
	buf := make([]uint16, 1024)
	size := uint32(len(buf))
	if err := windows.QueryFullProcessImageName(h, 0, &buf[0], &size); err != nil {
		return "", err
	}
	return windows.UTF16ToString(buf[:size]), nil
}

// ProbeOpen tests whether this process can open pid with the requested access
// right. It closes the handle immediately and never calls TerminateProcess.
func ProbeOpen(pid uint32, access uint32) error {
	h, err := windows.OpenProcess(access, false, pid)
	if err != nil {
		return err
	}
	_ = windows.CloseHandle(h)
	return nil
}

// AccessName labels an OpenProcess access mask for JSON output.
func AccessName(access uint32) string {
	var parts []string
	if access&windows.PROCESS_TERMINATE != 0 {
		parts = append(parts, "PROCESS_TERMINATE")
	}
	if access&windows.PROCESS_QUERY_LIMITED_INFORMATION != 0 {
		parts = append(parts, "PROCESS_QUERY_LIMITED_INFORMATION")
	}
	if access&windows.SYNCHRONIZE != 0 {
		parts = append(parts, "SYNCHRONIZE")
	}
	if access&windows.PROCESS_VM_READ != 0 {
		parts = append(parts, "PROCESS_VM_READ")
	}
	if len(parts) == 0 {
		return fmt.Sprintf("0x%x", access)
	}
	return strings.Join(parts, "|")
}

// IsInJob queries kernel32!IsProcessInJob for the current process. It is
// diagnostic only: job membership may explain restricted process views, but
// this prototype does not try to escape any job.
func IsInJob() (inJob bool, lastErr uint32, err error) {
	kernel32 := windows.NewLazySystemDLL("kernel32.dll")
	proc := kernel32.NewProc("IsProcessInJob")
	if e := proc.Find(); e != nil {
		return false, 0, e
	}
	var result int32
	r1, _, e1 := proc.Call(uintptr(windows.CurrentProcess()), 0, uintptr(unsafe.Pointer(&result)))
	if r1 == 0 {
		if e1 != nil && e1 != syscall.Errno(0) {
			return false, uint32(e1.(syscall.Errno)), fmt.Errorf("IsProcessInJob: %w", e1)
		}
		return false, 0, fmt.Errorf("IsProcessInJob returned 0")
	}
	return result != 0, 0, nil
}

// ParentOf finds the parent snapshot entry for pid.
func ParentOf(procs []Proc, pid uint32) (Proc, bool) {
	for _, p := range procs {
		if p.PID == pid {
			for _, q := range procs {
				if q.PID == p.PPID {
					return q, true
				}
			}
			return Proc{}, false
		}
	}
	return Proc{}, false
}

// FindByName returns processes whose image name matches any of names
// case-insensitively. An empty names list matches nothing.
func FindByName(procs []Proc, names ...string) []Proc {
	want := map[string]bool{}
	for _, n := range names {
		want[strings.ToLower(n)] = true
	}
	var out []Proc
	for _, p := range procs {
		if want[strings.ToLower(p.Name)] {
			out = append(out, p)
		}
	}
	return out
}

// StopAttempt records the outcome for one target PID.
type StopAttempt struct {
	PID            uint32 `json:"pid"`
	Name           string `json:"name"`
	Source         string `json:"source,omitempty"`
	Image          string `json:"image,omitempty"`
	OpenOK         bool   `json:"open_ok"`
	OpenError      string `json:"open_error,omitempty"`
	TerminateOK    bool   `json:"terminate_ok"`
	TerminateError string `json:"terminate_error,omitempty"`
	WaitEvent      string `json:"wait_event,omitempty"`
	ExitCode       uint32 `json:"exit_code,omitempty"`
	Gone           bool   `json:"gone"`
}

// StopTarget is a process selected for termination.
type StopTarget struct {
	PID    uint32
	Name   string
	Source string
}

// StopResult is returned by StopProcesses.
type StopResult struct {
	Before    []Proc        `json:"before"`
	Targets   []StopTarget  `json:"targets"`
	Attempts  []StopAttempt `json:"attempts,omitempty"`
	After     []Proc        `json:"after"`
	Remaining []Proc        `json:"remaining"`
	Executed  bool          `json:"executed"`
	TimedOut  bool          `json:"timed_out"`
}

// SelectStopTargets merges name matches from toolhelp with explicit PIDs.
func SelectStopTargets(procs []Proc, names []string, pids []uint32) []StopTarget {
	seen := map[uint32]bool{}
	var out []StopTarget
	for _, p := range FindByName(procs, names...) {
		if !seen[p.PID] {
			seen[p.PID] = true
			out = append(out, StopTarget{PID: p.PID, Name: p.Name, Source: "toolhelp-name"})
		}
	}
	for _, pid := range pids {
		if pid == 0 || seen[pid] {
			continue
		}
		seen[pid] = true
		name := ""
		for _, p := range procs {
			if p.PID == pid {
				name = p.Name
				break
			}
		}
		out = append(out, StopTarget{PID: pid, Name: name, Source: "explicit-pid"})
	}
	sort.Slice(out, func(i, j int) bool { return out[i].PID < out[j].PID })
	return out
}

// StopProcesses terminates the selected PIDs with OpenProcess +
// TerminateProcess + WaitForSingleObject + GetExitCodeProcess, then polls
// Toolhelp until they disappear. execute=false only fills Before/Targets.
func StopProcesses(names []string, pids []uint32, execute bool, timeout, interval time.Duration) (StopResult, error) {
	var res StopResult
	before, err := EnumerateToolhelp()
	if err != nil {
		return res, err
	}
	res.Before = before
	res.Targets = SelectStopTargets(before, names, pids)
	res.Remaining = res.Targets2Procs()
	if !execute {
		res.After = before
		return res, nil
	}
	res.Executed = true
	for _, t := range res.Targets {
		a := StopAttempt{PID: t.PID, Name: t.Name, Source: t.Source}
		// Verify the image name before terminating whenever the OS allows the
		// query. This is essential when the PID came from the TCP listener
		// table: a Low-integrity process cannot see the engine in Toolhelp but
		// can still open the listener-owner PID and query its image path.
		if path, perr := ProcessPath(t.PID); perr == nil {
			a.Image = path
			base := filepath.Base(path)
			allowed := len(names) == 0
			for _, n := range names {
				if strings.EqualFold(n, base) {
					allowed = true
					break
				}
			}
			if !allowed {
				a.OpenError = fmt.Sprintf("image mismatch: pid %d is %s, not in %v; refusing to terminate", t.PID, path, names)
				res.Attempts = append(res.Attempts, a)
				continue
			}
		} else if len(names) > 0 {
			// Name-based selection without a readable image is ambiguous only
			// when the target came from an explicit PID; for Toolhelp exact-name
			// matches and TCP listener owners the caller already has evidence.
			a.Image = "unavailable: " + perr.Error()
		}
		h, oerr := windows.OpenProcess(windows.PROCESS_TERMINATE|windows.SYNCHRONIZE|windows.PROCESS_QUERY_LIMITED_INFORMATION, false, t.PID)
		if oerr != nil {
			a.OpenError = oerr.Error()
			res.Attempts = append(res.Attempts, a)
			continue
		}
		a.OpenOK = true
		if terr := windows.TerminateProcess(h, 1); terr != nil {
			a.TerminateError = terr.Error()
		} else {
			a.TerminateOK = true
		}
		ev, werr := windows.WaitForSingleObject(h, 5000)
		switch {
		case werr != nil:
			a.WaitEvent = "error: " + werr.Error()
		case ev == 0:
			a.WaitEvent = "WAIT_OBJECT_0"
			var code uint32
			if gerr := windows.GetExitCodeProcess(h, &code); gerr == nil {
				a.ExitCode = code
			}
		case ev == 0x102: // WAIT_TIMEOUT
			a.WaitEvent = "WAIT_TIMEOUT(5000ms)"
		default:
			a.WaitEvent = fmt.Sprintf("wait_event=0x%x", ev)
		}
		_ = windows.CloseHandle(h)
		// A process can vanish between the snapshot and OpenProcess; an open
		// failure does not by itself prove it is still alive.
		if cur, e := EnumerateToolhelp(); e == nil {
			a.Gone = !containsPID(cur, t.PID)
		}
		res.Attempts = append(res.Attempts, a)
	}
	deadline := time.Now().Add(timeout)
	for {
		cur, e := EnumerateToolhelp()
		if e != nil {
			return res, e
		}
		rem := make([]Proc, 0)
		for _, t := range res.Targets {
			for _, p := range cur {
				if p.PID == t.PID {
					rem = append(rem, Proc{PID: p.PID, PPID: p.PPID, Name: p.Name})
				}
			}
			// Explicit names in the target set are also matched by name so a
			// respawned helper shows up as remaining.
		}
		for _, p := range FindByName(cur, names...) {
			found := false
			for _, r := range rem {
				if r.PID == p.PID {
					found = true
					break
				}
			}
			if !found {
				rem = append(rem, Proc{PID: p.PID, PPID: p.PPID, Name: p.Name})
			}
		}
		res.Remaining = rem
		res.After = cur
		if len(rem) == 0 {
			res.TimedOut = false
			return res, nil
		}
		if time.Now().After(deadline) {
			res.TimedOut = true
			return res, nil
		}
		time.Sleep(interval)
	}
}

// Targets2Procs renders the current selection as Proc entries (used before
// any termination happens).
func (r StopResult) Targets2Procs() []Proc {
	out := make([]Proc, 0, len(r.Targets))
	for _, t := range r.Targets {
		out = append(out, Proc{PID: t.PID, Name: t.Name})
	}
	return out
}

func containsPID(procs []Proc, pid uint32) bool {
	for _, p := range procs {
		if p.PID == pid {
			return true
		}
	}
	return false
}
