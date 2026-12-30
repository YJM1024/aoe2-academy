// golaunch is a feasibility prototype for replacing gocade's external
// tasklist/netstat/taskkill/cmd/rundll32 helpers with direct Win32 calls.
//
// It is deliberately conservative: every operation that could change machine
// state (stop, launch) requires --execute, and enum/port/owners/wait are
// read-only. Nothing in this prototype writes to the engine install, Steam, or
// the gocade client tree.
package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"net"
	"os"
	"os/exec"
	"sort"
	"strconv"
	"strings"
	"syscall"
	"time"

	"golang.org/x/sys/windows"

	"golaunch/internal/winproc"
)

const version = "0.1.0-prototype"

type intList []int

func (l *intList) String() string {
	parts := make([]string, 0, len(*l))
	for _, v := range *l {
		parts = append(parts, strconv.Itoa(v))
	}
	return strings.Join(parts, ",")
}

func (l *intList) Set(s string) error {
	n, err := strconv.Atoi(strings.TrimSpace(s))
	if err != nil {
		return err
	}
	*l = append(*l, n)
	return nil
}

func main() {
	if len(os.Args) < 2 {
		usage()
		os.Exit(2)
	}
	cmd, args := os.Args[1], os.Args[2:]
	code := 2
	switch cmd {
	case "enum":
		code = cmdEnum(args)
	case "port":
		code = cmdPort(args)
	case "owners":
		code = cmdOwners(args)
	case "wait":
		code = cmdWait(args)
	case "stop":
		code = cmdStop(args)
	case "launch":
		code = cmdLaunch(args)
	case "resolve":
		code = cmdResolve(args)
	case "selftest":
		code = cmdSelftest(args)
	case "version", "--version":
		fmt.Printf("golaunch %s (prototype; Win32 direct, no tasklist/netstat/taskkill/cmd/rundll32)\n", version)
		code = 0
	case "help", "--help", "-h":
		usage()
		code = 0
	default:
		fmt.Fprintf(os.Stderr, "unknown command %q\n", cmd)
		usage()
	}
	os.Exit(code)
}

func usage() {
	fmt.Fprintf(os.Stderr, `golaunch %s - pure-Go launch/attach feasibility prototype (read-only unless --execute)

Usage:
  golaunch enum    [--probe-pid N ...] [--skip-children] [--skip-paths]
  golaunch port    [--addr 127.0.0.1:4341] [--timeout 1s] [--wait 0s] [--interval 500ms]
  golaunch owners  [--port 4341] [--all-rows]
  golaunch wait    [--addr 127.0.0.1:4341] [--name AoE2DE_s.exe] [--timeout 180s] [--interval 1s] [--port-only]
  golaunch stop    [--name AoE2DE_s.exe] [--pid N ...] [--timeout 20s] [--interval 500ms] [--addr 127.0.0.1:4341] [--skip-port] [--execute]
  golaunch launch  [--method shell|steam-applaunch|direct-exe] [--url steam://rungameid/813780] [--appid 813780]
                   [--steam-exe <path>] [--engine-exe <path>] [--addr 127.0.0.1:4341] [--timeout 180s] [--interval 1s]
                   [--helper-wait 10s] [--kill-spawned-on-timeout] [--allow-existing] [--accept-direct-risk] [--execute]
  golaunch resolve [--steam-exe <path>]
  golaunch selftest  (harmless CreateProcess/ShellExecuteExW proofs on cmd.exe; no Steam, no engine)

Safety:
  enum/port/owners/wait/resolve/selftest never launch or terminate anything.
  stop and launch print a plan and exit 0 without --execute.
  ShellExecuteExW only opens the Steam URL; Steam itself must be running and
  the steam:// handler registered. CreateProcess steam.exe -applaunch is the
  alternative that still depends on the Steam client's IPC. Direct-exe launch
  is guarded by --accept-direct-risk because task-3 saw tier0_s64.dll crashes.
`, version)
}

func printJSON(v any) {
	enc := json.NewEncoder(os.Stdout)
	enc.SetIndent("", "  ")
	enc.SetEscapeHTML(false)
	_ = enc.Encode(v)
}

func nowUTC() string { return time.Now().UTC().Format(time.RFC3339Nano) }

func pidsOf(procs []winproc.Proc) []uint32 {
	out := make([]uint32, 0, len(procs))
	for _, p := range procs {
		out = append(out, p.PID)
	}
	sort.Slice(out, func(i, j int) bool { return out[i] < out[j] })
	return out
}

func newPids(after, before []winproc.Proc) []uint32 {
	seen := map[uint32]bool{}
	for _, p := range before {
		seen[p.PID] = true
	}
	var out []uint32
	for _, p := range after {
		if !seen[p.PID] {
			out = append(out, p.PID)
		}
	}
	sort.Slice(out, func(i, j int) bool { return out[i] < out[j] })
	return out
}

func pidIn(pid uint32, procs []winproc.Proc) bool {
	for _, p := range procs {
		if p.PID == pid {
			return true
		}
	}
	return false
}

func portFromAddr(addr string) (int, error) {
	_, ps, err := net.SplitHostPort(addr)
	if err != nil {
		return 0, err
	}
	return strconv.Atoi(ps)
}

// runTasklistChild replicates gocade's engine.ListProcesses child invocation
// in two modes: gocadeStyle adds HideWindow + CREATE_NO_WINDOW, plain does not.
func runTasklistChild(gocadeStyle bool) map[string]any {
	cmd := exec.Command("tasklist", "/FO", "CSV", "/NH")
	if gocadeStyle {
		cmd.SysProcAttr = &syscall.SysProcAttr{HideWindow: true, CreationFlags: 0x08000000}
	}
	out, err := cmd.CombinedOutput()
	lines := 0
	first := ""
	for _, l := range strings.Split(string(out), "\n") {
		if strings.TrimSpace(l) != "" {
			lines++
			if first == "" {
				first = strings.TrimSpace(l)
			}
		}
	}
	res := map[string]any{"count": lines, "bytes": len(out), "first_line": first}
	if err != nil {
		res["error"] = err.Error()
	}
	return res
}

func cmdEnum(args []string) int {
	fs := flag.NewFlagSet("enum", flag.ContinueOnError)
	var explicit intList
	fs.Var(&explicit, "probe-pid", "PID to probe with OpenProcess (repeatable)")
	skipChildren := fs.Bool("skip-children", false, "skip the child tasklist comparison")
	skipPaths := fs.Bool("skip-paths", false, "do not call QueryFullProcessImageName for every process")
	if err := fs.Parse(args); err != nil {
		return 2
	}
	out := map[string]any{
		"tool": "golaunch " + version, "command": "enum", "utc": nowUTC(),
	}
	selfPID := windows.GetCurrentProcessId()
	procs, terr := winproc.EnumerateToolhelp()
	if terr != nil {
		out["toolhelp_error"] = terr.Error()
	}
	if len(procs) > 0 {
		self := map[string]any{"pid": selfPID}
		if parent, ok := winproc.ParentOf(procs, selfPID); ok {
			self["parent_name"] = parent.Name
			self["parent_pid"] = parent.PID
		}
		out["self"] = self
		out["toolhelp"] = map[string]any{
			"count": len(procs),
			"pids":  pidsOf(procs),
		}
		groups := map[string][]uint32{}
		interesting := []string{"AoE2DE_s.exe", "steam.exe", "steamwebhelper.exe", "explorer.exe", "CaptureAge.exe", "gocade.exe", "gocade-repro.exe", "powershell.exe", "pwsh.exe", "tasklist.exe", "cmd.exe"}
		for _, name := range interesting {
			groups[name] = pidsOf(winproc.FindByName(procs, name))
		}
		out["interesting_pids"] = groups
		if !*skipPaths {
			pathOK, pathFail := 0, 0
			pathErrs := map[string]int{}
			interestingPaths := map[string]string{}
			for _, p := range procs {
				path, err := winproc.ProcessPath(p.PID)
				if err != nil {
					pathFail++
					pathErrs[err.Error()]++
					continue
				}
				pathOK++
				for _, n := range interesting[:6] {
					if strings.EqualFold(p.Name, n) {
						interestingPaths[fmt.Sprintf("%s:%d", p.Name, p.PID)] = path
					}
				}
			}
			out["toolhelp_paths"] = map[string]any{
				"query_ok": pathOK, "query_fail": pathFail, "errors": pathErrs, "interesting": interestingPaths,
			}
		}
	}
	ids, eerr := winproc.EnumerateEnumProcesses()
	if eerr != nil {
		out["enumprocesses_error"] = eerr.Error()
	} else {
		out["enumprocesses"] = map[string]any{"count": len(ids)}
	}
	if inJob, _, jerr := winproc.IsInJob(); jerr != nil {
		out["is_process_in_job"] = map[string]any{"error": jerr.Error()}
	} else {
		out["is_process_in_job"] = map[string]any{"in_job": inJob}
	}
	if !*skipChildren {
		out["tasklist_child"] = map[string]any{
			"plain":               runTasklistChild(false),
			"gocade_style_hidden": runTasklistChild(true),
		}
	}
	rows, rerr := winproc.TCPRows()
	if rerr != nil {
		out["tcp_table_error"] = rerr.Error()
	} else {
		listeners := winproc.ListenersForPort(rows, 4341)
		clients := winproc.ClientsForPort(rows, 4341)
		out["tcp_table"] = map[string]any{
			"rows": len(rows), "listeners_4341": listeners, "clients_4341": clients,
		}
	}
	// OpenProcess probes: target the engine, Steam, explorer, self, plus
	// explicit PIDs. Opening with PROCESS_TERMINATE only takes a handle and
	// closes it; no process is terminated by "enum".
	type probeTarget struct {
		PID    uint32 `json:"pid"`
		Label  string `json:"label"`
		Source string `json:"source"`
		Name   string `json:"name,omitempty"`
	}
	var targets []probeTarget
	seen := map[uint32]bool{}
	add := func(pid uint32, label, source string) {
		if pid == 0 || seen[pid] {
			return
		}
		seen[pid] = true
		name := ""
		for _, p := range procs {
			if p.PID == pid {
				name = p.Name
				break
			}
		}
		targets = append(targets, probeTarget{PID: pid, Label: label, Source: source, Name: name})
	}
	if len(procs) > 0 {
		for _, p := range winproc.FindByName(procs, "AoE2DE_s.exe") {
			add(p.PID, "engine", "toolhelp-name")
		}
		for _, l := range winproc.ListenersForPort(rows, 4341) {
			add(l.PID, "engine-listener-owner", "GetExtendedTcpTable")
		}
		for _, p := range winproc.FindByName(procs, "steam.exe") {
			add(p.PID, "steam", "toolhelp-name")
		}
		for _, p := range winproc.FindByName(procs, "explorer.exe") {
			add(p.PID, "explorer", "toolhelp-name")
			break
		}
	}
	add(selfPID, "self", "GetCurrentProcessId")
	for _, v := range explicit {
		add(uint32(v), "explicit", "--probe-pid")
	}
	accesses := []struct {
		name   string
		access uint32
	}{
		{"PROCESS_QUERY_LIMITED_INFORMATION", windows.PROCESS_QUERY_LIMITED_INFORMATION},
		{"PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE", windows.PROCESS_QUERY_LIMITED_INFORMATION | windows.SYNCHRONIZE},
		{"PROCESS_TERMINATE", windows.PROCESS_TERMINATE},
		{"PROCESS_TERMINATE|SYNCHRONIZE|PROCESS_QUERY_LIMITED_INFORMATION", windows.PROCESS_TERMINATE | windows.SYNCHRONIZE | windows.PROCESS_QUERY_LIMITED_INFORMATION},
	}
	probeOut := make([]map[string]any, 0, len(targets))
	for _, t := range targets {
		item := map[string]any{"pid": t.PID, "label": t.Label, "source": t.Source, "name": t.Name}
		path, perr := winproc.ProcessPath(t.PID)
		if perr != nil {
			item["path_error"] = perr.Error()
		} else {
			item["path"] = path
		}
		var probes []map[string]any
		for _, a := range accesses {
			p := map[string]any{"access": a.name}
			if err := winproc.ProbeOpen(t.PID, a.access); err != nil {
				p["ok"] = false
				p["error"] = err.Error()
			} else {
				p["ok"] = true
			}
			probes = append(probes, p)
		}
		item["probes"] = probes
		probeOut = append(probeOut, item)
	}
	out["open_process_probes"] = probeOut
	out["token_and_job"] = winproc.TokenAndJobFacts()
	out["note"] = "enum is read-only: OpenProcess probes open and close handles; TerminateProcess is never called"
	printJSON(out)
	if terr != nil || rerr != nil {
		return 1
	}
	return 0
}

func cmdPort(args []string) int {
	fs := flag.NewFlagSet("port", flag.ContinueOnError)
	addr := fs.String("addr", "127.0.0.1:4341", "TCP address to test")
	timeout := fs.Duration("timeout", time.Second, "per-attempt dial timeout")
	wait := fs.Duration("wait", 0, "keep polling up to this long")
	interval := fs.Duration("interval", 500*time.Millisecond, "poll interval")
	if err := fs.Parse(args); err != nil {
		return 2
	}
	start := time.Now()
	out := map[string]any{"tool": "golaunch " + version, "command": "port", "utc": nowUTC(), "addr": *addr}
	var attempts []map[string]any
	reachable := false
	for {
		at := time.Now()
		ok, errStr := winproc.Dial(*addr, *timeout)
		attempt := map[string]any{"utc": at.UTC().Format(time.RFC3339Nano), "elapsed_ms": time.Since(start).Milliseconds(), "reachable": ok}
		if errStr != "" {
			attempt["error"] = errStr
		}
		attempts = append(attempts, attempt)
		if ok {
			reachable = true
			break
		}
		if *wait <= 0 || time.Since(start) >= *wait {
			break
		}
		sleep := *interval
		if remain := *wait - time.Since(start); sleep > remain {
			sleep = remain
		}
		time.Sleep(sleep)
	}
	out["reachable"] = reachable
	out["elapsed_ms"] = time.Since(start).Milliseconds()
	out["attempts"] = attempts
	printJSON(out)
	if reachable {
		return 0
	}
	return 1
}

func cmdOwners(args []string) int {
	fs := flag.NewFlagSet("owners", flag.ContinueOnError)
	port := fs.Int("port", 4341, "local/remote port to inspect")
	all := fs.Bool("all-rows", false, "print every IPv4 TCP row")
	if err := fs.Parse(args); err != nil {
		return 2
	}
	out := map[string]any{"tool": "golaunch " + version, "command": "owners", "utc": nowUTC(), "port": *port}
	rows, err := winproc.TCPRows()
	if err != nil {
		out["error"] = err.Error()
		printJSON(out)
		return 1
	}
	out["rows_total"] = len(rows)
	out["listeners"] = winproc.ListenersForPort(rows, *port)
	out["clients"] = winproc.ClientsForPort(rows, *port)
	if *all {
		out["all_rows"] = rows
	}
	out["method"] = "iphlpapi!GetExtendedTcpTable(AF_INET, TCP_TABLE_OWNER_PID_ALL) via syscall; no netstat child"
	printJSON(out)
	return 0
}

func cmdWait(args []string) int {
	fs := flag.NewFlagSet("wait", flag.ContinueOnError)
	addr := fs.String("addr", "127.0.0.1:4341", "engine TCP address")
	name := fs.String("name", winproc.EngineExe, "engine image name to look for")
	timeout := fs.Duration("timeout", 180*time.Second, "overall timeout")
	interval := fs.Duration("interval", time.Second, "poll interval")
	portOnly := fs.Bool("port-only", false, "ready as soon as the TCP port accepts a connection; do not require process visibility")
	dialTimeout := fs.Duration("dial-timeout", 750*time.Millisecond, "per-attempt dial timeout")
	if err := fs.Parse(args); err != nil {
		return 2
	}
	port, err := portFromAddr(*addr)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		return 2
	}
	start := time.Now()
	out := map[string]any{"tool": "golaunch " + version, "command": "wait", "utc": nowUTC(), "addr": *addr, "name": *name, "port_only": *portOnly}
	var timeline []map[string]any
	var firstEngine, firstListener, firstReach string
	var enginePids []uint32
	var listeners []winproc.TCPOwnerRow
	reachable := false
	event := func(at time.Time, s string) {
		timeline = append(timeline, map[string]any{"utc": at.UTC().Format(time.RFC3339Nano), "elapsed_ms": time.Since(start).Milliseconds(), "event": s})
	}
	for {
		now := time.Now()
		procs, perr := winproc.EnumerateToolhelp()
		if perr == nil {
			pri := winproc.FindByName(procs, *name)
			pids := pidsOf(pri)
			if firstEngine == "" && len(pids) > 0 {
				firstEngine = now.UTC().Format(time.RFC3339Nano)
				event(now, fmt.Sprintf("engine process seen: %v", pids))
			}
			enginePids = pids
		}
		rows, rerr := winproc.TCPRows()
		if rerr == nil {
			ls := winproc.ListenersForPort(rows, port)
			if firstListener == "" && len(ls) > 0 {
				firstListener = now.UTC().Format(time.RFC3339Nano)
				event(now, fmt.Sprintf("listener on %d seen: owner pids=%v", port, listenerPids(ls)))
			}
			listeners = ls
		}
		ok, _ := winproc.Dial(*addr, *dialTimeout)
		if ok && firstReach == "" {
			firstReach = now.UTC().Format(time.RFC3339Nano)
			event(now, "tcp connect succeeded to "+*addr)
		}
		reachable = ok
		ready := reachable && (*portOnly || len(enginePids) > 0)
		if ready || time.Since(start) >= *timeout {
			break
		}
		sleep := *interval
		if remain := *timeout - time.Since(start); sleep > remain {
			sleep = remain
		}
		time.Sleep(sleep)
	}
	ready := reachable && (*portOnly || len(enginePids) > 0)
	out["ready"] = ready
	out["reachable"] = reachable
	out["engine_pids"] = enginePids
	out["listeners"] = listeners
	out["first_engine_seen_utc"] = firstEngine
	out["first_listener_seen_utc"] = firstListener
	out["first_reachable_utc"] = firstReach
	out["elapsed_ms"] = time.Since(start).Milliseconds()
	out["timeline"] = timeline
	printJSON(out)
	if ready {
		return 0
	}
	return 1
}

func listenerPids(rows []winproc.TCPOwnerRow) []uint32 {
	seen := map[uint32]bool{}
	var out []uint32
	for _, r := range rows {
		if !seen[r.PID] {
			seen[r.PID] = true
			out = append(out, r.PID)
		}
	}
	sort.Slice(out, func(i, j int) bool { return out[i] < out[j] })
	return out
}

func cmdStop(args []string) int {
	fs := flag.NewFlagSet("stop", flag.ContinueOnError)
	names := fs.String("name", winproc.EngineExe, "comma-separated image names to stop")
	var pids intList
	fs.Var(&pids, "pid", "explicit PID to stop (repeatable)")
	execute := fs.Bool("execute", false, "actually call OpenProcess+TerminateProcess; without it only print the plan")
	timeout := fs.Duration("timeout", 20*time.Second, "how long to wait for the targets to disappear")
	interval := fs.Duration("interval", 500*time.Millisecond, "poll interval")
	addr := fs.String("addr", "127.0.0.1:4341", "check that this port stops accepting connections")
	skipPort := fs.Bool("skip-port", false, "do not wait for the port to close")
	if err := fs.Parse(args); err != nil {
		return 2
	}
	var nameList []string
	for _, n := range strings.Split(*names, ",") {
		if s := strings.TrimSpace(n); s != "" {
			nameList = append(nameList, s)
		}
	}
	var pidList []uint32
	for _, v := range pids {
		if v > 0 {
			pidList = append(pidList, uint32(v))
		}
	}
	// In a Low-integrity DSH workspace Toolhelp cannot see the Medium-integrity
	// engine. The 4341 listener owner from GetExtendedTcpTable is the reliable
	// PID source, and StopProcesses verifies the image path before terminating.
	wantEngine := false
	for _, n := range nameList {
		if strings.EqualFold(n, winproc.EngineExe) {
			wantEngine = true
		}
	}
	if wantEngine {
		if port, perr := portFromAddr(*addr); perr == nil {
			if rows, rerr := winproc.TCPRows(); rerr == nil {
				for _, l := range winproc.ListenersForPort(rows, port) {
					if l.PID > 0 {
						pidList = append(pidList, l.PID)
					}
				}
			}
		}
	}
	out := map[string]any{"tool": "golaunch " + version, "command": "stop", "utc": nowUTC(), "execute": *execute, "names": nameList, "explicit_pids": pidList}
	start := time.Now()
	res, err := winproc.StopProcesses(nameList, pidList, *execute, *timeout, *interval)
	if err != nil {
		out["error"] = err.Error()
		printJSON(out)
		return 1
	}
	out["stop"] = map[string]any{
		"before": res.Before, "targets": res.Targets, "attempts": res.Attempts,
		"after": res.After, "remaining": res.Remaining, "executed": res.Executed, "timed_out": res.TimedOut,
	}
	if !*execute {
		out["status"] = "plan_only"
		out["note"] = "no process was opened or terminated; rerun with --execute to act"
		printJSON(out)
		return 0
	}
	if len(res.Targets) == 0 {
		// Nothing matched in Toolhelp or the TCP listener table. Return
		// immediately; do not wait for a port that nobody is closing.
		out["status"] = "nothing_to_stop"
		out["note"] = "no Toolhelp name match and no 4341 listener owner; nothing was touched"
		printJSON(out)
		return 0
	}
	portClosed := true
	var closedAt string
	if !*skipPort {
		deadline := time.Now().Add(*timeout)
		for {
			ok, _ := winproc.Dial(*addr, 500*time.Millisecond)
			if !ok {
				closedAt = nowUTC()
				break
			}
			if time.Now().After(deadline) {
				portClosed = false
				break
			}
			time.Sleep(*interval)
		}
	}
	out["port_closed"] = portClosed
	out["port_closed_utc"] = closedAt
	out["elapsed_ms"] = time.Since(start).Milliseconds()
	if res.TimedOut || !portClosed || len(res.Targets) == 0 {
		if len(res.Targets) == 0 {
			out["status"] = "nothing_to_stop"
			printJSON(out)
			return 0
		}
		out["status"] = "incomplete"
		printJSON(out)
		return 1
	}
	out["status"] = "stopped"
	printJSON(out)
	return 0
}

func cmdResolve(args []string) int {
	fs := flag.NewFlagSet("resolve", flag.ContinueOnError)
	steamExe := fs.String("steam-exe", "", "override steam.exe path")
	if err := fs.Parse(args); err != nil {
		return 2
	}
	out := map[string]any{"tool": "golaunch " + version, "command": "resolve", "utc": nowUTC()}
	info, err := winproc.ResolveSteamExe(*steamExe)
	if err != nil {
		out["steam_error"] = err.Error()
	} else {
		out["steam"] = info
		if exe, eerr := winproc.EngineExeFromSteam(info.Path); eerr == nil {
			out["engine_exe"] = exe
		} else {
			out["engine_error"] = eerr.Error()
		}
	}
	out["steam_url"] = winproc.SteamURL
	printJSON(out)
	if err != nil {
		return 1
	}
	return 0
}

func cmdLaunch(args []string) int {
	fs := flag.NewFlagSet("launch", flag.ContinueOnError)
	method := fs.String("method", winproc.LaunchShell, "shell | steam-applaunch | direct-exe")
	url := fs.String("url", winproc.SteamURL, "Steam URL for --method shell")
	appid := fs.String("appid", winproc.SteamApp, "Steam app id for --method steam-applaunch")
	steamExeFlag := fs.String("steam-exe", "", "override steam.exe path (default: registry)")
	engineExeFlag := fs.String("engine-exe", "", "override AoE2DE_s.exe path for --method direct-exe")
	addr := fs.String("addr", "127.0.0.1:4341", "engine TCP address to wait for")
	timeout := fs.Duration("timeout", 180*time.Second, "how long to wait for the engine port")
	interval := fs.Duration("interval", time.Second, "poll interval")
	helperWait := fs.Duration("helper-wait", 10*time.Second, "how long to wait for a spawned shell handler/steam helper to exit before polling")
	dialTimeout := fs.Duration("dial-timeout", 750*time.Millisecond, "per-attempt dial timeout")
	execute := fs.Bool("execute", false, "actually launch; without it only print the plan")
	allowExisting := fs.Bool("allow-existing", false, "launch even though an AoE2DE_s.exe process exists without a listener")
	acceptDirectRisk := fs.Bool("accept-direct-risk", false, "required for --method direct-exe (known tier0_s64.dll overlay crash)")
	killSpawned := fs.Bool("kill-spawned-on-timeout", false, "terminate the steam.exe helper / shell URL handler this run spawned if it is still alive after --helper-wait (only when the real Steam client is already running)")
	if err := fs.Parse(args); err != nil {
		return 2
	}
	port, err := portFromAddr(*addr)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		return 2
	}
	start := time.Now()
	out := map[string]any{"tool": "golaunch " + version, "command": "launch", "utc": nowUTC(), "method": *method, "addr": *addr, "execute": *execute}
	var timeline []map[string]any
	event := func(s string) {
		timeline = append(timeline, map[string]any{"utc": nowUTC(), "elapsed_ms": time.Since(start).Milliseconds(), "event": s})
	}
	beforeProcs, terr := winproc.EnumerateToolhelp()
	if terr != nil {
		out["error"] = "process snapshot failed: " + terr.Error()
		printJSON(out)
		return 1
	}
	beforeEngine := winproc.FindByName(beforeProcs, winproc.EngineExe)
	beforeSteam := winproc.FindByName(beforeProcs, "steam.exe")
	rows, rerr := winproc.TCPRows()
	var beforeListeners []winproc.TCPOwnerRow
	if rerr == nil {
		beforeListeners = winproc.ListenersForPort(rows, port)
	}
	reachableBefore, dialErrBefore := winproc.Dial(*addr, *dialTimeout)
	out["before"] = map[string]any{
		"engine_pids": pidsOf(beforeEngine), "steam_pids": pidsOf(beforeSteam),
		"listeners": beforeListeners, "port_reachable": reachableBefore, "dial_error": dialErrBefore,
	}
	if reachableBefore {
		out["status"] = "already_listening"
		out["launched"] = false
		out["note"] = "engine port is already reachable; attach to it instead of launching another engine"
		printJSON(out)
		return 0
	}
	if len(beforeEngine) > 0 && !*allowExisting {
		out["status"] = "engine_process_without_listener"
		out["launched"] = false
		out["error"] = fmt.Sprintf("AoE2DE_s.exe is already running (%v) but %s is not reachable; wait, or stop it first", pidsOf(beforeEngine), *addr)
		printJSON(out)
		return 3
	}
	// Resolve everything that can be resolved before any process is started.
	var steamInfo winproc.SteamExeInfo
	var enginePath string
	switch *method {
	case winproc.LaunchShell:
		out["plan"] = map[string]any{"action": "ShellExecuteExW(open, " + *url + ")", "depends_on": "running Steam client + registered steam:// handler"}
	case winproc.LaunchSteam:
		steamInfo, err = winproc.ResolveSteamExe(*steamExeFlag)
		if err != nil {
			out["status"] = "steam_lookup_failed"
			out["error"] = err.Error()
			printJSON(out)
			return 1
		}
		out["steam"] = steamInfo
		out["plan"] = map[string]any{"action": "CreateProcessW(\"" + steamInfo.Path + "\" -applaunch " + *appid + ")", "depends_on": "Steam client; -applaunch signals the primary Steam via its IPC"}
	case winproc.LaunchDirectExe:
		if !*acceptDirectRisk {
			out["status"] = "refused_direct_exe"
			out["error"] = "direct AoE2DE_s.exe launch crashed in Steam overlay tier0_s64.dll in task-3 baseline; pass --accept-direct-risk to override"
			printJSON(out)
			return 2
		}
		if *engineExeFlag != "" {
			enginePath = *engineExeFlag
		} else {
			steamInfo, err = winproc.ResolveSteamExe(*steamExeFlag)
			if err == nil {
				enginePath, err = winproc.EngineExeFromSteam(steamInfo.Path)
			}
			if err != nil {
				out["status"] = "engine_lookup_failed"
				out["error"] = err.Error()
				printJSON(out)
				return 1
			}
		}
		out["plan"] = map[string]any{"action": "CreateProcessW(\"" + enginePath + "\")", "warning": "known Steam overlay crash tier0_s64.dll on this machine; no arguments like -applaunch"}
	default:
		out["status"] = "bad_method"
		out["error"] = "unknown --method " + *method
		printJSON(out)
		return 2
	}
	if !*execute {
		out["status"] = "plan_only"
		out["note"] = "no process was started; rerun with --execute to launch"
		printJSON(out)
		return 0
	}
	// Execute the launch call.
	var spawned *winproc.ChildProcess
	var spawnedPID uint32
	switch *method {
	case winproc.LaunchShell:
		event("calling ShellExecuteExW(open, " + *url + ")")
		sr, serr := winproc.ShellExecuteURL(*url, "open", int32(windows.SW_SHOWNORMAL), *helperWait, *killSpawned)
		out["shell_execute"] = sr
		if serr != nil {
			out["status"] = "shell_execute_failed"
			out["error"] = serr.Error()
			printJSON(out)
			return 1
		}
		event(fmt.Sprintf("ShellExecuteExW success=%v hProcess=%v exited=%v exitCode=%d", sr.Success, sr.HasProcess, sr.ProcessExited, sr.ExitCode))
	case winproc.LaunchSteam:
		event("calling CreateProcessW " + steamInfo.Path + " -applaunch " + *appid)
		sr, child, serr := winproc.LaunchSteamAppLaunch(steamInfo.Path, *appid, *helperWait, *killSpawned)
		sr.SteamSource = steamInfo.Source
		out["steam_launch"] = sr
		if child != nil {
			spawned = child
			spawnedPID = child.PID
		}
		if serr != nil {
			out["status"] = "create_process_failed"
			out["error"] = serr.Error()
			printJSON(out)
			return 1
		}
		event(fmt.Sprintf("steam.exe helper pid=%d wait_event=%s exited=%v exit_code=%d terminated=%v", sr.PID, sr.WaitEvent, sr.Exited, sr.ExitCode, sr.Terminated))
	case winproc.LaunchDirectExe:
		event("calling CreateProcessW " + enginePath)
		pid, child, derr := winproc.LaunchDirect(enginePath, "")
		if derr != nil {
			out["status"] = "create_process_failed"
			out["error"] = derr.Error()
			printJSON(out)
			return 1
		}
		spawned = child
		spawnedPID = pid
		out["direct_launch"] = map[string]any{"pid": pid, "engine_exe": enginePath, "warning": "known Steam overlay crash tier0_s64.dll on this machine"}
		event(fmt.Sprintf("direct engine pid=%d", pid))
	}
	launchCallDone := time.Now()
	// Poll for the port; process visibility is reported but not required.
	firstEngineSeen := ""
	var enginePidsAfter []uint32
	var steamPidsAfter []uint32
	var listenersAfter []winproc.TCPOwnerRow
	var firstListener string
	var reachableAt string
	reachable := false
	helperExit := ""
	for {
		now := time.Now()
		procs, _ := winproc.EnumerateToolhelp()
		enginePidsAfter = pidsOf(winproc.FindByName(procs, winproc.EngineExe))
		steamPidsAfter = pidsOf(winproc.FindByName(procs, "steam.exe"))
		if firstEngineSeen == "" && len(enginePidsAfter) > 0 {
			firstEngineSeen = now.UTC().Format(time.RFC3339Nano)
			event(fmt.Sprintf("engine process seen: pids=%v", enginePidsAfter))
		}
		rows2, err2 := winproc.TCPRows()
		if err2 == nil {
			listenersAfter = winproc.ListenersForPort(rows2, port)
			if firstListener == "" && len(listenersAfter) > 0 {
				firstListener = now.UTC().Format(time.RFC3339Nano)
				event(fmt.Sprintf("listener on %d seen: owner pids=%v", port, listenerPids(listenersAfter)))
			}
		}
		ok, _ := winproc.Dial(*addr, *dialTimeout)
		if ok && reachableAt == "" {
			reachableAt = now.UTC().Format(time.RFC3339Nano)
			event("tcp connect succeeded to " + *addr)
		}
		reachable = ok
		if spawned != nil {
			exited, code, werr := spawned.Wait(0)
			if werr == nil && exited {
				helperExit = fmt.Sprintf("pid=%d exited=true exit_code=%d", spawned.PID, code)
				event("spawned helper " + helperExit)
				spawned.Close()
				spawned = nil
			}
		}
		if reachable || time.Since(start) >= *timeout {
			break
		}
		time.Sleep(*interval)
	}
	stillRunningSpawned := uint32(0)
	if spawned != nil {
		stillRunningSpawned = spawned.PID
		spawned.Close()
		spawned = nil
	}
	out["after"] = map[string]any{
		"engine_pids": enginePidsAfter, "steam_pids": steamPidsAfter,
		"new_steam_pids": newPids(winproc.FindByName(mustProcs(), "steam.exe"), beforeSteam),
		"listeners":      listenersAfter, "port_reachable": reachable,
	}
	out["first_engine_seen_utc"] = firstEngineSeen
	out["first_listener_seen_utc"] = firstListener
	out["first_reachable_utc"] = reachableAt
	out["launch_call_ms"] = launchCallDone.Sub(start).Milliseconds()
	out["elapsed_ms"] = time.Since(start).Milliseconds()
	out["spawned_helper_pid"] = spawnedPID
	out["spawned_helper_exit"] = helperExit
	out["spawned_helper_still_running_pid"] = stillRunningSpawned
	out["timeline"] = timeline
	out["launched"] = true
	switch {
	case reachable:
		out["status"] = "port_reachable"
		out["note"] = "TCP connect to the engine port succeeded; this prototype does not perform the mTLS Info handshake, so production must retry Info before treating the engine as ready"
		if len(enginePidsAfter) == 0 && len(listenersAfter) > 0 {
			out["note"] = out["note"].(string) + "; engine process was not visible in this context but the listener owner PID is known from GetExtendedTcpTable"
		}
		printJSON(out)
		return 0
	case len(enginePidsAfter) > 0 || len(listenersAfter) > 0:
		out["status"] = "engine_starting_no_port_yet"
		out["error"] = fmt.Sprintf("engine process/listener appeared but %s did not accept a TCP connection within %s", *addr, *timeout)
		printJSON(out)
		return 1
	default:
		out["status"] = "launch_timeout"
		out["error"] = fmt.Sprintf("no engine process or 4341 port appeared within %s after %s", *timeout, *method)
		printJSON(out)
		return 1
	}
}

func mustProcs() []winproc.Proc {
	p, _ := winproc.EnumerateToolhelp()
	return p
}

func cmdSelftest(args []string) int {
	fs := flag.NewFlagSet("selftest", flag.ContinueOnError)
	addr := fs.String("addr", "127.0.0.1:4341", "address for the informational TCP dial check")
	if err := fs.Parse(args); err != nil {
		return 2
	}
	out := map[string]any{"tool": "golaunch " + version, "command": "selftest", "utc": nowUTC()}
	required := true
	th, therr := winproc.EnumerateToolhelp()
	t1 := map[string]any{"test": "CreateToolhelp32Snapshot + Process32First/Next", "ok": therr == nil && len(th) > 0, "count": len(th)}
	if therr != nil {
		t1["error"] = therr.Error()
	}
	out["toolhelp"] = t1
	required = required && t1["ok"].(bool)
	ids, eerr := winproc.EnumerateEnumProcesses()
	t2 := map[string]any{"test": "psapi!EnumProcesses", "ok": eerr == nil && len(ids) > 0, "count": len(ids)}
	if eerr != nil {
		t2["error"] = eerr.Error()
	}
	out["enumprocesses"] = t2
	required = required && t2["ok"].(bool)
	rows, rerr := winproc.TCPRows()
	t3 := map[string]any{"test": "iphlpapi!GetExtendedTcpTable(AF_INET, OWNER_PID_ALL)", "ok": rerr == nil && len(rows) > 0, "count": len(rows)}
	if rerr != nil {
		t3["error"] = rerr.Error()
	} else {
		t3["listeners_4341"] = winproc.ListenersForPort(rows, 4341)
	}
	out["tcp_table"] = t3
	required = required && t3["ok"].(bool)
	cp := winproc.SelfTestCreateProcess()
	out["create_process"] = cp
	required = required && cp["ok"].(bool)
	se := winproc.SelfTestShellExecute()
	out["shell_execute"] = se
	required = required && se["ok"].(bool)
	term := winproc.SelfTestTerminateChild()
	out["terminate_child"] = term
	required = required && term["ok"].(bool)
	selfErr := winproc.ProbeOpen(windows.GetCurrentProcessId(), windows.PROCESS_QUERY_LIMITED_INFORMATION)
	t6 := map[string]any{"test": "OpenProcess(self, PROCESS_QUERY_LIMITED_INFORMATION)", "ok": selfErr == nil}
	if selfErr != nil {
		t6["error"] = selfErr.Error()
	}
	out["open_self"] = t6
	required = required && t6["ok"].(bool)
	ok, derr := winproc.Dial(*addr, time.Second)
	dial := map[string]any{"test": "net.DialTimeout(" + *addr + ")", "reachable": ok, "informational": true}
	if derr != "" {
		dial["error"] = derr
	}
	out["dial"] = dial
	out["ok"] = required
	out["note"] = "selftest never launches Steam, the engine, or terminates any pre-existing process; CreateProcess/ShellExecuteExW/TerminateProcess are proven on hidden cmd.exe child processes created by this run only"
	printJSON(out)
	if required {
		return 0
	}
	return 1
}
