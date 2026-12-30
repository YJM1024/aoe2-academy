// Package engine contains the Windows process/TCP helpers used to inspect,
// stop and launch the AoE2 DE engine.
//
// CANDIDATE (research only): every helper talks to Win32 directly through
// golang.org/x/sys/windows or cadeclient/internal/winproc. No tasklist,
// netstat, taskkill, cmd.exe or rundll32 child process is started. This file
// exists only in the research candidate tree; the frozen client/ tree is
// untouched.
package engine

import (
	"fmt"
	"net"
	"path/filepath"
	"sort"
	"strings"
	"time"

	"cadeclient/internal/capture"
	"cadeclient/internal/winproc"

	"golang.org/x/sys/windows"
)

const (
	// EngineExe is the image name of the AoE2 DE replay engine.
	EngineExe = winproc.EngineExe
	// SteamURL is the registered URL for the engine (app 813780).
	SteamURL = winproc.SteamURL
	// StopMethod is recorded in the manifest.
	StopMethod = "pure-go: OpenProcess(PROCESS_TERMINATE|SYNCHRONIZE|PROCESS_QUERY_LIMITED_INFORMATION)+TerminateProcess on image-verified AoE2DE_s.exe / 4341 listener owner"
)

// ListProcesses returns the processes visible to this process through
// CreateToolhelp32Snapshot. Under a Low-integrity token this view is limited to
// same-or-lower integrity processes; see research/go-launch/README.md.
func ListProcesses() ([]capture.ProcessInfo, error) {
	procs, err := winproc.EnumerateToolhelp()
	if err != nil {
		return nil, err
	}
	out := make([]capture.ProcessInfo, 0, len(procs))
	for _, p := range procs {
		out = append(out, capture.ProcessInfo{Name: p.Name, PID: int(p.PID)})
	}
	sort.Slice(out, func(i, j int) bool { return out[i].PID < out[j].PID })
	return out, nil
}

// FindProcesses returns processes whose image name matches one of the given
// case-insensitive substrings.
func FindProcesses(substrs ...string) ([]capture.ProcessInfo, error) {
	all, err := ListProcesses()
	if err != nil {
		return nil, err
	}
	var out []capture.ProcessInfo
	for _, p := range all {
		lower := strings.ToLower(p.Name)
		for _, s := range substrs {
			if strings.Contains(lower, strings.ToLower(s)) {
				out = append(out, p)
				break
			}
		}
	}
	return out, nil
}

// GameProcesses returns AoE2DE_s.exe processes. Toolhelp output is merged with
// the 4341 listener owner from GetExtendedTcpTable, so a Low-integrity capture
// process can still identify the engine PID even though Toolhelp cannot see it.
func GameProcesses() ([]capture.ProcessInfo, error) {
	all, listErr := ListProcesses()
	seen := map[int]bool{}
	var out []capture.ProcessInfo
	for _, p := range all {
		if strings.EqualFold(p.Name, EngineExe) {
			out = append(out, p)
			seen[p.PID] = true
		}
	}
	for _, l := range Listeners(4341) {
		if l.PID > 0 && !seen[l.PID] {
			// Verify the image path when the OS allows it (OpenProcess +
			// QueryFullProcessImageName works by PID even at Low integrity).
			name := EngineExe
			if path, perr := winproc.ProcessPath(uint32(l.PID)); perr == nil {
				if !strings.EqualFold(filepath.Base(path), EngineExe) {
					name = filepath.Base(path)
				}
			}
			out = append(out, capture.ProcessInfo{Name: name, PID: l.PID})
			seen[l.PID] = true
		}
	}
	sort.Slice(out, func(i, j int) bool { return out[i].PID < out[j].PID })
	if len(out) == 0 && listErr != nil {
		return nil, listErr
	}
	return out, nil
}

// CaptureAgeProcesses returns running Capture Age processes visible to
// Toolhelp. A Low-integrity process cannot see the Medium-integrity Capture
// Age; the 4341 client-connection check covers a connected Capture Age.
func CaptureAgeProcesses() ([]capture.ProcessInfo, error) {
	return FindProcesses("captureage")
}

// PIDs extracts PIDs from process info.
func PIDs(procs []capture.ProcessInfo) []int {
	out := make([]int, 0, len(procs))
	for _, p := range procs {
		out = append(out, p.PID)
	}
	return out
}

// TCPReachable reports whether a TCP connection to addr succeeds quickly.
func TCPReachable(addr string, timeout time.Duration) bool {
	c, err := net.DialTimeout("tcp", addr, timeout)
	if err != nil {
		return false
	}
	_ = c.Close()
	return true
}

// Listeners returns TCP listeners on the given local port from
// iphlpapi!GetExtendedTcpTable. It replaces netstat -ano -p tcp, which was
// IPv4-only and required a child process.
func Listeners(port int) []capture.ListenerInfo {
	rows, err := winproc.TCPRows()
	if err != nil {
		return nil
	}
	var list []capture.ListenerInfo
	for _, r := range winproc.ListenersForPort(rows, port) {
		list = append(list, capture.ListenerInfo{LocalAddress: r.LocalAddr, LocalPort: r.LocalPort, State: r.State, PID: int(r.PID)})
	}
	sort.Slice(list, func(i, j int) bool {
		if list[i].PID != list[j].PID {
			return list[i].PID < list[j].PID
		}
		return list[i].LocalAddress < list[j].LocalAddress
	})
	return list
}

// ClientConnections returns ESTABLISHED connections whose remote port is the
// engine port. They are used to refuse capture while another client (usually
// Capture Age) is attached.
func ClientConnections(port int) []capture.ConnInfo {
	rows, err := winproc.TCPRows()
	if err != nil {
		return nil
	}
	var list []capture.ConnInfo
	for _, r := range winproc.ClientsForPort(rows, port) {
		if r.PID <= 0 {
			continue
		}
		list = append(list, capture.ConnInfo{
			LocalAddress: r.LocalAddr, LocalPort: r.LocalPort,
			RemoteAddress: r.RemoteAddr, RemotePort: r.RemotePort,
			State: r.State, PID: int(r.PID),
		})
	}
	return list
}

// StopGameProcesses force-stops AoE2DE_s.exe with OpenProcess +
// TerminateProcess. The PID comes from Toolhelp (Medium integrity) or the 4341
// listener owner (works at Low integrity). The image path is verified before
// terminating when the OS allows the query, which guards against PID reuse.
func StopGameProcesses(logf func(string, ...any)) (orig []capture.ProcessInfo, stopCmd []string, stoppedUTC string, err error) {
	orig, err = GameProcesses()
	if err != nil {
		return nil, nil, "", err
	}
	if len(orig) == 0 {
		return nil, nil, "", nil
	}
	stopCmd = []string{"OpenProcess+TerminateProcess", "image-verified EngineExe / 4341 listener-owner PIDs"}
	var problems []string
	for _, p := range orig {
		pid := uint32(p.PID)
		if path, perr := winproc.ProcessPath(pid); perr == nil {
			if !strings.EqualFold(filepath.Base(path), EngineExe) {
				msg := fmt.Sprintf("pid %d image is %s, not %s; refusing to terminate", pid, path, EngineExe)
				logf("engine: %s", msg)
				problems = append(problems, msg)
				continue
			}
		} else {
			logf("engine: warning: cannot query image path for pid %d (%v); PID came from Toolhelp exact-name match or the 4341 listener owner", pid, perr)
		}
		h, oerr := windows.OpenProcess(windows.PROCESS_TERMINATE|windows.SYNCHRONIZE|windows.PROCESS_QUERY_LIMITED_INFORMATION, false, pid)
		if oerr != nil {
			msg := fmt.Sprintf("OpenProcess(PROCESS_TERMINATE, pid=%d): %v", pid, oerr)
			logf("engine: %s", msg)
			problems = append(problems, msg)
			continue
		}
		if terr := windows.TerminateProcess(h, 1); terr != nil {
			msg := fmt.Sprintf("TerminateProcess(pid=%d): %v", pid, terr)
			logf("engine: %s", msg)
			problems = append(problems, msg)
		} else {
			ev, werr := windows.WaitForSingleObject(h, 5000)
			code := uint32(0)
			_ = windows.GetExitCodeProcess(h, &code)
			logf("engine: TerminateProcess(pid=%d) sent; wait_event=0x%x wait_err=%v exit_code=%d", pid, ev, werr, code)
		}
		_ = windows.CloseHandle(h)
	}
	deadline := time.Now().Add(20 * time.Second)
	for {
		cur, _ := GameProcesses()
		if len(cur) == 0 {
			return orig, stopCmd, time.Now().UTC().Format(time.RFC3339Nano), nil
		}
		if time.Now().After(deadline) {
			if len(problems) > 0 {
				return orig, stopCmd, "", fmt.Errorf("engine process(es) %v still running after pure-Go termination: %s", PIDs(cur), strings.Join(problems, "; "))
			}
			return orig, stopCmd, "", fmt.Errorf("engine process(es) %v still running after pure-Go termination", PIDs(cur))
		}
		time.Sleep(500 * time.Millisecond)
	}
}

// LaunchSteamCommand is the command line recorded in the manifest.
func LaunchSteamCommand() []string {
	return []string{"ShellExecuteExW(open)", SteamURL}
}

// LaunchViaSteam asks Steam to start AoE2 DE through the registered steam://
// URL handler, using ShellExecuteExW inside this process. A nil error means the
// shell accepted the request, not that the engine is ready; the caller must
// wait for the 4341 listener and a successful Info call.
func LaunchViaSteam(logf func(string, ...any)) error {
	logf("engine: launching via pure-Go ShellExecuteExW: open %s", SteamURL)
	res, err := winproc.ShellExecuteURL(SteamURL, "open", int32(windows.SW_SHOWNORMAL), 3*time.Second, false)
	logf("engine: ShellExecuteExW success=%v last_error=%d last_error_text=%q hinst=0x%x hprocess=%v pid=%d process_exited=%v exit_code=%d err=%v",
		res.Success, res.LastError, res.LastErrorTxt, res.HInstApp, res.HasProcess, res.PID, res.ProcessExited, res.ExitCode, err)
	if err != nil {
		return err
	}
	return nil
}

// LaunchSteamAppLaunch is the fallback: CreateProcessW steam.exe -applaunch
// 813780. It still depends on the running Steam client's single-instance IPC.
func LaunchSteamAppLaunch(logf func(string, ...any)) error {
	info, err := winproc.ResolveSteamExe("")
	if err != nil {
		return fmt.Errorf("resolve steam.exe: %w", err)
	}
	logf("engine: fallback CreateProcessW %q -applaunch %s (steam path from %s)", info.Path, winproc.SteamApp, info.Source)
	res, child, lerr := winproc.LaunchSteamAppLaunch(info.Path, winproc.SteamApp, 5*time.Second, false)
	if child != nil {
		// Closing the handle does not kill the helper. If it is still alive
		// after 5s it may be a stuck child (sandbox/IL) or the primary Steam
		// client (Steam was not running); the caller's port polling decides.
		logf("engine: steam.exe helper pid=%d still running after wait; handle closed (not killed)", child.PID)
		child.Close()
	}
	logf("engine: steam.exe -applaunch result: pid=%d wait_event=%s exited=%v exit_code=%d err=%v", res.PID, res.WaitEvent, res.Exited, res.ExitCode, lerr)
	return lerr
}

// LaunchRundll is kept as the historical fallback name; it now runs the
// pure-Go steam.exe -applaunch path instead of spawning rundll32.
func LaunchRundll(logf func(string, ...any)) error {
	return LaunchSteamAppLaunch(logf)
}

// WaitForGameProcesses waits until at least one AoE2DE_s.exe is visible or a
// 4341 listener names it. It is retained for diagnostics; launch readiness no
// longer depends on process visibility.
func WaitForGameProcesses(timeout time.Duration) ([]capture.ProcessInfo, time.Time, error) {
	deadline := time.Now().Add(timeout)
	for time.Now().Before(deadline) {
		procs, err := GameProcesses()
		if err == nil && len(procs) > 0 {
			return procs, time.Now().UTC(), nil
		}
		time.Sleep(500 * time.Millisecond)
	}
	return nil, time.Time{}, fmt.Errorf("no AoE2DE_s.exe process appeared within %s", timeout)
}

// WaitForTarget waits until a TCP connection to addr succeeds. A successful
// TCP connect only means something is listening; the caller still waits for
// the mTLS Info RPC to succeed before recording the session.
func WaitForTarget(addr string, timeout time.Duration) (time.Time, error) {
	deadline := time.Now().Add(timeout)
	for time.Now().Before(deadline) {
		if TCPReachable(addr, 750*time.Millisecond) {
			return time.Now().UTC(), nil
		}
		time.Sleep(500 * time.Millisecond)
	}
	return time.Time{}, fmt.Errorf("target %s did not become reachable within %s", addr, timeout)
}

// WaitForTargetClosed waits until the port stops accepting connections.
func WaitForTargetClosed(addr string, timeout time.Duration) error {
	deadline := time.Now().Add(timeout)
	for time.Now().Before(deadline) {
		if !TCPReachable(addr, 500*time.Millisecond) {
			return nil
		}
		time.Sleep(500 * time.Millisecond)
	}
	return fmt.Errorf("target %s is still reachable after %s", addr, timeout)
}
