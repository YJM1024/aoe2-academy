// gocade is a standalone Go client for the AoE2 DE engine's cade_api.rpc.CadeRemote
// gRPC service. It can probe Info, run a full replay capture with byte-exact raw
// recording, verify a capture offline, and decode it to auxiliary JSON.
package main

import (
	"context"
	"crypto/sha256"
	"crypto/tls"
	"encoding/hex"
	"encoding/json"
	"flag"
	"fmt"
	"os"
	"path/filepath"
	"runtime"
	"strings"
	"time"

	cadeapi "cadeclient/cadeapi"
	"cadeclient/internal/capture"
	"cadeclient/internal/engine"
	"cadeclient/internal/rtcfg"
	"cadeclient/internal/session"
	"cadeclient/internal/verify"
	"cadeclient/internal/wire"

	"google.golang.org/grpc"
	"google.golang.org/grpc/credentials"
	"google.golang.org/grpc/peer"
	"google.golang.org/grpc/status"
	"google.golang.org/protobuf/encoding/protojson"
	"google.golang.org/protobuf/proto"
)

const version = "1.0.0"

const defaultReplayPath = `E:\dsh_home\workspaces\aoe\replay\527798394\AgeIIDE_Replay_527798394.aoe2record`

func defaultRuntimeSettings() string {
	if v := os.Getenv("CADE_RUNTIME_SETTINGS"); v != "" {
		return v
	}
	if la := os.Getenv("LOCALAPPDATA"); la != "" {
		return filepath.Join(la, "Programs", "CaptureAge", "resources", "app", "runtime-settings.json")
	}
	return ""
}

func envDefault(name, def string) string {
	if v := os.Getenv(name); v != "" {
		return v
	}
	return def
}

func main() {
	if len(os.Args) < 2 {
		usage()
		os.Exit(2)
	}
	cmd := os.Args[1]
	args := os.Args[2:]
	// One-command form: gocade <replay.aoe2record> --out <dir> [...]
	// Anything that is not a known subcommand and does not start with "-" is
	// treated as the replay path and routed to the capture command.
	switch cmd {
	case "info", "capture", "run", "verify", "decode", "summary", "speed-probe", "ps",
		"version", "--version", "-version", "help", "--help", "-h":
	default:
		if !strings.HasPrefix(cmd, "-") {
			os.Exit(cmdCapture(append([]string{"--replay", cmd}, args...)))
		}
	}
	var code int
	switch cmd {
	case "info":
		code = cmdInfo(args)
	case "capture":
		code = cmdCapture(args)
	case "run":
		code = cmdCapture(args)
	case "verify":
		code = cmdVerify(args)
	case "decode":
		code = cmdDecode(args)
	case "summary":
		code = cmdSummary(args)
	case "speed-probe":
		code = cmdSpeedProbe(args)
	case "ps":
		code = cmdPS(args)
	case "version", "--version", "-version":
		fmt.Printf("gocade %s (%s %s/%s)\n", version, runtime.Version(), runtime.GOOS, runtime.GOARCH)
		code = 0
	case "help", "--help", "-h":
		usage()
		code = 0
	default:
		fmt.Fprintf(os.Stderr, "unknown command %q\n", cmd)
		usage()
		code = 2
	}
	os.Exit(code)
}

func usage() {
	fmt.Fprintf(os.Stderr, `gocade %s - AoE2 DE engine RPC client and raw capture tool

Usage:
  gocade <replay.aoe2record> --out <new-dir> [--engine-addr 127.0.0.1:4341] [--speed extra-fast]
                 [--engine auto|attach|launch|restart] [--runtime-settings <path>]
  gocade run     <replay.aoe2record> --out <new-dir> [...same flags as capture...]
  gocade info    --runtime-settings <path> [--target 127.0.0.1:4341] [--omit-client-cert] [--probe-unimplemented]
  gocade capture --out <new-dir> [--replay <aoe2record>] [--runtime-settings <path>] [--engine auto|attach|launch|restart]
                 [--target 127.0.0.1:4341] [--engine-addr 127.0.0.1:4341] [--chunk-size 33554432] [--quiet-timeout 180s] [--drain-after-done 15s]
                 [--smoke-seconds 0] [--skip-load] [--stop-file <path>] [--max-duration 0] [--progress-interval 15s]
                 [--load-timeout 180s] [--frames-open-delay 500ms] [--post-listen-delay 2s] [--run-label <text>]
                 [--speed extra-fast|fast|normal|slow|none] [--speed-retry-delay 2s] [--speed-attempts 2]
  gocade verify  --session <capture-dir> [--report <verify-report.json>]
  gocade decode  --session <capture-dir> [--out <decoded-dir>]
  gocade summary --session <capture-dir> [--json]
  gocade speed-probe --runtime-settings <path> [--speed extra-fast|fast|normal|slow] [--target 127.0.0.1:4341]
  gocade version

Environment:
  CADE_RUNTIME_SETTINGS  default for --runtime-settings
  CADE_REPLAY            default for --replay
  CADE_TARGET            default for --target
`, version)
}

func decodeInfoResponse(resp []byte) (*cadeapi.InfoResponse, error) {
	info := &cadeapi.InfoResponse{}
	if err := proto.Unmarshal(resp, info); err != nil {
		return nil, err
	}
	return info, nil
}

func tlsPeerFacts(p peer.Peer, mat *rtcfg.Material) map[string]any {
	out := map[string]any{"peer_addr": ""}
	if p.Addr != nil {
		out["peer_addr"] = p.Addr.String()
	}
	ti, ok := p.AuthInfo.(credentials.TLSInfo)
	if !ok {
		return out
	}
	st := ti.State
	ver := fmt.Sprintf("0x%04x", st.Version)
	switch st.Version {
	case tls.VersionTLS13:
		ver = "TLS 1.3"
	case tls.VersionTLS12:
		ver = "TLS 1.2"
	}
	out["tls_version"] = ver
	out["cipher_suite"] = tls.CipherSuiteName(st.CipherSuite)
	out["alpn"] = st.NegotiatedProtocol
	out["server_name"] = st.ServerName
	out["verified_chains"] = len(st.VerifiedChains)
	out["certificate_verification"] = "pinned-root X.509 chain + CN/SAN identity check in tls.Config.VerifyConnection (Go standard verifier rejects legacy CN-only server certificate)"
	if len(st.PeerCertificates) > 0 {
		if chains, err := rtcfg.VerifyServerChain(st.PeerCertificates, mat); err == nil {
			out["verified_chains"] = chains
			out["pinned_root_chain_verified"] = true
		} else {
			out["pinned_root_chain_verified"] = false
			out["verification_error"] = err.Error()
		}
	}
	if len(st.PeerCertificates) > 0 {
		leaf := st.PeerCertificates[0]
		sum := x509CertSHA256(leaf.Raw)
		out["server_certificate_subject"] = leaf.Subject.String()
		out["server_certificate_der_sha256"] = sum
		out["server_certificate_not_before"] = leaf.NotBefore.UTC().Format(time.RFC3339)
		out["server_certificate_not_after"] = leaf.NotAfter.UTC().Format(time.RFC3339)
	}
	return out
}

func x509CertSHA256(der []byte) string {
	h := sha256.Sum256(der)
	return hex.EncodeToString(h[:])
}

// cmdInfo is the minimal milestone: decrypt runtime-settings in memory, do the
// mTLS handshake, call Info and print baseline-comparable facts. Optional
// diagnostics exercise the missing-client-certificate path and the
// StartScenario/health probes.
func cmdInfo(args []string) int {
	fs := flag.NewFlagSet("info", flag.ContinueOnError)
	settingsPath := fs.String("runtime-settings", defaultRuntimeSettings(), "path to Capture Age runtime-settings.json")
	target := fs.String("target", envDefault("CADE_TARGET", "127.0.0.1:4341"), "engine gRPC endpoint")
	timeout := fs.Duration("timeout", 10*time.Second, "Info call timeout")
	omitCert := fs.Bool("omit-client-cert", false, "diagnostic: omit the client certificate (expected to fail)")
	probeUnimpl := fs.Bool("probe-unimplemented", false, "diagnostic: also call StartScenario and grpc.health.v1.Health/Check and report status codes")
	if err := fs.Parse(args); err != nil {
		return 2
	}
	if *settingsPath == "" {
		fmt.Fprintln(os.Stderr, "--runtime-settings is required (or set CADE_RUNTIME_SETTINGS)")
		return 2
	}
	mat, sum, err := rtcfg.Load(*settingsPath)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		return 1
	}
	tlsCfg, err := rtcfg.ClientTLSConfig(mat, !*omitCert)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		return 1
	}
	conn, err := grpc.NewClient(*target,
		grpc.WithTransportCredentials(credentials.NewTLS(tlsCfg)),
		grpc.WithDefaultCallOptions(grpc.MaxCallRecvMsgSize(1<<30)),
	)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		return 1
	}
	defer conn.Close()

	out := map[string]any{
		"tool":                       "gocade " + version,
		"command":                    "info",
		"utc":                        time.Now().UTC().Format(time.RFC3339Nano),
		"target":                     *target,
		"client_certificate_present": !*omitCert,
		"runtime_settings":           sum,
	}
	ctx, cancel := context.WithTimeout(context.Background(), *timeout)
	start := time.Now()
	var resp []byte
	var p peer.Peer
	err = conn.Invoke(ctx, wire.PathInfo, []byte{}, &resp, grpc.ForceCodec(wire.RawCodec{}), grpc.MaxCallRecvMsgSize(1<<30), grpc.Peer(&p))
	cancel()
	out["elapsed_ms"] = float64(time.Since(start).Nanoseconds()) / 1e6
	if err != nil {
		st := status.Convert(err)
		out["ok"] = false
		out["grpc_code"] = st.Code().String()
		out["error"] = err.Error()
		if *omitCert {
			out["expected_failure_observed"] = true
		}
		printJSON(out)
		if *omitCert {
			return 0
		}
		return 1
	}
	info, derr := decodeInfoResponse(resp)
	if derr != nil {
		out["ok"] = false
		out["error"] = "InfoResponse decode: " + derr.Error()
		printJSON(out)
		return 1
	}
	out["ok"] = true
	out["info_payload_bytes"] = len(resp)
	out["info_payload_sha256"] = sha256Bytes(resp)
	out["info"] = protoJSON(info)
	out["tls"] = tlsPeerFacts(p, mat)

	if *probeUnimpl {
		probes := map[string]any{}
		for _, pr := range []struct {
			name string
			path string
		}{
			{"StartScenario", wire.PathStartScenario},
			{"HealthCheck", wire.PathHealthCheck},
		} {
			pctx, pcancel := context.WithTimeout(context.Background(), 5*time.Second)
			var prResp []byte
			perr := conn.Invoke(pctx, pr.path, []byte{}, &prResp, grpc.ForceCodec(wire.RawCodec{}), grpc.MaxCallRecvMsgSize(1<<30))
			pcancel()
			entry := map[string]any{"path": pr.path, "response_bytes": len(prResp)}
			if perr != nil {
				st := status.Convert(perr)
				entry["grpc_code"] = st.Code().String()
				entry["grpc_code_num"] = int(st.Code())
				entry["grpc_message"] = st.Message()
				entry["error"] = perr.Error()
			} else {
				entry["grpc_code"] = "OK"
				entry["grpc_code_num"] = 0
			}
			probes[pr.name] = entry
		}
		out["extra_probes"] = probes
	}
	printJSON(out)
	return 0
}

func cmdCapture(args []string) int {
	fs := flag.NewFlagSet("capture", flag.ContinueOnError)
	settingsPath := fs.String("runtime-settings", defaultRuntimeSettings(), "path to Capture Age runtime-settings.json")
	replayPath := fs.String("replay", envDefault("CADE_REPLAY", defaultReplayPath), "absolute path to the .aoe2record replay")
	outDir := fs.String("out", "", "new capture output directory")
	target := fs.String("target", envDefault("CADE_TARGET", "127.0.0.1:4341"), "engine gRPC endpoint")
	engineAddr := fs.String("engine-addr", "", "alias for --target (host:port of the engine gRPC endpoint)")
	engineMode := fs.String("engine", "auto", "engine handling: auto|attach|launch|restart")
	chunkSize := fs.Int64("chunk-size", 32<<20, "maximum bytes per raw chunk file")
	quietTimeout := fs.Duration("quiet-timeout", 180*time.Second, "fallback: stop after this long without a Frames message")
	drainAfterDone := fs.Duration("drain-after-done", 15*time.Second, "after Oracle gamestate=DONE, wait this long without Frames data before cancelling")
	smokeSeconds := fs.Float64("smoke-seconds", 0, "diagnostic: cancel this many seconds after the first Frames message (0 = full replay)")
	skipLoad := fs.Bool("skip-load", false, "diagnostic: only Info/Oracle/AccessFlag (preflight), no LoadGame/Frames")
	stopFile := fs.String("stop-file", "", "optional path; when this file appears the capture stops gracefully")
	maxDuration := fs.Duration("max-duration", 0, "diagnostic hard cap on session duration (0 = none); stopping at the cap is a controlled diagnostic stop (max_duration -> result.success normal_stop=true), not a full replay")
	progress := fs.Duration("progress-interval", 15*time.Second, "progress log interval")
	infoTimeout := fs.Duration("info-timeout", 10*time.Second, "Info timeout")
	accessTimeout := fs.Duration("accessflag-timeout", 10*time.Second, "AccessFlag timeout")
	loadTimeout := fs.Duration("load-timeout", 180*time.Second, "LoadGame timeout")
	startTimeout := fs.Duration("start-timeout", 180*time.Second, "how long to wait for the engine port after launching")
	postListenDelay := fs.Duration("post-listen-delay", 2*time.Second, "wait after the port appears and before Info")
	framesOpenDelay := fs.Duration("frames-open-delay", 500*time.Millisecond, "open Frames this long after issuing LoadGame (CA opens Frames while the load is still in progress)")
	runLabel := fs.String("run-label", "", "optional label recorded in the manifest")
	speed := fs.String("speed", "extra-fast", "SetGameSpeed target after Frames subscription: extra-fast|fast|normal|slow|none; failures fall back toward normal")
	speedRetryDelay := fs.Duration("speed-retry-delay", 2*time.Second, "delay between SetGameSpeed retries/fallbacks")
	speedAttempts := fs.Int("speed-attempts", 2, "attempts per speed before falling back to the next slower speed")
	faultInject := fs.String("fault-inject", "", "TEST ONLY: inject a capture failure (frames_record|oracle_record|frames_decode|oracle_decode|frames_stream_error|oracle_stream_error|manifest_write|manifest_sha_write) to exercise error propagation")
	if err := fs.Parse(args); err != nil {
		return 2
	}
	if *engineAddr != "" {
		*target = *engineAddr
	}
	cfg := session.Config{
		RuntimeSettingsPath:   *settingsPath,
		ReplayPath:            *replayPath,
		OutDir:                *outDir,
		Target:                *target,
		EngineMode:            *engineMode,
		ChunkMaxBytes:         *chunkSize,
		InfoTimeout:           *infoTimeout,
		AccessFlagTimeout:     *accessTimeout,
		LoadTimeout:           *loadTimeout,
		StartTimeout:          *startTimeout,
		PostListenDelay:       *postListenDelay,
		FramesOpenDelay:       *framesOpenDelay,
		QuietTimeout:          *quietTimeout,
		DrainAfterDone:        *drainAfterDone,
		SmokeSeconds:          *smokeSeconds,
		SkipLoad:              *skipLoad,
		StopFile:              *stopFile,
		MaxDuration:           *maxDuration,
		ProgressInterval:      *progress,
		RunLabel:              *runLabel,
		Speed:                 *speed,
		SpeedRetryDelay:       *speedRetryDelay,
		SpeedAttemptsPerSpeed: *speedAttempts,
		FaultInject:           *faultInject,
	}
	if err := session.Run(context.Background(), cfg); err != nil {
		fmt.Fprintf(os.Stderr, "capture failed: %v\n", err)
		return 1
	}
	fmt.Printf("capture finished: %s\n", *outDir)
	return 0
}

func cmdVerify(args []string) int {
	fs := flag.NewFlagSet("verify", flag.ContinueOnError)
	sessionDir := fs.String("session", "", "capture directory containing manifest.json")
	reportPath := fs.String("report", "", "verification report path (default <session>/verify-report.json)")
	if err := fs.Parse(args); err != nil {
		return 2
	}
	if *sessionDir == "" {
		fmt.Fprintln(os.Stderr, "--session is required")
		return 2
	}
	rep, err := verify.Verify(*sessionDir, *reportPath)
	if err != nil {
		fmt.Fprintf(os.Stderr, "verify error: %v\n", err)
		if rep != nil {
			printVerifySummary(rep)
		}
		return 1
	}
	printVerifySummary(rep)
	if !rep.OK {
		return 1
	}
	return 0
}

func printVerifySummary(r *verify.Report) {
	fmt.Printf("verify: ok=%v pass=%d fail=%d warn=%d  session=%s\n", r.OK, r.Counts["pass"], r.Counts["fail"], r.Counts["warn"], r.SessionDir)
	fmt.Printf("manifest sha256: %s\n", r.ManifestSHA256)
	for _, c := range r.Checks {
		if c.Status != "pass" {
			fmt.Printf("  [%s] %s: %s\n", strings.ToUpper(c.Status), c.ID, c.Detail)
		}
	}
	fmt.Printf("report: %v\n", r.Facts["report_path"])
}

func cmdDecode(args []string) int {
	fs := flag.NewFlagSet("decode", flag.ContinueOnError)
	sessionDir := fs.String("session", "", "capture directory containing manifest.json")
	outDir := fs.String("out", "", "decoded output directory (default <session>/decoded)")
	if err := fs.Parse(args); err != nil {
		return 2
	}
	if *sessionDir == "" {
		fmt.Fprintln(os.Stderr, "--session is required")
		return 2
	}
	rep, err := verify.Decode(*sessionDir, *outDir)
	if err != nil {
		fmt.Fprintf(os.Stderr, "decode error: %v\n", err)
		return 1
	}
	fmt.Printf("decode: consistent_with_manifest=%v mismatches=%d out=%s\n", rep.ConsistentWithManifest, len(rep.Mismatches), rep.OutDir)
	for _, o := range rep.Outputs {
		fmt.Printf("  %-20s %12d bytes sha256=%s lines=%d\n", o.File, o.Size, o.SHA256, o.Lines)
	}
	for _, mm := range rep.Mismatches {
		fmt.Printf("  MISMATCH: %s\n", mm)
	}
	if !rep.ConsistentWithManifest {
		return 1
	}
	return 0
}

func cmdSummary(args []string) int {
	fs := flag.NewFlagSet("summary", flag.ContinueOnError)
	sessionDir := fs.String("session", "", "capture directory containing manifest.json")
	asJSON := fs.Bool("json", false, "print JSON instead of text")
	if err := fs.Parse(args); err != nil {
		return 2
	}
	if *sessionDir == "" {
		fmt.Fprintln(os.Stderr, "--session is required")
		return 2
	}
	doc, err := verify.Summary(*sessionDir)
	if err != nil {
		fmt.Fprintf(os.Stderr, "summary error: %v\n", err)
		return 1
	}
	if *asJSON {
		b, _ := json.MarshalIndent(doc, "", "  ")
		fmt.Println(string(b))
	} else {
		fmt.Print(verify.PrintSummaryText(doc))
	}
	return 0
}

// cmdPS prints what the engine package sees via tasklist/netstat. Diagnostic
// only; it performs no RPC and changes nothing.
func cmdPS(args []string) int {
	fs := flag.NewFlagSet("ps", flag.ContinueOnError)
	target := fs.String("target", envDefault("CADE_TARGET", "127.0.0.1:4341"), "target to test")
	if err := fs.Parse(args); err != nil {
		return 2
	}
	out := map[string]any{"command": "ps", "utc": time.Now().UTC().Format(time.RFC3339Nano), "target": *target}
	all, err := engine.ListProcesses()
	if err != nil {
		out["tasklist_error"] = err.Error()
	} else {
		out["tasklist_process_count"] = len(all)
	}
	game, gerr := engine.GameProcesses()
	if gerr != nil {
		out["game_processes_error"] = gerr.Error()
	}
	out["game_processes"] = game
	ca, cerr := engine.CaptureAgeProcesses()
	if cerr != nil {
		out["captureage_error"] = cerr.Error()
	}
	out["captureage_processes"] = ca
	out["listeners_4341"] = engine.Listeners(4341)
	out["target_reachable"] = engine.TCPReachable(*target, 2*time.Second)
	printJSON(out)
	return 0
}

// cmdSpeedProbe calls SetGameSpeed once and prints the raw request/response,
// so the response can be checked on a running engine before a full capture.
func cmdSpeedProbe(args []string) int {
	fs := flag.NewFlagSet("speed-probe", flag.ContinueOnError)
	settingsPath := fs.String("runtime-settings", defaultRuntimeSettings(), "path to Capture Age runtime-settings.json")
	target := fs.String("target", envDefault("CADE_TARGET", "127.0.0.1:4341"), "engine gRPC endpoint")
	speed := fs.String("speed", "extra-fast", "speed to request: extra-fast|fast|normal|slow")
	timeout := fs.Duration("timeout", 10*time.Second, "call timeout")
	if err := fs.Parse(args); err != nil {
		return 2
	}
	vals := map[string]int32{"slow": 0, "normal": 1, "fast": 2, "extra-fast": 3}
	v, ok := vals[*speed]
	if !ok {
		fmt.Fprintf(os.Stderr, "invalid --speed %q\n", *speed)
		return 2
	}
	mat, sum, err := rtcfg.Load(*settingsPath)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		return 1
	}
	tlsCfg, err := rtcfg.ClientTLSConfig(mat, true)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		return 1
	}
	conn, err := grpc.NewClient(*target,
		grpc.WithTransportCredentials(credentials.NewTLS(tlsCfg)),
		grpc.WithDefaultCallOptions(grpc.MaxCallRecvMsgSize(1<<30)),
	)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		return 1
	}
	defer conn.Close()
	req := &cadeapi.SetGameSpeedRequest{Speed: cadeapi.SetGameSpeedRequest_Speed(v)}
	reqBytes, _ := proto.Marshal(req)
	out := map[string]any{
		"tool": "gocade " + version, "command": "speed-probe", "utc": time.Now().UTC().Format(time.RFC3339Nano),
		"target": *target, "requested_speed": *speed, "requested_value": v,
		"request_payload_hex":          hex.EncodeToString(reqBytes),
		"runtime_settings_file_sha256": sum.FileSHA256,
	}
	ctx, cancel := context.WithTimeout(context.Background(), *timeout)
	start := time.Now()
	var resp []byte
	err = conn.Invoke(ctx, wire.PathSetGameSpeed, reqBytes, &resp, grpc.ForceCodec(wire.RawCodec{}), grpc.MaxCallRecvMsgSize(1<<30))
	cancel()
	out["elapsed_ms"] = float64(time.Since(start).Nanoseconds()) / 1e6
	out["response_payload_hex"] = hex.EncodeToString(resp)
	out["response_bytes"] = len(resp)
	if err != nil {
		st := status.Convert(err)
		out["ok"] = false
		out["grpc_code"] = st.Code().String()
		out["error"] = err.Error()
		printJSON(out)
		return 1
	}
	sr := &cadeapi.SetGameSpeedResponse{}
	if err := proto.Unmarshal(resp, sr); err != nil {
		out["ok"] = false
		out["error"] = "SetGameSpeedResponse decode: " + err.Error()
		printJSON(out)
		return 1
	}
	out["ok"] = true
	out["grpc_code"] = "OK"
	out["success"] = sr.GetSuccess()
	printJSON(out)
	if !sr.GetSuccess() {
		return 3
	}
	return 0
}

func printJSON(v any) {
	b, err := json.MarshalIndent(v, "", "  ")
	if err != nil {
		fmt.Fprintf(os.Stderr, "json: %v\n", err)
		return
	}
	fmt.Println(string(b))
}

func protoJSON(m proto.Message) any {
	b, err := protojson.MarshalOptions{UseProtoNames: true, EmitUnpopulated: false}.Marshal(m)
	if err != nil {
		return err.Error()
	}
	var v any
	if err := json.Unmarshal(b, &v); err != nil {
		return string(b)
	}
	return v
}

func sha256Bytes(b []byte) string {
	h := sha256.Sum256(b)
	return hex.EncodeToString(h[:])
}

var _ = capture.FormatVersion
var _ = context.Background
