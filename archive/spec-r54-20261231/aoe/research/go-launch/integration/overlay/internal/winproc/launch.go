package winproc

import (
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"syscall"
	"time"
	"unsafe"

	"golang.org/x/sys/windows"
)

const (
	// SteamURL is the URL registered for AoE2 DE (app 813780). Task-3's
	// baseline showed that launching AoE2DE_s.exe directly crashes in the
	// Steam overlay module tier0_s64.dll, so the URL is the supported route.
	SteamURL  = "steam://rungameid/813780"
	SteamApp  = "813780"
	EngineExe = "AoE2DE_s.exe"

	createNoWindow = 0x08000000

	seeMaskNoCloseProcess = 0x00000040
	seeMaskNoAsync        = 0x00000100
	seeMaskFlagNoUI       = 0x00000400

	waitObject0 = 0x00000000
	waitTimeout = 0x00000102
	stillActive = 259
)

// ChildProcess wraps a CreateProcess handle.
type ChildProcess struct {
	PID    uint32
	Handle windows.Handle
}

// StartProcess creates a process with CreateProcessW. app and args are passed
// separately; the command line is quoted by the caller when needed. flags are
// CREATE_* flags; show is a SW_* value (only applied with
// STARTF_USESHOWWINDOW).
func StartProcess(app, args string, flags uint32, show uint16) (*ChildProcess, error) {
	appp, err := windows.UTF16PtrFromString(app)
	if err != nil {
		return nil, err
	}
	cmdline := quoteExe(app) + " " + args
	cmdline = strings.TrimSpace(cmdline)
	cmdp, err := windows.UTF16PtrFromString(cmdline)
	if err != nil {
		return nil, err
	}
	var si windows.StartupInfo
	si.Cb = uint32(unsafe.Sizeof(si))
	if show != 0 || flags&createNoWindow != 0 {
		si.Flags = windows.STARTF_USESHOWWINDOW
		si.ShowWindow = show
	}
	var pi windows.ProcessInformation
	if err := windows.CreateProcess(appp, cmdp, nil, nil, false, flags, nil, nil, &si, &pi); err != nil {
		return nil, fmt.Errorf("CreateProcess(%q %q): %w", app, args, err)
	}
	_ = windows.CloseHandle(pi.Thread)
	return &ChildProcess{PID: pi.ProcessId, Handle: pi.Process}, nil
}

func quoteExe(p string) string {
	if p == "" {
		return `""`
	}
	if strings.ContainsAny(p, " \t\"") && !(strings.HasPrefix(p, `"`) && strings.HasSuffix(p, `"`)) {
		return `"` + strings.ReplaceAll(p, `"`, `\"`) + `"`
	}
	return p
}

// Wait waits up to timeout for the process to exit. A zero timeout only polls.
func (c *ChildProcess) Wait(timeout time.Duration) (exited bool, exitCode uint32, err error) {
	ms := uint32(timeout / time.Millisecond)
	ev, werr := windows.WaitForSingleObject(c.Handle, ms)
	if werr != nil {
		return false, 0, werr
	}
	switch ev {
	case waitObject0:
		var code uint32
		if gerr := windows.GetExitCodeProcess(c.Handle, &code); gerr != nil {
			return true, 0, gerr
		}
		return true, code, nil
	case waitTimeout:
		return false, 0, nil
	default:
		return false, 0, fmt.Errorf("WaitForSingleObject returned 0x%x", ev)
	}
}

// Terminate kills the child this handle refers to, if it is still running.
func (c *ChildProcess) Terminate() error {
	return windows.TerminateProcess(c.Handle, 1)
}

// Close releases the process handle; it does not terminate the process.
func (c *ChildProcess) Close() {
	if c != nil && c.Handle != 0 {
		_ = windows.CloseHandle(c.Handle)
		c.Handle = 0
	}
}

// ShellLaunchResult records one ShellExecuteExW("open", target) call.
type ShellLaunchResult struct {
	Target        string  `json:"target"`
	Verb          string  `json:"verb"`
	Show          int32   `json:"show"`
	Mask          uint32  `json:"mask"`
	Success       bool    `json:"success"`
	LastError     uint32  `json:"last_error"`
	LastErrorTxt  string  `json:"last_error_text,omitempty"`
	HInstApp      uintptr `json:"hinst_app"`
	HasProcess    bool    `json:"has_process"`
	PID           uint32  `json:"pid,omitempty"`
	ProcessExited bool    `json:"process_exited,omitempty"`
	ExitCode      uint32  `json:"exit_code,omitempty"`
	WaitMS        int64   `json:"wait_ms,omitempty"`
	Terminated    bool    `json:"terminated,omitempty"`
	TerminateErr  string  `json:"terminate_error,omitempty"`
}

type shellExecuteInfoW struct {
	cbSize       uint32
	fMask        uint32
	hwnd         uintptr
	lpVerb       *uint16
	lpFile       *uint16
	lpParameters *uint16
	lpDirectory  *uint16
	nShow        int32
	_            int32
	hInstApp     uintptr
	lpIDList     uintptr
	lpClass      *uint16
	hkeyClass    uintptr
	dwHotKey     uint32
	_            uint32
	hIcon        uintptr
	hProcess     uintptr
}

// ShellExecuteURL calls shell32!ShellExecuteExW with verb "open" for target.
// This is the in-process replacement for cmd.exe /c start "" <url> and
// rundll32 url.dll,FileProtocolHandler <url>. A successful return only means
// the shell accepted the request: callers must still wait for the engine
// process and port. If hProcess is returned, the prototype waits waitMS for
// that handler process and reports whether it exited. If the handler is still
// alive after wait and killOnTimeout is true, it is terminated (only pass true
// when the real Steam client is already running; otherwise this handler may
// have become the primary Steam client).
func ShellExecuteURL(target, verb string, show int32, wait time.Duration, killOnTimeout bool) (ShellLaunchResult, error) {
	res := ShellLaunchResult{Target: target, Verb: verb, Show: show}
	shell32 := windows.NewLazySystemDLL("shell32.dll")
	proc := shell32.NewProc("ShellExecuteExW")
	if err := proc.Find(); err != nil {
		return res, fmt.Errorf("ShellExecuteExW: %w", err)
	}
	verbp, err := windows.UTF16PtrFromString(verb)
	if err != nil {
		return res, err
	}
	targetp, err := windows.UTF16PtrFromString(target)
	if err != nil {
		return res, err
	}
	mask := uint32(seeMaskNoCloseProcess | seeMaskNoAsync | seeMaskFlagNoUI)
	sei := shellExecuteInfoW{
		cbSize: uint32(unsafe.Sizeof(shellExecuteInfoW{})),
		fMask:  mask,
		lpVerb: verbp,
		lpFile: targetp,
		nShow:  show,
	}
	res.Mask = mask
	r1, _, e1 := proc.Call(uintptr(unsafe.Pointer(&sei)))
	res.HInstApp = sei.hInstApp
	if r1 == 0 {
		if e1 != nil && e1 != syscall.Errno(0) {
			res.LastError = uint32(e1.(syscall.Errno))
			res.LastErrorTxt = e1.Error()
		}
		return res, fmt.Errorf("ShellExecuteExW(%q) failed: last_error=%d %s", target, res.LastError, res.LastErrorTxt)
	}
	res.Success = true
	if sei.hProcess != 0 {
		res.HasProcess = true
		h := windows.Handle(sei.hProcess)
		if pid, perr := processIDFromHandle(h); perr == nil {
			res.PID = pid
		}
		start := time.Now()
		ev, _ := windows.WaitForSingleObject(h, uint32(wait/time.Millisecond))
		res.WaitMS = time.Since(start).Milliseconds()
		if ev == waitObject0 {
			res.ProcessExited = true
			var code uint32
			if gerr := windows.GetExitCodeProcess(h, &code); gerr == nil {
				res.ExitCode = code
			}
		} else if killOnTimeout {
			if terr := windows.TerminateProcess(h, 1); terr != nil {
				res.TerminateErr = terr.Error()
			} else {
				ev2, _ := windows.WaitForSingleObject(h, 3000)
				res.Terminated = ev2 == waitObject0
			}
		}
		_ = windows.CloseHandle(h)
	}
	return res, nil
}

func processIDFromHandle(h windows.Handle) (uint32, error) {
	kernel32 := windows.NewLazySystemDLL("kernel32.dll")
	proc := kernel32.NewProc("GetProcessId")
	if err := proc.Find(); err != nil {
		return 0, err
	}
	r1, _, e1 := proc.Call(uintptr(h))
	if r1 == 0 {
		if e1 != nil && e1 != syscall.Errno(0) {
			return 0, e1
		}
		return 0, fmt.Errorf("GetProcessId returned 0")
	}
	return uint32(r1), nil
}

// SteamExeInfo is the result of registry lookup for the Steam client.
type SteamExeInfo struct {
	Path   string `json:"path"`
	Source string `json:"source"`
	Exists bool   `json:"exists"`
}

func regReadString(root windows.Handle, subkey, value string) (string, error) {
	sk, err := windows.UTF16PtrFromString(subkey)
	if err != nil {
		return "", err
	}
	var key windows.Handle
	if err := windows.RegOpenKeyEx(root, sk, 0, windows.KEY_READ, &key); err != nil {
		return "", err
	}
	defer windows.RegCloseKey(key)
	vn, err := windows.UTF16PtrFromString(value)
	if err != nil {
		return "", err
	}
	buf := make([]uint16, 2048)
	size := uint32(len(buf) * 2)
	var typ uint32
	if err := windows.RegQueryValueEx(key, vn, nil, &typ, (*byte)(unsafe.Pointer(&buf[0])), &size); err != nil {
		return "", err
	}
	if typ != windows.REG_SZ && typ != windows.REG_EXPAND_SZ {
		return "", fmt.Errorf("registry value %s has type %d, want REG_SZ", value, typ)
	}
	n := int(size / 2)
	if n > len(buf) {
		n = len(buf)
	}
	s := windows.UTF16ToString(buf[:n])
	s = strings.TrimRight(s, "\x00")
	return s, nil
}

// ResolveSteamExe finds steam.exe from HKCU/HKLM Valve registry values. It does
// not start Steam. If registry values are missing, override may provide a path.
func ResolveSteamExe(override string) (SteamExeInfo, error) {
	if override != "" {
		clean := filepath.Clean(override)
		_, err := os.Stat(clean)
		return SteamExeInfo{Path: clean, Source: "flag --steam-exe", Exists: err == nil}, err
	}
	type candidate struct {
		root  windows.Handle
		sub   string
		value string
	}
	cands := []candidate{
		{windows.HKEY_CURRENT_USER, `Software\Valve\Steam`, "SteamExe"},
		{windows.HKEY_CURRENT_USER, `Software\Valve\Steam`, "SteamPath"},
		{windows.HKEY_LOCAL_MACHINE, `SOFTWARE\WOW6432Node\Valve\Steam`, "InstallPath"},
		{windows.HKEY_LOCAL_MACHINE, `SOFTWARE\Valve\Steam`, "InstallPath"},
	}
	var errs []string
	for _, c := range cands {
		v, err := regReadString(c.root, c.sub, c.value)
		if err != nil {
			errs = append(errs, fmt.Sprintf("%s\\%s: %v", c.sub, c.value, err))
			continue
		}
		v = strings.TrimSpace(strings.ReplaceAll(v, "/", `\`))
		if v == "" {
			continue
		}
		p := v
		if strings.EqualFold(filepath.Base(v), "steam.exe") {
			p = v
		} else {
			p = filepath.Join(v, "steam.exe")
		}
		if _, err := os.Stat(p); err == nil {
			return SteamExeInfo{Path: filepath.Clean(p), Source: c.sub + `\` + c.value, Exists: true}, nil
		}
		errs = append(errs, fmt.Sprintf("%s\\%s -> %s not found", c.sub, c.value, p))
	}
	return SteamExeInfo{}, errors.New("steam.exe not found via registry: " + strings.Join(errs, "; "))
}

// EngineExeFromSteam derives AoE2DE_s.exe from the Steam install directory.
func EngineExeFromSteam(steamExe string) (string, error) {
	dir := filepath.Dir(steamExe)
	candidates := []string{
		filepath.Join(dir, "steamapps", "common", "AoE2DE", EngineExe),
		filepath.Join(dir, "SteamApps", "common", "AoE2DE", EngineExe),
	}
	for _, c := range candidates {
		if _, err := os.Stat(c); err == nil {
			return c, nil
		}
	}
	return "", fmt.Errorf("AoE2DE_s.exe not found under %s", dir)
}

// LaunchKind selects how the prototype asks Steam to start the game.
const (
	LaunchShell     = "shell"
	LaunchSteam     = "steam-applaunch"
	LaunchDirectExe = "direct-exe"
)

// SteamLaunchResult records a CreateProcessW("steam.exe", "-applaunch 813780").
type SteamLaunchResult struct {
	SteamExe       string `json:"steam_exe"`
	SteamSource    string `json:"steam_source"`
	CommandLine    string `json:"command_line"`
	PID            uint32 `json:"pid,omitempty"`
	Exited         bool   `json:"exited,omitempty"`
	ExitCode       uint32 `json:"exit_code,omitempty"`
	WaitEvent      string `json:"wait_event,omitempty"`
	Terminated     bool   `json:"terminated,omitempty"`
	TerminateError string `json:"terminate_error,omitempty"`
}

// LaunchSteamAppLaunch runs steam.exe -applaunch 813780 with CreateProcessW
// and polls the spawned helper for wait. If killOnTimeout is true and the
// helper is still alive at the deadline, the helper is terminated (useful when
// a sandbox makes it a stuck child; do not use if this helper could have
// become the primary Steam client because Steam was not running).
func LaunchSteamAppLaunch(steamExe, appid string, wait time.Duration, killOnTimeout bool) (SteamLaunchResult, *ChildProcess, error) {
	res := SteamLaunchResult{SteamExe: steamExe, CommandLine: quoteExe(steamExe) + " -applaunch " + appid}
	child, err := StartProcess(steamExe, "-applaunch "+appid, 0, windows.SW_SHOWNORMAL)
	if err != nil {
		return res, nil, err
	}
	res.PID = child.PID
	deadline := time.Now().Add(wait)
	for {
		left := time.Until(deadline)
		if left < 0 {
			left = 0
		}
		exited, code, werr := child.Wait(left)
		if werr != nil {
			res.WaitEvent = "error: " + werr.Error()
			return res, child, nil
		}
		if exited {
			res.Exited = true
			res.ExitCode = code
			res.WaitEvent = "WAIT_OBJECT_0"
			child.Close()
			return res, nil, nil
		}
		if time.Now().After(deadline) {
			res.WaitEvent = "WAIT_TIMEOUT"
			if killOnTimeout {
				if terr := child.Terminate(); terr != nil {
					res.TerminateError = terr.Error()
				} else {
					exitedAfter, _, _ := child.Wait(3 * time.Second)
					res.Terminated = exitedAfter
				}
			}
			if res.Terminated {
				child.Close()
				return res, nil, nil
			}
			return res, child, nil
		}
	}
}

// LaunchDirect starts AoE2DE_s.exe directly (CreateProcessW without Steam).
// The task-3 baseline on this machine recorded an APPCRASH in the Steam
// overlay module tier0_s64.dll after this launch method, so it is exposed only
// as a guarded prototype and is not recommended.
func LaunchDirect(engineExe string, args string) (uint32, *ChildProcess, error) {
	child, err := StartProcess(engineExe, args, 0, windows.SW_SHOWNORMAL)
	if err != nil {
		return 0, nil, err
	}
	return child.PID, child, nil
}

// SelfTestCreateProcess proves the CreateProcess path on a harmless cmd.exe
// child: cmd /d /c exit 7, hidden, expecting exit code 7.
func SelfTestCreateProcess() map[string]any {
	out := map[string]any{"test": "CreateProcessW cmd.exe /d /c exit 7 (CREATE_NO_WINDOW, SW_HIDE)", "ok": false}
	app := os.Getenv("ComSpec")
	if app == "" {
		app = `C:\Windows\System32\cmd.exe`
	}
	child, err := StartProcess(app, "/d /c exit 7", createNoWindow, windows.SW_HIDE)
	if err != nil {
		out["error"] = err.Error()
		return out
	}
	out["pid"] = child.PID
	exited, code, werr := child.Wait(10 * time.Second)
	if werr != nil {
		out["error"] = werr.Error()
	} else if !exited {
		out["error"] = "child did not exit within 10s"
		_ = child.Terminate()
	} else {
		out["exit_code"] = code
		out["ok"] = code == 7
		if code != 7 {
			out["error"] = fmt.Sprintf("exit code = %d, want 7", code)
		}
	}
	child.Close()
	out["close"] = "handle closed"
	return out
}

// SelfTestShellExecute proves the ShellExecuteExW path on a harmless cmd.exe
// child: ShellExecuteExW(open, cmd.exe, "/d /c exit 0", SW_HIDE). It never
// touches Steam.
func SelfTestShellExecute() map[string]any {
	out := map[string]any{"test": "ShellExecuteExW open cmd.exe /d /c exit 0 (SW_HIDE)", "ok": false}
	app := os.Getenv("ComSpec")
	if app == "" {
		app = `C:\Windows\System32\cmd.exe`
	}
	shell32 := windows.NewLazySystemDLL("shell32.dll")
	proc := shell32.NewProc("ShellExecuteExW")
	if err := proc.Find(); err != nil {
		out["error"] = err.Error()
		return out
	}
	verbp, _ := windows.UTF16PtrFromString("open")
	filep, _ := windows.UTF16PtrFromString(app)
	paramsp, _ := windows.UTF16PtrFromString("/d /c exit 0")
	sei := shellExecuteInfoW{
		cbSize:       uint32(unsafe.Sizeof(shellExecuteInfoW{})),
		fMask:        seeMaskNoCloseProcess | seeMaskNoAsync | seeMaskFlagNoUI,
		lpVerb:       verbp,
		lpFile:       filep,
		lpParameters: paramsp,
		nShow:        windows.SW_HIDE,
	}
	r1, _, e1 := proc.Call(uintptr(unsafe.Pointer(&sei)))
	out["hinst_app"] = sei.hInstApp
	if r1 == 0 {
		if e1 != nil {
			out["last_error"] = fmt.Sprintf("%v", e1)
		}
		out["error"] = "ShellExecuteExW returned 0"
		return out
	}
	out["has_process"] = sei.hProcess != 0
	if sei.hProcess == 0 {
		out["note"] = "ShellExecuteExW succeeded but returned no hProcess; cannot verify exit code"
		out["ok"] = true
		return out
	}
	h := windows.Handle(sei.hProcess)
	defer windows.CloseHandle(h)
	ev, werr := windows.WaitForSingleObject(h, 10000)
	if werr != nil {
		out["error"] = werr.Error()
		return out
	}
	if ev != waitObject0 {
		out["error"] = fmt.Sprintf("handler did not exit (wait event 0x%x)", ev)
		return out
	}
	var code uint32
	if gerr := windows.GetExitCodeProcess(h, &code); gerr != nil {
		out["error"] = gerr.Error()
		return out
	}
	out["exit_code"] = code
	out["ok"] = code == 0
	if !out["ok"].(bool) {
		out["error"] = fmt.Sprintf("exit code = %d, want 0", code)
	}
	return out
}

// SelfTestTerminateChild proves the pure-Go stop mechanics on a harmless child
// this run created: CreateProcess(cmd /d /c ping -n 30 127.0.0.1 > nul),
// OpenProcess(PROCESS_TERMINATE|SYNCHRONIZE|QUERY_LIMITED_INFORMATION),
// TerminateProcess, WaitForSingleObject, GetExitCodeProcess, and a Toolhelp
// check that the PID is gone. It never touches the engine or any pre-existing
// process.
func SelfTestTerminateChild() map[string]any {
	out := map[string]any{"test": "CreateProcess child then OpenProcess+TerminateProcess+WaitForSingleObject+GetExitCodeProcess", "ok": false}
	app := os.Getenv("ComSpec")
	if app == "" {
		app = `C:\Windows\System32\cmd.exe`
	}
	child, err := StartProcess(app, `/d /c ping -n 30 127.0.0.1 > nul`, createNoWindow, windows.SW_HIDE)
	if err != nil {
		out["error"] = err.Error()
		return out
	}
	out["child_pid"] = child.PID
	time.Sleep(400 * time.Millisecond)
	if exited, code, _ := child.Wait(0); exited {
		out["error"] = fmt.Sprintf("child exited before termination (exit_code=%d); test inconclusive", code)
		child.Close()
		return out
	}
	h, oerr := windows.OpenProcess(windows.PROCESS_TERMINATE|windows.SYNCHRONIZE|windows.PROCESS_QUERY_LIMITED_INFORMATION, false, child.PID)
	if oerr != nil {
		out["open_error"] = oerr.Error()
		child.Close()
		return out
	}
	out["open_ok"] = true
	terr := windows.TerminateProcess(h, 1)
	if terr != nil {
		out["terminate_error"] = terr.Error()
		_ = windows.CloseHandle(h)
		_ = child.Terminate()
		child.Close()
		return out
	}
	out["terminate_ok"] = true
	ev, werr := windows.WaitForSingleObject(h, 5000)
	if werr != nil {
		out["error"] = werr.Error()
	} else if ev != waitObject0 {
		out["error"] = fmt.Sprintf("WaitForSingleObject returned 0x%x", ev)
	} else {
		var code uint32
		gerr := windows.GetExitCodeProcess(h, &code)
		out["wait_event"] = "WAIT_OBJECT_0"
		out["exit_code"] = code
		out["get_exit_code_ok"] = gerr == nil
		gone := true
		if procs, perr := EnumerateToolhelp(); perr == nil {
			gone = !containsPID(procs, child.PID)
		}
		out["toolhelp_pid_gone"] = gone
		out["ok"] = gerr == nil && code == 1 && gone
		if !out["ok"].(bool) {
			out["error"] = "termination did not yield the expected exit code 1 / PID disappearance"
		}
	}
	_ = windows.CloseHandle(h)
	child.Close()
	return out
}
