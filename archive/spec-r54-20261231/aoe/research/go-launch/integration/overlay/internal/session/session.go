// Package session drives the full Info -> Oracle -> AccessFlag -> LoadGame ->
// Frames exchange against the AoE2 DE engine and decides when the replay has
// ended without relying on the Frames stream returning io.EOF.
package session

import (
	"context"
	"crypto/sha256"
	"crypto/tls"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net"
	"os"
	"os/signal"
	"path/filepath"
	"runtime"
	"sort"
	"strings"
	"sync"
	"sync/atomic"
	"time"

	cadeapi "cadeclient/cadeapi"
	"cadeclient/internal/capture"
	"cadeclient/internal/engine"
	"cadeclient/internal/protosum"
	"cadeclient/internal/rtcfg"
	"cadeclient/internal/wire"

	"google.golang.org/grpc"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/credentials"
	"google.golang.org/grpc/metadata"
	"google.golang.org/grpc/peer"
	"google.golang.org/grpc/status"
	"google.golang.org/protobuf/proto"
)

const (
	maxRecvMsgSize = 1 << 30 // 1 GiB; FrameSequence messages can be very large
	svcVersion     = "1.0.0"
)

// Config is the effective configuration for one capture run.
type Config struct {
	RuntimeSettingsPath   string
	ReplayPath            string
	OutDir                string
	Target                string
	EngineMode            string // attach | launch | auto | restart
	ChunkMaxBytes         int64
	InfoTimeout           time.Duration
	AccessFlagTimeout     time.Duration
	LoadTimeout           time.Duration
	StartTimeout          time.Duration
	PostListenDelay       time.Duration
	FramesOpenDelay       time.Duration
	QuietTimeout          time.Duration
	DrainAfterDone        time.Duration
	SmokeSeconds          float64
	SkipLoad              bool
	StopFile              string
	FaultInject           string // test-only: frames_record|oracle_record|frames_decode|oracle_decode|frames_stream_error|oracle_stream_error|manifest_write|manifest_sha_write
	MaxDuration           time.Duration
	ProgressInterval      time.Duration
	RunLabel              string
	Speed                 string // extra-fast | fast | normal | slow | none
	SpeedRetryDelay       time.Duration
	SpeedAttemptsPerSpeed int
}

// ApplyDefaults fills zero-valued settings with the documented defaults.
func (c *Config) ApplyDefaults() {
	if c.Target == "" {
		c.Target = "127.0.0.1:4341"
	}
	if c.EngineMode == "" {
		c.EngineMode = "auto"
	}
	if c.ChunkMaxBytes <= 0 {
		c.ChunkMaxBytes = 32 << 20
	}
	if c.InfoTimeout <= 0 {
		c.InfoTimeout = 10 * time.Second
	}
	if c.AccessFlagTimeout <= 0 {
		c.AccessFlagTimeout = 10 * time.Second
	}
	if c.LoadTimeout <= 0 {
		c.LoadTimeout = 180 * time.Second
	}
	if c.StartTimeout <= 0 {
		c.StartTimeout = 180 * time.Second
	}
	if c.PostListenDelay <= 0 {
		c.PostListenDelay = 2 * time.Second
	}
	if c.FramesOpenDelay <= 0 {
		c.FramesOpenDelay = 500 * time.Millisecond
	}
	if c.QuietTimeout <= 0 {
		c.QuietTimeout = 180 * time.Second
	}
	if c.DrainAfterDone <= 0 {
		c.DrainAfterDone = 15 * time.Second
	}
	if c.ProgressInterval <= 0 {
		c.ProgressInterval = 15 * time.Second
	}
	if c.Speed == "" {
		c.Speed = "extra-fast"
	}
	if c.SpeedRetryDelay <= 0 {
		c.SpeedRetryDelay = 2 * time.Second
	}
	if c.SpeedAttemptsPerSpeed <= 0 {
		c.SpeedAttemptsPerSpeed = 2
	}
}

// Validate checks the configuration before any file or process is touched.
func (c *Config) Validate() error {
	switch c.EngineMode {
	case "attach", "launch", "auto", "restart":
	default:
		return fmt.Errorf("invalid --engine %q (want attach|launch|auto|restart)", c.EngineMode)
	}
	switch c.Speed {
	case "extra-fast", "fast", "normal", "slow", "none":
	default:
		return fmt.Errorf("invalid --speed %q (want extra-fast|fast|normal|slow|none)", c.Speed)
	}
	if c.RuntimeSettingsPath == "" {
		return errors.New("--runtime-settings is required")
	}
	if !c.SkipLoad && c.ReplayPath == "" {
		return errors.New("--replay is required")
	}
	if c.OutDir == "" {
		return errors.New("--out is required")
	}
	return nil
}

type logger struct {
	mu    sync.Mutex
	f     *os.File
	start time.Time
}

func newLogger(path string, start time.Time) (*logger, error) {
	f, err := os.OpenFile(path, os.O_CREATE|os.O_APPEND|os.O_WRONLY, 0o644)
	if err != nil {
		return nil, err
	}
	return &logger{f: f, start: start}, nil
}

func (l *logger) Logf(format string, args ...any) {
	msg := fmt.Sprintf(format, args...)
	now := time.Now().UTC()
	line := fmt.Sprintf("[%s +%10.3fs] %s\n", now.Format("2006-01-02T15:04:05.000Z"), now.Sub(l.start).Seconds(), msg)
	l.mu.Lock()
	defer l.mu.Unlock()
	_, _ = l.f.WriteString(line)
	_, _ = os.Stdout.WriteString(line)
}

func (l *logger) Close() {
	l.mu.Lock()
	defer l.mu.Unlock()
	if l.f != nil {
		_ = l.f.Sync()
		_ = l.f.Close()
		l.f = nil
	}
}

type oracleSnapshot struct {
	Msgs                int64
	PayloadBytes        int64
	FrameBytes          int64
	FirstSeq            int64
	LastSeq             int64
	FirstAt             time.Time
	LastAt              time.Time
	Counts              map[string]int
	GameState           int32
	GameStateAt         time.Time
	SawPlayingAfterLoad bool
	DoneAt              time.Time
	LastDoneSeq         int64
	Paused              bool
	NoMoreData          bool
	CurrentReplay       string
	ScreenLocation      int32
	GameType            int32
	GameStateHistory    []capture.GameStateEvent
	GamePausedHistory   []capture.GamePausedEvent
	TermDone            bool
	TermErr             error
	TermEOF             bool
	TermAt              time.Time
	TermStage           string
	TermTrailer         map[string]string
}

type oracleState struct {
	mu             sync.Mutex
	msgs           int64
	payloadBytes   int64
	frameBytes     int64
	firstSeq       int64
	lastSeq        int64
	firstAt        time.Time
	lastAt         time.Time
	counts         map[string]int
	gameState      int32
	gameStateAt    time.Time
	sawPlaying     bool
	doneAt         time.Time
	lastDoneSeq    int64
	paused         bool
	noMoreData     bool
	currentReplay  string
	screenLocation int32
	gameType       int32
	gsHistory      []capture.GameStateEvent
	gpHistory      []capture.GamePausedEvent
	termDone       bool
	termErr        error
	termEOF        bool
	termAt         time.Time
	termStage      string
	termTrailer    map[string]string
	termCh         chan struct{}
}

func newOracleState() *oracleState {
	return &oracleState{counts: map[string]int{}, termCh: make(chan struct{})}
}

// finish records the terminal state of the Oracle receive loop exactly once.
func (o *oracleState) finish(err error, eof bool, at time.Time, stage string, trailer map[string]string) {
	o.mu.Lock()
	defer o.mu.Unlock()
	if o.termDone {
		return
	}
	o.termDone = true
	o.termErr = err
	o.termEOF = eof
	o.termAt = at
	o.termStage = stage
	o.termTrailer = trailer
	close(o.termCh)
}

func (o *oracleState) observe(rec *capture.MessageRecord, msg *cadeapi.OracleMessage, sm map[string]any, at time.Time, loadReqUnix int64, logf func(string, ...any)) {
	o.mu.Lock()
	defer o.mu.Unlock()
	o.msgs++
	o.payloadBytes += int64(rec.PayloadLen)
	o.frameBytes += int64(rec.FrameLen)
	if o.firstSeq == 0 {
		o.firstSeq = rec.Seq
		o.firstAt = at
	}
	o.lastSeq = rec.Seq
	o.lastAt = at
	content, _ := sm["content"].(string)
	o.counts[content]++
	afterLoad := loadReqUnix > 0 && at.UnixNano() > loadReqUnix
	switch c := msg.GetContent().(type) {
	case *cadeapi.OracleMessage_Gamestate:
		gs := int32(c.Gamestate)
		ev := capture.GameStateEvent{
			Seq: rec.Seq, UTC: utc(at), ElapsedMS: rec.TMS, GameState: gs,
			GameStateName: cadeapi.GameState_name[gs], AfterLoadGame: afterLoad,
		}
		o.gsHistory = append(o.gsHistory, ev)
		o.gameState = gs
		o.gameStateAt = at
		if afterLoad && gs == int32(cadeapi.GameState_PLAYING) {
			o.sawPlaying = true
		}
		if afterLoad && gs == int32(cadeapi.GameState_DONE) {
			o.doneAt = at
			o.lastDoneSeq = rec.Seq
		}
		logf("Oracle: seq=%d gamestate=%s(%d) after_loadgame=%v", rec.Seq, ev.GameStateName, gs, afterLoad)
	case *cadeapi.OracleMessage_Gamepaused:
		gp := c.Gamepaused
		ev := capture.GamePausedEvent{
			Seq: rec.Seq, UTC: utc(at), ElapsedMS: rec.TMS, Paused: gp.GetPaused(), NoMoreData: gp.GetNomoredata(),
			PausedByPlayerID: gp.GetPausedbyplayerid(),
		}
		o.gpHistory = append(o.gpHistory, ev)
		o.paused = gp.GetPaused()
		o.noMoreData = gp.GetNomoredata()
		logf("Oracle: seq=%d gamepaused paused=%v nomoredata=%v pausedbyplayerid=%d", rec.Seq, ev.Paused, ev.NoMoreData, ev.PausedByPlayerID)
	case *cadeapi.OracleMessage_Gametype:
		o.gameType = int32(c.Gametype)
		logf("Oracle: seq=%d gametype=%s(%d)", rec.Seq, cadeapi.GameType_name[o.gameType], o.gameType)
	case *cadeapi.OracleMessage_Currentreplay:
		o.currentReplay = c.Currentreplay.GetReplayfile()
		logf("Oracle: seq=%d currentreplay=%q", rec.Seq, o.currentReplay)
	case *cadeapi.OracleMessage_Currentscreenstate:
		o.screenLocation = int32(c.Currentscreenstate.GetLocation())
		logf("Oracle: seq=%d currentscreenstate=%s(%d)", rec.Seq, cadeapi.ScreenState_Location_name[o.screenLocation], o.screenLocation)
	default:
		b, _ := json.Marshal(sm)
		logf("Oracle: seq=%d %s", rec.Seq, string(b))
	}
}

func (o *oracleState) snapshot() oracleSnapshot {
	o.mu.Lock()
	defer o.mu.Unlock()
	counts := make(map[string]int, len(o.counts))
	for k, v := range o.counts {
		counts[k] = v
	}
	gs := make([]capture.GameStateEvent, len(o.gsHistory))
	copy(gs, o.gsHistory)
	gp := make([]capture.GamePausedEvent, len(o.gpHistory))
	copy(gp, o.gpHistory)
	return oracleSnapshot{
		Msgs: o.msgs, PayloadBytes: o.payloadBytes, FrameBytes: o.frameBytes,
		FirstSeq: o.firstSeq, LastSeq: o.lastSeq, FirstAt: o.firstAt, LastAt: o.lastAt,
		Counts: counts, GameState: o.gameState, GameStateAt: o.gameStateAt,
		SawPlayingAfterLoad: o.sawPlaying, DoneAt: o.doneAt, LastDoneSeq: o.lastDoneSeq,
		Paused: o.paused, NoMoreData: o.noMoreData, CurrentReplay: o.currentReplay,
		ScreenLocation: o.screenLocation, GameType: o.gameType,
		GameStateHistory: gs, GamePausedHistory: gp,
		TermDone: o.termDone, TermErr: o.termErr, TermEOF: o.termEOF, TermAt: o.termAt,
		TermStage: o.termStage, TermTrailer: o.termTrailer,
	}
}

type framesEvent struct {
	rec        *capture.MessageRecord
	summary    protosum.FrameMsgSummary
	recvAt     time.Time
	err        error
	eof        bool
	returnedAt time.Time
	trailer    map[string]string
	stage      string // frames_stream | frames_record | frames_decode
}

type unaryResult struct {
	resp       []byte
	err        error
	returnedAt time.Time
	peer       peer.Peer
}

type oracleResult struct {
	err        error
	eof        bool
	returnedAt time.Time
	trailer    map[string]string
}

// frameRecvMark records when a Frames message was received and the world time
// of its last Frame. It is the raw receive-order view used to define the
// "speed applied" world time: the last frame received strictly before the
// SetGameSpeed attempt started (not the last frame processed by the main loop).
type frameRecvMark struct {
	At     time.Time
	LastMS uint32
}

func (s *session) noteFrameReceived(at time.Time, lastMS uint32) {
	s.frameRecvMu.Lock()
	s.frameRecvMarks = append(s.frameRecvMarks, frameRecvMark{At: at, LastMS: lastMS})
	s.frameRecvMu.Unlock()
}

// lastReceivedFrameTimeBefore returns the last Frame.time of the latest Frames
// message received strictly before t, or 0 when none was received yet.
func (s *session) lastReceivedFrameTimeBefore(t time.Time) uint32 {
	s.frameRecvMu.Lock()
	defer s.frameRecvMu.Unlock()
	var v uint32
	for _, m := range s.frameRecvMarks {
		if m.At.Before(t) {
			v = m.LastMS
		}
	}
	return v
}

// externalStopRequested reports whether the signal-aware session context has
// been cancelled from outside (Ctrl+C / CTRL_BREAK). Local framesCancel and
// oracleCancel only cancel child contexts, never signalCtx.
func (s *session) externalStopRequested() bool {
	return s.signalCtx != nil && s.signalCtx.Err() != nil
}

// finalizeExternalSignalOutcome classifies an external stop after the decision
// was recorded as external_signal. A controlled partial success requires that
// at least one Frames message actually flowed (or a skip-load diagnostic, which
// has no Frames by design). An early signal — before Frames opened or before
// the first Frames message — is an incomplete capture: record a failure so the
// result is failed/exit 1 and verify rejects it (task-13 P3). This replaces the
// task-11 behaviour where an early Ctrl+C reported exit 0/success while verify
// rejected the capture.
func (s *session) finalizeExternalSignalOutcome() {
	if s.cfg.SkipLoad {
		return
	}
	if s.framesMessages == 0 {
		_ = s.setFailure("frames", "external_signal_before_first_frame",
			fmt.Errorf("external signal received before any Frames message flowed (frames_opened=%v); no replay data was captured, so this early stop is an incomplete capture, not a controlled partial success", s.framesOpened))
		return
	}
	// Frames flowed, so this is a controlled partial stop — unless the requested
	// speed was never confirmed: in that case verify's acceleration_observed /
	// call-sequence checks would reject the capture, so the session must not
	// report success either. An in-flight SetGameSpeed is allowed to finish
	// (performSetGameSpeed is not cancelled by the signal), so an active stop
	// shortly after the first Frames message normally reaches this with
	// speedEffectiveSuccess=true.
	if s.cfg.Speed != "none" && !s.speedEffectiveSuccess {
		_ = s.setFailure("speed", "external_signal_before_speed_applied",
			fmt.Errorf("external signal received after %d Frames messages but before the requested SetGameSpeed (%s) was confirmed; the capture is an incomplete partial stop, not a controlled success", s.framesMessages, s.cfg.Speed))
	}
}

type session struct {
	cfg      Config
	start    time.Time
	rec      *capture.Recorder
	log      *logger
	settings *rtcfg.Material
	summary  *rtcfg.Summary

	// identity / preflight
	preflight capture.PreflightInfo
	lifecycle capture.EngineLifecycle
	replay    capture.ReplayInfo
	endpoint  capture.EndpointInfo
	info      *cadeapi.InfoResponse
	calls     []*capture.CallRecord
	nextCall  int
	notes     []string

	infoCall   *capture.CallRecord
	oracleCall *capture.CallRecord
	accessCall *capture.CallRecord
	loadCall   *capture.CallRecord
	framesCall *capture.CallRecord

	// connections / streams
	conn             *grpc.ClientConn
	connClosedAt     time.Time
	oracleStream     grpc.ClientStream
	oracleCancel     context.CancelFunc
	oracleDone       chan oracleResult
	oracleMu         sync.Mutex
	oracleStopped    bool
	oracle           *oracleState
	oraclePeerAddr   string
	oracleCancelAt   time.Time
	oracleReturnedAt time.Time
	oracleReturnErr  error
	oracleEOF        bool
	oracleTrailer    map[string]string
	// oracleCancelTimeout bounds the wait for Oracle RecvMsg after cancel;
	// zero means 5 seconds. Tests override it.
	oracleCancelTimeout time.Duration
	// signalCtx is the signal-aware session context. Streams are deliberately
	// NOT derived from it (WithoutCancel): an external signal is observed by
	// the loops, which then tear down Frames and Oracle in order so that
	// external_signal is a normal controlled stop rather than a stream error.
	signalCtx context.Context

	loadRequestedUnix atomic.Int64
	loadRequestedAt   time.Time
	loadReqBytes      []byte
	loadReqSeq        int64
	loadReqAt         time.Time

	// frames stats
	framesOpened            bool
	framesMessages          int64
	framesTotal             int64
	framesPayloadBytes      int64
	framesFrameBytes        int64
	framesPatchBytes        int64
	framesReversePatchBytes int64
	framesEvents            int64
	framesCommands          int64
	framesMetrics           int64
	framesTimestepsSkipped  int64
	framesSkippedTimesteps  int64
	framesFirstTime         uint32
	framesLastTime          uint32
	framesMaxTime           uint32
	framesFirstMessageAt    time.Time
	firstFramesSeq          int64
	framesFirstAt           time.Time
	framesLastAt            time.Time
	framesStartedAt         time.Time
	lastFramesMessageAt     time.Time
	lastFramesSeq           int64
	lastFramesRec           *capture.MessageRecord
	lastFramesSummary       protosum.FrameMsgSummary
	frameRecvMu             sync.Mutex
	frameRecvMarks          []frameRecvMark
	framesPeerAddr          string
	framesCancelCalledAt    time.Time
	framesReturnedAt        time.Time
	framesReturnErr         error
	framesEOF               bool
	framesTrailer           map[string]string
	messagesAfterDecision   int64
	messagesAfterCancel     int64

	// end decision
	decisionRule    string
	decisionSummary string
	decisionAt      time.Time
	endSignals      []string
	failStage       string
	failKind        string
	failErr         error
	warnings        []string

	// SetGameSpeed control and acceleration measurement
	speedPlan                   []capture.SpeedPlanEntry
	speedAttempts               []capture.SpeedAttempt
	speedPlanIndex              int
	speedTriesForCurrent        int
	speedNextAt                 time.Time
	speedDone                   bool
	speedEffective              string
	speedEffectiveValue         int32
	speedEffectiveName          string
	speedEffectiveSuccess       bool
	speedFallbackUsed           bool
	speedFallbackReason         string
	speedAppliedAt              time.Time
	speedWorldAtApplied         uint32
	speedWorldBasis             string
	frameDeltaHist              map[string]int
	havePrevFrame               bool
	prevFrameTime               uint32
	maxFrameDeltaMS             int64
	timeDecreases               int
	gapsOver50MS                int64
	framesWithTimestepsSkipped  int64
	framesWithSkippedTimesteps  int64
	maxTimestepsSkippedPerFrame uint32

	// shutdown
	shutdownEvents []capture.TimedEvent
	manifestAt     time.Time
}

func utc(t time.Time) string {
	if t.IsZero() {
		return ""
	}
	return t.UTC().Format(time.RFC3339Nano)
}

func (s *session) ms(t time.Time) float64 {
	return float64(t.Sub(s.start).Nanoseconds()) / 1e6
}

func (s *session) logf(format string, args ...any) {
	if s.log != nil {
		s.log.Logf(format, args...)
	}
}

func (s *session) event(name string) {
	now := time.Now().UTC()
	s.shutdownEvents = append(s.shutdownEvents, capture.TimedEvent{UTC: utc(now), ElapsedMS: s.ms(now), Event: name})
}

func (s *session) newCallID() int {
	s.nextCall = 1 + s.nextCall
	return s.nextCall
}

func grpcStatusOf(err error) *status.Status {
	if err == nil {
		return status.New(codes.OK, "")
	}
	if errors.Is(err, context.Canceled) {
		return status.New(codes.Canceled, err.Error())
	}
	if errors.Is(err, context.DeadlineExceeded) {
		return status.New(codes.DeadlineExceeded, err.Error())
	}
	return status.Convert(err)
}

func fillCallError(call *capture.CallRecord, err error) {
	st := grpcStatusOf(err)
	call.GRPCCode = st.Code().String()
	call.GRPCCodeNum = int(st.Code())
	call.GRPCMessage = st.Message()
	call.Outcome = "error:" + st.Code().String()
}

func trailerMap(md metadata.MD) map[string]string {
	if len(md) == 0 {
		return nil
	}
	out := make(map[string]string, len(md))
	for k, v := range md {
		out[k] = strings.Join(v, ",")
	}
	return out
}

func statusFromErr(err error, EOF bool) (code string, num int, msg string) {
	if err == nil || EOF {
		return "OK", 0, ""
	}
	st := grpcStatusOf(err)
	return st.Code().String(), int(st.Code()), st.Message()
}

// Run executes a capture session and always attempts to write a manifest once
// the output directory has been created.
func Run(parent context.Context, cfg Config) error {
	cfg.ApplyDefaults()
	if err := cfg.Validate(); err != nil {
		return err
	}
	outDir, err := filepath.Abs(cfg.OutDir)
	if err != nil {
		return err
	}
	cfg.OutDir = outDir
	if !cfg.SkipLoad {
		rp, err := filepath.Abs(cfg.ReplayPath)
		if err != nil {
			return err
		}
		cfg.ReplayPath = rp
	}

	started := time.Now().UTC()
	settings, summary, err := rtcfg.Load(cfg.RuntimeSettingsPath)
	if err != nil {
		return err
	}
	replay := capture.ReplayInfo{Path: cfg.ReplayPath, Cloud: false, LoadGameRPC: "loadreplay{filepath,cloud:false}"}
	if !cfg.SkipLoad {
		size, sum, err := hashFile(cfg.ReplayPath)
		if err != nil {
			return fmt.Errorf("replay: %w", err)
		}
		replay.Size = size
		replay.SHA256 = sum
	}

	return runLoaded(parent, cfg, started, settings, summary, replay)
}

// runLoaded is Run after runtime-settings and replay hashing; tests use it with
// in-memory credentials and a fake engine.
func runLoaded(parent context.Context, cfg Config, started time.Time, settings *rtcfg.Material, summary *rtcfg.Summary, replay capture.ReplayInfo) error {
	rec, err := capture.NewRecorder(cfg.OutDir, cfg.ChunkMaxBytes, started, nil)
	if err != nil {
		return err
	}
	log, err := newLogger(filepath.Join(cfg.OutDir, "session.log"), started)
	if err != nil {
		return err
	}
	s := &session{
		cfg: cfg, start: started, rec: rec, log: log, settings: settings, summary: summary,
		replay: replay, oracle: newOracleState(), frameDeltaHist: map[string]int{},
	}
	s.speedPlan = speedPlanFor(cfg.Speed)
	defer log.Close()
	exe, _ := os.Executable()
	wd, _ := os.Getwd()
	s.logf("gocade %s (capture format %s); go=%s %s/%s", svcVersion, capture.FormatVersion, runtime.Version(), runtime.GOOS, runtime.GOARCH)
	s.logf("command: %s", strings.Join(os.Args, " "))
	s.logf("runtime-settings: path=%q sha256=%s top_level_keys=%d grpcssl_keys=%d target_name_override=%q aes_key_bytes=%d rsa_bits=%d",
		summary.Path, summary.FileSHA256, summary.TopLevelKeyCount, len(summary.GrpcSSLKeyNames), summary.ServerNameOverride, summary.AESKeyBytes, summary.RSAPublicKeyBits)
	s.logf("fingerprints: root_pem_sha256=%s root_der_sha256=%s client_cert_der_sha256=%s client_subject=%q",
		summary.RootCertificatePEMSHA256, summary.RootCertificateDERSHA256, summary.ClientCertificateDERSHA256, summary.ClientCertificateSubject)
	if cfg.SkipLoad {
		s.logf("replay: (skip-load diagnostic mode; no replay loaded)")
	} else {
		s.logf("replay: path=%q size=%d sha256=%s", replay.Path, replay.Size, replay.SHA256)
	}
	if cfg.Speed == "none" {
		s.logf("speed: --speed none; no SetGameSpeed call will be made")
	} else {
		parts := make([]string, 0, len(s.speedPlan))
		for _, e := range s.speedPlan {
			parts = append(parts, fmt.Sprintf("%s(%s=%d)", e.Speed, e.Name, e.Value))
		}
		s.logf("speed: requested=%s; fallback plan=[%s]; attempts_per_speed=%d retry_delay=%s; will call SetGameSpeed after the Frames stream is subscribed and frames are flowing", cfg.Speed, strings.Join(parts, " -> "), cfg.SpeedAttemptsPerSpeed, cfg.SpeedRetryDelay)
	}
	_ = exe
	_ = wd

	execErr := s.execute(parent)
	if execErr != nil && s.failErr == nil {
		s.setFailure("session", "unexpected_error", execErr)
	}
	if execErr == nil && s.failErr != nil {
		execErr = s.failErr
	}
	if s.decisionRule == "" {
		if execErr != nil {
			if s.failStage != "" {
				s.decisionRule = s.failStage + "_error"
			} else {
				s.decisionRule = "error"
			}
			s.decisionSummary = execErr.Error()
		} else {
			s.decisionRule = "unknown"
			s.decisionSummary = "session finished without an explicit end decision"
		}
	}
	if finErr := s.finalize(execErr); finErr != nil {
		if execErr != nil {
			return fmt.Errorf("%v; finalize: %v", execErr, finErr)
		}
		return finErr
	}
	return execErr
}

func hashFile(path string) (int64, string, error) {
	f, err := os.Open(path)
	if err != nil {
		return 0, "", err
	}
	defer f.Close()
	h := sha256.New()
	n, err := io.Copy(h, f)
	if err != nil {
		return 0, "", err
	}
	return n, hex.EncodeToString(h.Sum(nil)), nil
}

func (s *session) execute(parent context.Context) error {
	if err := s.doPreflight(); err != nil {
		return s.setFailure("preflight", "precondition_failed", err)
	}
	lc, err := s.prepareEngine()
	s.lifecycle = lc
	if err != nil {
		return s.setFailure("engine", "engine_prepare_failed", err)
	}
	ctx, stop := signal.NotifyContext(parent, os.Interrupt)
	defer stop()
	s.signalCtx = ctx

	creds, err := s.tlsCredentials()
	if err != nil {
		return s.setFailure("tls", "tls_config_failed", err)
	}
	conn, err := grpc.NewClient(s.cfg.Target,
		grpc.WithTransportCredentials(creds),
		grpc.WithDefaultCallOptions(grpc.MaxCallRecvMsgSize(maxRecvMsgSize), grpc.ForceCodec(wire.RawCodec{})),
		grpc.WithUserAgent("gocade/"+svcVersion),
	)
	if err != nil {
		return s.setFailure("grpc", "client_create_failed", fmt.Errorf("grpc.NewClient: %w", err))
	}
	s.conn = conn
	defer func() {
		s.connClosedAt = time.Now().UTC()
		s.event("conn.Close()")
		_ = conn.Close()
	}()

	if err := s.waitEngineReady(ctx); err != nil {
		return s.setFailure("engine", "engine_not_ready", err)
	}
	if err := s.doInfo(ctx); err != nil {
		return s.setFailure("info", "info_failed", err)
	}
	if err := s.startOracle(ctx); err != nil {
		return s.setFailure("oracle_open", "oracle_open_failed", err)
	}
	defer s.stopOracle()

	if s.info.GetApiversion() >= 12 {
		if err := s.doAccessFlag(ctx); err != nil {
			return err
		}
	} else {
		s.logf("AccessFlag: skipped because apiversion=%d < 12", s.info.GetApiversion())
	}
	if s.info.GetApiversion() < 11 {
		s.notes = append(s.notes, fmt.Sprintf("apiversion=%d < 11: Oracle not supported by Capture Age", s.info.GetApiversion()))
	}
	return s.doLoadAndFrames(ctx)
}

// waitEngineReady retries an unrecorded, read-only Info RPC on the main
// connection after a pure-Go launch. It does not touch the recorder: the first
// recorded message remains the c2s Info request in doInfo. Attach mode skips
// this because the engine is already established.
func (s *session) waitEngineReady(ctx context.Context) error {
	if s.lifecycle.ResolvedMode != "launch" {
		return nil
	}
	deadline := time.Now().Add(60 * time.Second)
	if s.cfg.StartTimeout > 0 && s.cfg.StartTimeout < 60*time.Second {
		deadline = time.Now().Add(s.cfg.StartTimeout)
	}
	attempt := 0
	for {
		attempt++
		pctx, cancel := context.WithTimeout(ctx, 3*time.Second)
		var resp []byte
		err := s.conn.Invoke(pctx, wire.PathInfo, []byte{}, &resp, grpc.ForceCodec(wire.RawCodec{}), grpc.MaxCallRecvMsgSize(maxRecvMsgSize))
		cancel()
		if err == nil {
			s.logf("engine: readiness Info RPC succeeded after %d attempt(s) (%d response bytes)", attempt, len(resp))
			return nil
		}
		if ctx.Err() != nil {
			return ctx.Err()
		}
		if time.Now().After(deadline) {
			return fmt.Errorf("engine listener is up but Info did not succeed within the readiness window (%d attempt(s)): %v", attempt, err)
		}
		if attempt == 1 || attempt%5 == 0 {
			s.logf("engine: waiting for mTLS Info readiness (attempt %d): %v", attempt, err)
		}
		select {
		case <-ctx.Done():
			return ctx.Err()
		case <-time.After(500 * time.Millisecond):
		}
	}
}

func (s *session) tlsCredentials() (credentials.TransportCredentials, error) {
	cfg, err := rtcfg.ClientTLSConfig(s.settings, true)
	if err != nil {
		return nil, err
	}
	return credentials.NewTLS(cfg), nil
}

func tlsVersionName(v uint16) string {
	switch v {
	case tls.VersionTLS13:
		return "TLS 1.3"
	case tls.VersionTLS12:
		return "TLS 1.2"
	case tls.VersionTLS11:
		return "TLS 1.1"
	case tls.VersionTLS10:
		return "TLS 1.0"
	default:
		return fmt.Sprintf("0x%04x", v)
	}
}

func (s *session) doPreflight() error {
	pf := capture.PreflightInfo{CheckedUTC: utc(time.Now().UTC())}
	caProcs, caErr := engine.CaptureAgeProcesses()
	if caErr != nil {
		s.logf("preflight: WARNING cannot enumerate Capture Age processes: %v", caErr)
		s.notes = append(s.notes, "preflight: tasklist failed for Capture Age check: "+caErr.Error())
	}
	gameProcs, gErr := engine.GameProcesses()
	if gErr != nil {
		s.logf("preflight: WARNING cannot enumerate game processes: %v", gErr)
	}
	listeners := engine.Listeners(4341)
	clients := engine.ClientConnections(4341)
	clientSet := map[int]bool{}
	for _, l := range listeners {
		clientSet[l.PID] = true
	}
	caNet := []capture.ConnInfo{}
	for _, c := range clients {
		if c.PID > 0 && !clientSet[c.PID] {
			caNet = append(caNet, c)
		}
	}
	reachable := engine.TCPReachable(s.cfg.Target, 2*time.Second)
	pf.CaptureAgeProcesses = nonNilProcs(caProcs)
	pf.GameProcesses = nonNilProcs(gameProcs)
	pf.Listeners4341 = nonNilListeners(listeners)
	pf.ClientConnections4341 = nonNilConns(clients)
	pf.CaptureAgeViaNetstat = nonNilConns(caNet)
	pf.ReachableBefore = reachable
	pf.SingleGameSession = len(gameProcs) <= 1
	s.preflight = pf
	s.logf("preflight: captureage_processes(tasklist)=%v game_processes(tasklist+netstat)=%v listeners_4341=%v client_connections_4341=%v other_clients=%v target=%s reachable=%v", procsJSON(pf.CaptureAgeProcesses), procsJSON(pf.GameProcesses), listenersJSON(pf.Listeners4341), connsJSON(pf.ClientConnections4341), connsJSON(pf.CaptureAgeViaNetstat), s.cfg.Target, reachable)
	if len(caProcs) > 0 {
		return fmt.Errorf("Capture Age is running (%s); refusing to start while Capture Age is present", procsJSON(pf.CaptureAgeProcesses))
	}
	if len(caNet) > 0 {
		return fmt.Errorf("another client is connected to the engine port 4341 (likely Capture Age; detected via netstat because tasklist may not see processes in this context): %s; refusing to start while another client is attached", connsJSON(caNet))
	}
	if len(gameProcs) > 1 {
		return fmt.Errorf("multiple game processes are running (%s); only one game session is allowed", procsJSON(pf.GameProcesses))
	}
	if len(gameProcs) == 0 && reachable {
		s.notes = append(s.notes, "target 4341 is reachable but no listener owner was returned by netstat; engine process identity unverified")
	}
	return nil
}

func nonNilConns(p []capture.ConnInfo) []capture.ConnInfo {
	if p == nil {
		return []capture.ConnInfo{}
	}
	return p
}

func connsJSON(p []capture.ConnInfo) string {
	b, _ := json.Marshal(p)
	return string(b)
}

func nonNilProcs(p []capture.ProcessInfo) []capture.ProcessInfo {
	if p == nil {
		return []capture.ProcessInfo{}
	}
	return p
}

func nonNilListeners(p []capture.ListenerInfo) []capture.ListenerInfo {
	if p == nil {
		return []capture.ListenerInfo{}
	}
	return p
}

func procsJSON(p []capture.ProcessInfo) string {
	b, _ := json.Marshal(p)
	return string(b)
}

func listenersJSON(p []capture.ListenerInfo) string {
	b, _ := json.Marshal(p)
	return string(b)
}

func (s *session) lifecycleEvent(lc *capture.EngineLifecycle, format string, args ...any) {
	msg := fmt.Sprintf(format, args...)
	now := time.Now().UTC()
	lc.Events = append(lc.Events, capture.TimedEvent{UTC: utc(now), ElapsedMS: s.ms(now), Event: msg})
	s.logf("engine: %s", msg)
}

func (s *session) prepareEngine() (capture.EngineLifecycle, error) {
	lc := capture.EngineLifecycle{
		RequestedMode:   s.cfg.EngineMode,
		Target:          s.cfg.Target,
		ReachableBefore: s.preflight.ReachableBefore,
		Events:          []capture.TimedEvent{},
	}
	curProcs, _ := engine.GameProcesses()
	lc.OriginalPIDs = engine.PIDs(curProcs)
	if lc.OriginalPIDs == nil {
		lc.OriginalPIDs = []int{}
	}
	attachExisting := func(resolved string) error {
		lc.ResolvedMode = resolved
		now := time.Now().UTC()
		lc.TargetReachableUTC = utc(now)
		cur, _ := engine.GameProcesses()
		lc.NewPIDs = engine.PIDs(cur)
		if lc.NewPIDs == nil {
			lc.NewPIDs = []int{}
		}
		s.lifecycleEvent(&lc, "attached to existing engine at %s (game pids=%v)", s.cfg.Target, lc.NewPIDs)
		return nil
	}
	launch := func() error {
		lc.ResolvedMode = "launch"
		lc.LaunchCommand = engine.LaunchSteamCommand()
		launchAt := time.Now().UTC()
		lc.LaunchedUTC = utc(launchAt)
		s.lifecycleEvent(&lc, "launching engine via pure-Go ShellExecuteExW: %s", strings.Join(lc.LaunchCommand, " "))
		launchErr := engine.LaunchViaSteam(s.logf)
		if launchErr != nil {
			// Only a failed ShellExecuteExW call triggers the fallback. A
			// successful call is never retried, because a second URL/applaunch
			// could start a second game instance.
			lc.LaunchCommand = append(lc.LaunchCommand, "fallback=CreateProcess(steam.exe -applaunch 813780)")
			s.lifecycleEvent(&lc, "ShellExecuteExW failed: %v; falling back to CreateProcessW steam.exe -applaunch 813780", launchErr)
			if err := engine.LaunchSteamAppLaunch(s.logf); err != nil {
				return fmt.Errorf("both pure-Go Steam launch methods failed: ShellExecuteExW: %v; steam.exe -applaunch: %v", launchErr, err)
			}
		}
		// Readiness is the listener plus the mTLS Info retry in
		// waitEngineReady. Process visibility is not required: a Low-integrity
		// process cannot enumerate the engine, and a slow start may not show a
		// process for several seconds.
		reach, err := engine.WaitForTarget(s.cfg.Target, s.cfg.StartTimeout)
		if err != nil {
			return fmt.Errorf("no engine listener after pure-Go Steam launch: %w", err)
		}
		lc.TargetReachableUTC = utc(reach)
		lc.TargetWaitMS = float64(reach.Sub(launchAt).Nanoseconds()) / 1e6
		s.lifecycleEvent(&lc, "target %s reachable after %.0f ms", s.cfg.Target, lc.TargetWaitMS)
		procs, perr := engine.GameProcesses()
		if perr == nil {
			lc.NewPIDs = engine.PIDs(procs)
		}
		if len(lc.NewPIDs) == 0 {
			s.lifecycleEvent(&lc, "engine process not visible in this context; listener owner PID comes from the TCP table")
		} else {
			s.lifecycleEvent(&lc, "new engine process(es) observed: %v", lc.NewPIDs)
		}
		return nil
	}

	switch s.cfg.EngineMode {
	case "attach":
		if !lc.ReachableBefore {
			return lc, fmt.Errorf("--engine attach: target %s is not reachable", s.cfg.Target)
		}
		if err := attachExisting("attach"); err != nil {
			return lc, err
		}
	case "auto", "launch":
		if lc.ReachableBefore {
			if err := attachExisting("attach_existing"); err != nil {
				return lc, err
			}
		} else {
			if err := launch(); err != nil {
				return lc, err
			}
		}
	case "restart":
		if len(curProcs) > 0 {
			orig, cmd, stoppedAt, err := engine.StopGameProcesses(s.logf)
			lc.OriginalPIDs = engine.PIDs(orig)
			lc.StopCommand = cmd
			lc.StopMethod = engine.StopMethod
			lc.StoppedUTC = stoppedAt
			if err != nil {
				return lc, fmt.Errorf("stopping original engine: %w", err)
			}
			s.lifecycleEvent(&lc, "stopped original engine pid(s) %v at %s via %s", lc.OriginalPIDs, stoppedAt, lc.StopMethod)
			if err := engine.WaitForTargetClosed(s.cfg.Target, 15*time.Second); err != nil {
				return lc, fmt.Errorf("old engine listener still open after stop: %w", err)
			}
			time.Sleep(2 * time.Second)
		} else {
			s.lifecycleEvent(&lc, "restart requested but no original AoE2DE_s.exe process was running")
		}
		if err := launch(); err != nil {
			return lc, err
		}
	}
	if lc.NewPIDs == nil {
		lc.NewPIDs = []int{}
	}
	// Wait a little after the listener appears; the game may still be starting.
	if lc.ResolvedMode == "launch" {
		time.Sleep(s.cfg.PostListenDelay)
	}
	procs, err := engine.GameProcesses()
	if err == nil {
		if len(procs) == 0 {
			s.notes = append(s.notes, "engine process list was empty while target was reachable")
		} else if len(procs) > 1 {
			return lc, fmt.Errorf("multiple game processes running after prepare: %v", engine.PIDs(procs))
		}
		if len(procs) > 0 {
			lc.NewPIDs = engine.PIDs(procs)
		}
	}
	return lc, nil
}

func (s *session) recordRequest(dir, stream, rpc, path, kind string, callID int, payload []byte) (*capture.MessageRecord, error) {
	return s.rec.RecordAt(capture.Header{Dir: dir, Stream: stream, RPC: rpc, Path: path, Kind: kind, CallID: callID, Attempt: 1}, payload, time.Now().UTC())
}

func (s *session) doInfo(ctx context.Context) error {
	call := &capture.CallRecord{CallID: s.newCallID(), RPC: "Info", Method: wire.PathInfo, Kind: "unary", Attempt: 1}
	s.infoCall = call
	s.calls = append(s.calls, call)
	start := time.Now().UTC()
	call.StartedUTC = utc(start)
	call.StartedTMS = s.ms(start)
	reqBytes, err := proto.Marshal(&cadeapi.InfoRequest{})
	if err != nil {
		return err
	}
	rec, err := s.recordRequest("c2s", "control", "Info", wire.PathInfo, "unary_request", call.CallID, reqBytes)
	if err != nil {
		return err
	}
	call.RequestSeq = rec.Seq
	call.RequestBytes = len(reqBytes)
	call.RequestSHA256 = rec.PayloadSHA256
	var resp []byte
	var p peer.Peer
	ictx, cancel := context.WithTimeout(ctx, s.cfg.InfoTimeout)
	err = s.conn.Invoke(ictx, wire.PathInfo, reqBytes, &resp, grpc.ForceCodec(wire.RawCodec{}), grpc.MaxCallRecvMsgSize(maxRecvMsgSize), grpc.Peer(&p))
	cancel()
	retAt := time.Now().UTC()
	call.EndedUTC = utc(retAt)
	call.EndedTMS = s.ms(retAt)
	call.DurationMS = float64(retAt.Sub(start).Nanoseconds()) / 1e6
	call.Attempt = 1
	if err != nil {
		fillCallError(call, err)
		return fmt.Errorf("Info: %w", grpcStatusOf(err).Err())
	}
	rec2, err := s.rec.RecordAt(capture.Header{Dir: "s2c", Stream: "control", RPC: "Info", Path: wire.PathInfo, Kind: "unary_response", CallID: call.CallID, Attempt: 1}, resp, retAt)
	if err != nil {
		return err
	}
	call.ResponseSeq = rec2.Seq
	call.ResponseBytes = len(resp)
	call.ResponseSHA256 = rec2.PayloadSHA256
	call.ResponseUTC = utc(retAt)
	call.GRPCCode = "OK"
	call.Outcome = "OK"
	info := &cadeapi.InfoResponse{}
	if err := proto.Unmarshal(resp, info); err != nil {
		call.Outcome = "decode_error"
		return fmt.Errorf("InfoResponse decode: %w", err)
	}
	s.info = info
	s.endpoint = s.buildEndpoint(p)
	s.logf("Info: OK in %.1f ms; gameversion=%d apiversion=%d enabledmods=%d disabledmods=%d languagecode=%q selectedgame=%s(%d) basedirectory=%q",
		call.DurationMS, info.GetGameversion(), info.GetApiversion(), len(info.GetEnabledmoddirectories()), len(info.GetDisabledmoddirectories()), info.GetLanguagecode(), cadeapi.SelectedGame_name[int32(info.GetSelectedgame().GetEnumvalue())], info.GetSelectedgame().GetEnumvalue(), info.GetBasedirectory())
	s.logf("TLS: peer=%s version=%s cipher=%s alpn=%q server_name=%q server_cert_der_sha256=%s verified_chains=%d",
		s.endpoint.PeerAddr, s.endpoint.TLSVersion, s.endpoint.TLSCipherSuite, s.endpoint.ALPN, s.endpoint.ServerName, s.endpoint.ServerCertificateDERSHA256, s.endpoint.VerifiedChainsCount)
	s.event("Info OK")
	return nil
}

func (s *session) buildEndpoint(p peer.Peer) capture.EndpointInfo {
	ep := capture.EndpointInfo{
		Target:                     s.cfg.Target,
		ServerName:                 s.summary.ServerNameOverride,
		ClientCertificateSubject:   s.summary.ClientCertificateSubject,
		ClientCertificateDERSHA256: s.summary.ClientCertificateDERSHA256,
		ClientCertificateSerial:    s.summary.ClientCertificateSerial,
		RootCertificatePEMSHA256:   s.summary.RootCertificatePEMSHA256,
		PeerObservedOn:             "Info unary response (grpc.Peer AuthInfo TLSInfo)",
	}
	if p.Addr != nil {
		ep.PeerAddr = p.Addr.String()
	}
	ti, ok := p.AuthInfo.(credentials.TLSInfo)
	if !ok {
		return ep
	}
	st := ti.State
	ep.TLSVersion = tlsVersionName(st.Version)
	ep.TLSCipherSuite = tls.CipherSuiteName(st.CipherSuite)
	ep.ALPN = st.NegotiatedProtocol
	if st.ServerName != "" {
		ep.ServerName = st.ServerName
	}
	ep.VerifiedChainsCount = len(st.VerifiedChains)
	ep.CertificateVerification = "pinned-root X.509 chain verification + CN/SAN identity check in tls.Config.VerifyConnection, because Go's standard verifier rejects the legacy CN-only server certificate (no SAN)"
	if len(st.PeerCertificates) > 0 {
		if chains, verr := rtcfg.VerifyServerChain(st.PeerCertificates, s.settings); verr == nil && chains > ep.VerifiedChainsCount {
			ep.VerifiedChainsCount = chains
		}
	}
	if len(st.PeerCertificates) > 0 {
		leaf := st.PeerCertificates[0]
		sum := sha256.Sum256(leaf.Raw)
		ep.ServerCertificateSubject = leaf.Subject.String()
		ep.ServerCertificateDERSHA256 = hex.EncodeToString(sum[:])
		ep.ServerCertificateNotBefore = utc(leaf.NotBefore)
		ep.ServerCertificateNotAfter = utc(leaf.NotAfter)
		ep.ServerCertificateDNSNames = leaf.DNSNames
	}
	return ep
}

func (s *session) startOracle(ctx context.Context) error {
	if s.info.GetApiversion() < 11 {
		s.logf("Oracle: skipped because apiversion=%d < 11", s.info.GetApiversion())
		return nil
	}
	call := &capture.CallRecord{CallID: s.newCallID(), RPC: "Oracle", Method: wire.PathOracle, Kind: "bidi_stream", Attempt: 1}
	s.oracleCall = call
	s.calls = append(s.calls, call)
	start := time.Now().UTC()
	call.StartedUTC = utc(start)
	call.StartedTMS = s.ms(start)
	// Oracle must not be cancelled implicitly by the signal context: external
	// signals are observed by the loops and tear down Frames first, then Oracle
	// in stopOracle, so the recorded cancel/return order is a normal teardown.
	octx, cancel := context.WithCancel(context.WithoutCancel(ctx))
	s.oracleCancel = cancel
	desc := &grpc.StreamDesc{StreamName: "Oracle", ServerStreams: true, ClientStreams: true}
	var p peer.Peer
	stream, err := s.conn.NewStream(octx, desc, wire.PathOracle, grpc.ForceCodec(wire.RawCodec{}), grpc.MaxCallRecvMsgSize(maxRecvMsgSize), grpc.Peer(&p))
	if err != nil {
		fillCallError(call, err)
		call.EndedUTC = utc(time.Now().UTC())
		call.EndedTMS = s.ms(time.Now().UTC())
		cancel()
		return fmt.Errorf("Oracle open: %w", err)
	}
	if p.Addr != nil {
		s.oraclePeerAddr = p.Addr.String()
	}
	s.oracleStream = stream
	s.oracleDone = make(chan oracleResult, 1)
	go s.oracleRecvLoop(octx, stream, call)

	prayerBytes, err := proto.Marshal(&cadeapi.OraclePrayer{Content: &cadeapi.OraclePrayer_Inforequest{Inforequest: &cadeapi.OraclePrayer_InfoRequest{}}})
	if err != nil {
		cancel()
		return err
	}
	rec, err := s.recordRequest("c2s", "oracle", "Oracle", wire.PathOracle, "bidi_request", call.CallID, prayerBytes)
	if err != nil {
		cancel()
		return err
	}
	call.RequestSeq = rec.Seq
	call.RequestBytes = len(prayerBytes)
	call.RequestSHA256 = rec.PayloadSHA256
	if err := stream.SendMsg(prayerBytes); err != nil {
		fillCallError(call, err)
		cancel()
		return fmt.Errorf("Oracle send inforequest: %w", err)
	}
	s.logf("Oracle: bidi stream opened (call_id=%d, peer=%s); inforequest sent (seq=%d, payload=%d bytes, empty InfoRequest)", call.CallID, s.oraclePeerAddr, rec.Seq, len(prayerBytes))
	return nil
}

func (s *session) oracleRecvLoop(ctx context.Context, stream grpc.ClientStream, call *capture.CallRecord) {
	for {
		var payload []byte
		err := stream.RecvMsg(&payload)
		at := time.Now().UTC()
		if err != nil {
			tr := trailerMap(stream.Trailer())
			isEOF := err == io.EOF
			s.oracle.finish(err, isEOF, at, "oracle_recv", tr)
			return
		}
		if s.cfg.FaultInject == "oracle_record" {
			s.oracle.finish(fmt.Errorf("fault injection: oracle_record (record/write failure before persisting seq after %d messages)", s.oracle.msgs), false, at, "oracle_record", nil)
			return
		}
		rec, rerr := s.rec.RecordAt(capture.Header{Dir: "s2c", Stream: "oracle", RPC: "Oracle", Path: wire.PathOracle, Kind: "bidi_message", CallID: call.CallID, Attempt: 1}, payload, at)
		if rerr != nil {
			s.oracle.finish(fmt.Errorf("recording Oracle message: %w", rerr), false, at, "oracle_record", nil)
			return
		}
		if s.cfg.FaultInject == "oracle_decode" {
			s.oracle.finish(fmt.Errorf("fault injection: oracle_decode at seq=%d", rec.Seq), false, at, "oracle_decode", nil)
			return
		}
		msg, derr := protosum.DecodeOracle(payload)
		if derr != nil {
			s.logf("Oracle: decode error at seq=%d: %v", rec.Seq, derr)
			s.oracle.finish(derr, false, at, "oracle_decode", nil)
			return
		}
		sm := protosum.SummarizeOracle(msg)
		s.oracle.observe(rec, msg, sm, at, s.loadRequestedUnix.Load(), s.logf)
		if s.cfg.FaultInject == "oracle_stream_error" {
			s.oracle.finish(status.Error(codes.Internal, "fault injection: oracle_stream_error"), false, time.Now().UTC(), "oracle_recv", nil)
			return
		}
	}
}

func (s *session) stopOracle() {
	// Final Oracle terminal check BEFORE our own cancel is issued. The main
	// loop only polls every 250 ms, so an Oracle stream that failed between the
	// last poll and the Frames terminal event (or an external/smoke/max-duration
	// stop) would otherwise be cancelled first and its error swallowed. Any
	// terminal state observed while oracleCancelAt is still zero happened
	// without a local cancel and is therefore a failure.
	pre := s.oracle.snapshot()
	if pre.TermDone {
		_ = s.oracleTerminalFailure(pre, !s.oracleCancelAt.IsZero())
		if s.failErr == nil && s.oracleCancelAt.IsZero() && s.externalStopRequested() && pre.TermStage == "oracle_recv" && (pre.TermEOF || (pre.TermErr != nil && grpcStatusOf(pre.TermErr).Code() == codes.Canceled)) {
			// The external signal already cancelled the Oracle stream before
			// stopOracle ran. Record that instant as the cancel origin so the
			// recorded cancel/return order is a normal teardown (equal times).
			s.oracleCancelAt = pre.TermAt
			s.event("oracleCancel() [external signal]")
		}
	}
	s.oracleMu.Lock()
	if s.oracleStopped || s.oracleCancel == nil {
		s.oracleMu.Unlock()
		return
	}
	s.oracleStopped = true
	s.oracleMu.Unlock()
	if s.oracleCancelAt.IsZero() {
		s.oracleCancelAt = time.Now().UTC()
		s.event("oracleCancel()")
	}
	cancelAt := s.oracleCancelAt
	s.logf("shutdown: cancelling Oracle stream (context cancel; cancelAt=%s)", utc(cancelAt))
	s.oracleCancel()
	os := s.oracle.snapshot()
	wait := s.oracleCancelTimeout
	if wait <= 0 {
		wait = 5 * time.Second
	}
	timedOut := false
	select {
	case <-s.oracle.termCh:
		os = s.oracle.snapshot()
	case <-time.After(wait):
		timedOut = true
		s.logf("shutdown: ERROR Oracle recv did not return within %s after cancel; recording failure oracle_recv/cancel_timeout", wait)
	}
	// Classify the terminal state that raced in between the pre-check and
	// setting oracleCancelAt, or that was caused by our cancel. A Canceled or
	// EOF/OK at oracle_recv is expected after the cancel took effect; a terminal
	// state that predates the local cancel is not excused by it. Record/decode
	// errors and other stream errors remain failures.
	if timedOut {
		if s.failErr == nil {
			_ = s.setFailure("oracle_recv", "cancel_timeout", fmt.Errorf("Oracle recv did not return within %s after cancel; teardown incomplete", wait))
		}
	} else if s.failErr == nil && os.TermDone {
		_ = s.oracleTerminalFailure(os, true)
	}
	s.oracleReturnedAt = os.TermAt
	s.oracleReturnErr = os.TermErr
	s.oracleEOF = os.TermEOF
	s.oracleTrailer = os.TermTrailer
	call := s.oracleCall
	if call != nil {
		end := s.oracleReturnedAt
		if end.IsZero() {
			end = time.Now().UTC()
		}
		call.EndedUTC = utc(end)
		call.EndedTMS = s.ms(end)
		call.DurationMS = float64(end.Sub(mustParseUTC(call.StartedUTC)).Nanoseconds()) / 1e6
		call.Trailer = s.oracleTrailer
		if s.oracleEOF {
			call.GRPCCode = "OK"
			call.GRPCCodeNum = 0
			call.Outcome = "EOF(server closed)"
		} else if s.oracleReturnErr != nil {
			st := grpcStatusOf(s.oracleReturnErr)
			call.GRPCCode = st.Code().String()
			call.GRPCCodeNum = int(st.Code())
			call.GRPCMessage = st.Message()
			if st.Code() == codes.Canceled && !s.oracleCancelAt.IsZero() {
				call.Outcome = "Canceled(active stop)"
			} else {
				call.Outcome = "error:" + st.Code().String()
			}
		} else {
			call.GRPCCode = "OK"
			call.Outcome = "OK"
		}
		s.logf("shutdown: Oracle recv returned at %s: eof=%v err=%v grpc_code=%s", utc(end), s.oracleEOF, s.oracleReturnErr, call.GRPCCode)
	}
}

func mustParseUTC(v string) time.Time {
	t, _ := time.Parse(time.RFC3339Nano, v)
	return t
}

func (s *session) doAccessFlag(ctx context.Context) error {
	call := &capture.CallRecord{CallID: s.newCallID(), RPC: "AccessFlag", Method: wire.PathAccessFlag, Kind: "unary", Attempt: 1}
	s.accessCall = call
	s.calls = append(s.calls, call)
	start := time.Now().UTC()
	call.StartedUTC = utc(start)
	call.StartedTMS = s.ms(start)
	req := &cadeapi.AccessFlagRequest{Flag: cadeapi.AccessFlagRequest_DISABLE_CAPTUREAGE_WARNINGS}
	reqBytes, _ := proto.Marshal(req)
	rec, err := s.recordRequest("c2s", "control", "AccessFlag", wire.PathAccessFlag, "unary_request", call.CallID, reqBytes)
	if err != nil {
		s.logf("AccessFlag: record request failed: %v", err)
		return s.setFailure("accessflag_record", "io_error", err)
	}
	call.RequestSeq = rec.Seq
	call.RequestBytes = len(reqBytes)
	call.RequestSHA256 = rec.PayloadSHA256
	var resp []byte
	actx, cancel := context.WithTimeout(ctx, s.cfg.AccessFlagTimeout)
	err = s.conn.Invoke(actx, wire.PathAccessFlag, reqBytes, &resp, grpc.ForceCodec(wire.RawCodec{}), grpc.MaxCallRecvMsgSize(maxRecvMsgSize))
	cancel()
	retAt := time.Now().UTC()
	call.EndedUTC = utc(retAt)
	call.EndedTMS = s.ms(retAt)
	call.DurationMS = float64(retAt.Sub(start).Nanoseconds()) / 1e6
	call.Attempt = 1
	if err != nil {
		fillCallError(call, err)
		s.logf("AccessFlag: read failed: %v", err)
		return s.setFailure("accessflag", "grpc_error", err)
	}
	rec2, rerr := s.rec.RecordAt(capture.Header{Dir: "s2c", Stream: "control", RPC: "AccessFlag", Path: wire.PathAccessFlag, Kind: "unary_response", CallID: call.CallID, Attempt: 1}, resp, retAt)
	if rerr != nil {
		s.logf("AccessFlag: record response failed: %v", rerr)
		return s.setFailure("accessflag_record", "io_error", rerr)
	}
	call.ResponseSeq = rec2.Seq
	call.ResponseBytes = len(resp)
	call.ResponseSHA256 = rec2.PayloadSHA256
	call.ResponseUTC = utc(retAt)
	call.GRPCCode = "OK"
	call.Outcome = "OK"
	ar := &cadeapi.AccessFlagResponse{}
	if err := proto.Unmarshal(resp, ar); err != nil {
		call.Outcome = "decode_error"
		s.logf("AccessFlag: response decode error: %v", err)
		return s.setFailure("accessflag", "decode_error", err)
	}
	s.logf("AccessFlag: read-only request payload=%d bytes (flag=DISABLE_CAPTUREAGE_WARNINGS=0, set unset, value unset); response success=%v value=%v", len(reqBytes), ar.GetSuccess(), ar.GetValue())
	return nil
}

// doLoadAndFrames issues LoadGame, opens Frames, receives until an end rule
// fires (or the server ends/errors the stream), then cancels and drains.
func (s *session) doLoadAndFrames(ctx context.Context) error {
	if s.cfg.SkipLoad {
		return s.runSkipLoad(ctx)
	}
	framesCh := (chan framesEvent)(nil)
	var framesCancel context.CancelFunc
	cancelCalled := false
	markCancel := func() {
		if cancelCalled {
			return
		}
		cancelCalled = true
		s.framesCancelCalledAt = time.Now().UTC()
		s.event("framesCancel()")
		s.logf("shutdown: calling framesCancel() after end decision %q", s.decisionRule)
		framesCancel()
	}
	setDecision := func(rule, summary string, at time.Time, signals ...string) {
		if !s.decisionAt.IsZero() {
			return
		}
		s.decisionRule = rule
		s.decisionSummary = summary
		s.decisionAt = at
		s.endSignals = append([]string{}, signals...)
		s.event("end decision: " + rule)
		s.logf("END DECISION: rule=%s at %s (%s); signals: %s", rule, utc(at), summary, strings.Join(signals, "; "))
	}

	// ---- LoadGame request ----
	loadReq := &cadeapi.LoadGameRequest{
		Request: &cadeapi.LoadGameRequest_Loadreplay{Loadreplay: &cadeapi.LoadGameRequest_LoadReplay{Filepath: s.cfg.ReplayPath, Cloud: false}},
	}
	reqBytes, err := proto.Marshal(loadReq)
	if err != nil {
		return err
	}
	loadCall := &capture.CallRecord{CallID: s.newCallID(), RPC: "LoadGame", Method: wire.PathLoadGame, Kind: "unary", Attempt: 1}
	s.loadCall = loadCall
	s.calls = append(s.calls, loadCall)
	start := time.Now().UTC()
	loadCall.StartedUTC = utc(start)
	loadCall.StartedTMS = s.ms(start)
	reqAt := time.Now().UTC()
	s.loadRequestedAt = reqAt
	s.loadRequestedUnix.Store(reqAt.UnixNano())
	rec, err := s.rec.RecordAt(capture.Header{Dir: "c2s", Stream: "control", RPC: "LoadGame", Path: wire.PathLoadGame, Kind: "unary_request", CallID: loadCall.CallID, Attempt: 1}, reqBytes, reqAt)
	if err != nil {
		return err
	}
	loadCall.RequestSeq = rec.Seq
	loadCall.RequestBytes = len(reqBytes)
	loadCall.RequestSHA256 = rec.PayloadSHA256
	loadCtx, loadCancel := context.WithTimeout(context.Background(), s.cfg.LoadTimeout)
	defer loadCancel()
	loadCh := make(chan unaryResult, 1)
	s.logf("LoadGame: sending loadreplay{filepath=%q, cloud=false} confirm=false timeoutseconds unset (call_id=%d, seq=%d, %d bytes)", s.cfg.ReplayPath, loadCall.CallID, rec.Seq, len(reqBytes))
	go func() {
		var resp []byte
		var p peer.Peer
		err := s.conn.Invoke(loadCtx, wire.PathLoadGame, reqBytes, &resp, grpc.ForceCodec(wire.RawCodec{}), grpc.MaxCallRecvMsgSize(maxRecvMsgSize), grpc.Peer(&p))
		loadCh <- unaryResult{resp: resp, err: err, returnedAt: time.Now().UTC(), peer: p}
	}()

	loadPending := true
	loadErr := error(nil)
	framesOpened := false

	openFrames := func() error {
		if framesOpened {
			return nil
		}
		call := &capture.CallRecord{CallID: s.newCallID(), RPC: "Frames", Method: wire.PathFrames, Kind: "server_stream", Attempt: 1}
		s.framesCall = call
		s.calls = append(s.calls, call)
		fs := time.Now().UTC()
		call.StartedUTC = utc(fs)
		call.StartedTMS = s.ms(fs)
		api := s.info.GetApiversion()
		shouldSimulate := api >= 14
		disableParticles := shouldSimulate
		disableParticleCulling := !shouldSimulate
		freq := &cadeapi.FramesRequest{
			Desiredresolutions: []*cadeapi.FramesRequest_ResolutionEntry{
				{Key: cadeapi.FramesRequest_ResolutionEntry_TIME_STEP, Gametimeresolution: 50},
				{Key: cadeapi.FramesRequest_ResolutionEntry_LOW_PRIORITY, Gametimeresolution: 100},
				{Key: cadeapi.FramesRequest_ResolutionEntry_SLEEPING_UNIT, Gametimeresolution: 1000},
				{Key: cadeapi.FramesRequest_ResolutionEntry_PARTICLES_SIMULATION_OUTPUT, Gametimeresolution: 0},
				{Key: cadeapi.FramesRequest_ResolutionEntry_LOW_PRIORITY_2, Gametimeresolution: 500},
			},
			Disablecommands:                         false,
			Disableparticles:                        disableParticles,
			Disableparticleculling:                  disableParticleCulling,
			Processattacknotificationsforallplayers: true,
			Resolvestickyunitlists:                  false,
		}
		frBytes, err := proto.Marshal(freq)
		if err != nil {
			return err
		}
		// As with Oracle, Frames is cancelled explicitly by markCancel(), never
		// implicitly by the signal context.
		fctx, fcancel := context.WithCancel(context.WithoutCancel(ctx))
		framesCancel = fcancel
		desc := &grpc.StreamDesc{StreamName: "Frames", ServerStreams: true}
		var p peer.Peer
		stream, err := s.conn.NewStream(fctx, desc, wire.PathFrames, grpc.ForceCodec(wire.RawCodec{}), grpc.MaxCallRecvMsgSize(maxRecvMsgSize), grpc.Peer(&p))
		if err != nil {
			fillCallError(call, err)
			end := time.Now().UTC()
			call.EndedUTC = utc(end)
			call.EndedTMS = s.ms(end)
			fcancel()
			return fmt.Errorf("Frames open: %w", err)
		}
		if p.Addr != nil {
			s.framesPeerAddr = p.Addr.String()
		}
		reqAt := time.Now().UTC()
		rec, err := s.rec.RecordAt(capture.Header{Dir: "c2s", Stream: "frames", RPC: "Frames", Path: wire.PathFrames, Kind: "stream_request", CallID: call.CallID, Attempt: 1}, frBytes, reqAt)
		if err != nil {
			fcancel()
			return err
		}
		call.RequestSeq = rec.Seq
		call.RequestBytes = len(frBytes)
		call.RequestSHA256 = rec.PayloadSHA256
		if err := stream.SendMsg(frBytes); err != nil {
			fillCallError(call, err)
			end := time.Now().UTC()
			call.EndedUTC = utc(end)
			call.EndedTMS = s.ms(end)
			fcancel()
			return fmt.Errorf("Frames send request: %w", err)
		}
		if err := stream.CloseSend(); err != nil {
			fillCallError(call, err)
			fcancel()
			return fmt.Errorf("Frames close send: %w", err)
		}
		ch := make(chan framesEvent, 128)
		framesCh = ch
		s.framesOpened = true
		framesOpened = true
		s.logf("Frames: stream opened (call_id=%d, peer=%s); request seq=%d payload=%d bytes; disableparticles=%v disableparticleculling=%v disablecommands=false whitelist=omitted; apiversion=%d",
			call.CallID, s.framesPeerAddr, rec.Seq, len(frBytes), disableParticles, disableParticleCulling, api)
		go s.framesRecvLoop(fctx, stream, call, ch)
		return nil
	}

	finishLoad := func(res unaryResult) error {
		call := s.loadCall
		retAt := res.returnedAt
		call.EndedUTC = utc(retAt)
		call.EndedTMS = s.ms(retAt)
		call.DurationMS = float64(retAt.Sub(start).Nanoseconds()) / 1e6
		call.Attempt = 1
		if res.err != nil {
			fillCallError(call, res.err)
			s.logf("LoadGame: gRPC error after %.1f ms: %v", call.DurationMS, res.err)
			return fmt.Errorf("LoadGame: %w", res.err)
		}
		rec2, rerr := s.rec.RecordAt(capture.Header{Dir: "s2c", Stream: "control", RPC: "LoadGame", Path: wire.PathLoadGame, Kind: "unary_response", CallID: call.CallID, Attempt: 1}, res.resp, retAt)
		if rerr != nil {
			return rerr
		}
		call.ResponseSeq = rec2.Seq
		call.ResponseBytes = len(res.resp)
		call.ResponseSHA256 = rec2.PayloadSHA256
		call.ResponseUTC = utc(retAt)
		call.GRPCCode = "OK"
		lr := &cadeapi.LoadGameResponse{}
		if err := proto.Unmarshal(res.resp, lr); err != nil {
			call.Outcome = "decode_error"
			return fmt.Errorf("LoadGameResponse decode: %w", err)
		}
		codeName := cadeapi.LoadGameResponse_Code_name[int32(lr.GetCode())]
		s.logf("LoadGame: response after %.1f ms: code=%s(%d) payload=%d bytes", call.DurationMS, codeName, lr.GetCode(), len(res.resp))
		if lr.GetCode() != cadeapi.LoadGameResponse_SUCCESS {
			call.Outcome = "business:" + codeName
			return fmt.Errorf("LoadGame rejected: code=%s(%d)", codeName, lr.GetCode())
		}
		call.Outcome = "OK"
		s.replay.Loaded = true
		s.event("LoadGame SUCCESS")
		return nil
	}

	// ---- Wait for LoadGame result or open Frames after a short delay ----
	var fatalErr error
	preTimer := time.NewTimer(s.cfg.FramesOpenDelay)
	defer preTimer.Stop()
openPhase:
	for !framesOpened && fatalErr == nil {
		select {
		case res := <-loadCh:
			loadPending = false
			loadErr = finishLoad(res)
			if loadErr != nil {
				fatalErr = s.setFailure("loadgame", "loadgame_failed", loadErr)
				setDecision("loadgame_failed", "LoadGame did not return SUCCESS: "+loadErr.Error(), time.Now().UTC(), "loadgame_outcome="+s.loadCall.Outcome)
				break
			}
			if err := openFrames(); err != nil {
				fatalErr = s.setFailure("frames_open", "frames_open_failed", err)
				setDecision("frames_open_failed", err.Error(), time.Now().UTC(), "frames_open_error="+err.Error())
			}
		case <-preTimer.C:
			if err := openFrames(); err != nil {
				fatalErr = s.setFailure("frames_open", "frames_open_failed", err)
				setDecision("frames_open_failed", err.Error(), time.Now().UTC(), "frames_open_error="+err.Error())
			}
		case <-ctx.Done():
			setDecision("external_signal", "interrupt received before Frames opened", time.Now().UTC(), "context_canceled_before_frames")
			s.finalizeExternalSignalOutcome()
			break openPhase
		}
	}

	// ---- Main receive / end-detection loop ----
	if framesOpened {
		// s.framesStartedAt stays zero until the first Frames message; the
		// smoke timer therefore starts when frames actually flow, not when the
		// stream is opened (a slow LoadGame can take longer than smoke seconds).
		ticker := time.NewTicker(250 * time.Millisecond)
		defer ticker.Stop()
		lastProgress := time.Now()
		framesTerminal := false
		for !framesTerminal {
			if fatalErr != nil && !cancelCalled {
				setDecision("aborted", fatalErr.Error(), time.Now().UTC(), "fatal_error="+fatalErr.Error())
				markCancel()
			}
			select {
			case res, ok := <-loadCh:
				if !ok {
					loadCh = nil
					break
				}
				loadPending = false
				if err := finishLoad(res); err != nil {
					loadErr = err
					if fatalErr == nil {
						fatalErr = s.setFailure("loadgame", "loadgame_failed", err)
						setDecision("loadgame_failed", "LoadGame did not return SUCCESS: "+err.Error(), time.Now().UTC(), "loadgame_outcome="+s.loadCall.Outcome)
					}
				}
			case ev := <-framesCh:
				if ev.err != nil {
					framesTerminal = true
					s.framesReturnedAt = ev.returnedAt
					s.framesReturnErr = ev.err
					s.framesEOF = ev.eof
					s.framesTrailer = ev.trailer
					stage := ev.stage
					if stage == "" {
						stage = "frames_stream"
					}
					switch {
					case stage == "frames_record":
						fatalErr = s.setFailure("frames_record", "io_error", ev.err)
						if s.decisionAt.IsZero() {
							setDecision("frames_record_error", "Frames raw record/write failure: "+ev.err.Error(), ev.returnedAt, "stage=frames_record", "error="+ev.err.Error())
						}
						if !cancelCalled {
							markCancel()
						}
					case stage == "frames_decode":
						fatalErr = s.setFailure("frames_decode", "decode_error", ev.err)
						if s.decisionAt.IsZero() {
							setDecision("frames_decode_error", "Frames payload decode failure: "+ev.err.Error(), ev.returnedAt, "stage=frames_decode", "error="+ev.err.Error())
						}
						if !cancelCalled {
							markCancel()
						}
					case ev.eof:
						if !cancelCalled {
							setDecision("frames_server_eof", "Frames RecvMsg returned io.EOF (server closed the stream normally)", ev.returnedAt, "recv_return=io.EOF", "grpc_code=OK")
						}
					default:
						st := grpcStatusOf(ev.err)
						external := s.externalStopRequested()
						if st.Code() == codes.Canceled && (cancelCalled || external) {
							// Active-stop terminal: expected when we cancelled or
							// when the signal context cancelled the stream from
							// outside. In the external-signal case the terminal
							// event can win the select race against ctx.Done();
							// record external_signal as the decision and treat the
							// signal as the cancellation origin at returnedAt so
							// teardown timestamps stay ordered.
							if s.decisionAt.IsZero() {
								setDecision("external_signal", "external signal cancelled the Frames stream (controlled stop)", ev.returnedAt, "context_canceled", "frames_recv_return=Canceled")
							}
							if !cancelCalled {
								cancelCalled = true
								s.framesCancelCalledAt = ev.returnedAt
								s.event("framesCancel() [external signal]")
								if framesCancel != nil {
									framesCancel()
								}
								s.logf("shutdown: external signal cancelled Frames at %s (RecvMsg returned Canceled); recorded as framesCancel origin", utc(ev.returnedAt))
							}
							s.finalizeExternalSignalOutcome()
						} else {
							fatalErr = s.setFailure("frames_recv", "unexpected_stream_error", ev.err)
							if s.decisionAt.IsZero() {
								setDecision("frames_recv_error", "Frames RecvMsg returned an unexpected error: "+st.Code().String()+": "+st.Message(), ev.returnedAt, "recv_return_error="+ev.err.Error(), "grpc_code="+st.Code().String())
							}
							if !cancelCalled {
								markCancel()
							}
						}
					}
					break
				}
				s.handleFrameEvent(ev)
				if fatalErr == nil && !cancelCalled && s.framesMessages > 0 {
					s.maybeSetSpeed(ctx)
				}
			case <-ticker.C:
				now := time.Now().UTC()
				if now.Sub(lastProgress) >= s.cfg.ProgressInterval {
					lastProgress = now
					os := s.oracle.snapshot()
					age := now.Sub(s.lastFramesMessageAt).Seconds()
					s.logf("progress: elapsed=%.1fs frames_msgs=%d frames=%d last_worldtime_ms=%d (%.1fs) max_worldtime_ms=%d last_msg_age=%.2fs frames_bytes=%d (%.2f MiB) oracle_gamestate=%s paused=%v",
						now.Sub(s.start).Seconds(), s.framesMessages, s.framesTotal, s.framesLastTime, float64(s.framesLastTime)/1000.0, s.framesMaxTime, age, s.framesPayloadBytes, float64(s.framesPayloadBytes)/(1024*1024), cadeapi.GameState_name[os.GameState], os.Paused)
				}
				if fatalErr == nil {
					os := s.oracle.snapshot()
					if os.TermDone && s.oracleCancelAt.IsZero() {
						fatalErr = s.checkOracleTerminal(os)
						if s.decisionAt.IsZero() {
							rule := "oracle_recv_error"
							switch os.TermStage {
							case "oracle_record":
								rule = "oracle_record_error"
							case "oracle_decode":
								rule = "oracle_decode_error"
							}
							setDecision(rule, fatalErr.Error(), now, "oracle_terminal_stage="+os.TermStage, "error="+fatalErr.Error())
						}
						if !cancelCalled {
							markCancel()
						}
					}
				}
				if fatalErr == nil && !cancelCalled {
					s.maybeSetSpeed(ctx)
				}
				if fatalErr == nil && !cancelCalled {
					s.checkEndTriggers(now, setDecision, markCancel)
				}
				if fatalErr == nil && s.cfg.MaxDuration > 0 && now.Sub(s.start) >= s.cfg.MaxDuration && !cancelCalled {
					if err := maxDurationIncomplete(s.cfg.MaxDuration, s.framesMessages); err != nil {
						// The hard cap expired before a single Frames message was
						// received for a LoadGame capture: no replay data exists,
						// so this is an incomplete capture (failed, exit 1) rather
						// than a controlled diagnostic success. verify rejects the
						// failed result consistently.
						setDecision("max_duration", err.Error(), now, "max_duration_ms="+fmt.Sprint(s.cfg.MaxDuration.Milliseconds()), "frames_messages=0")
						fatalErr = s.setFailure("max_duration", "no_frames_before_cap", err)
					} else {
						setDecision("max_duration", fmt.Sprintf("configured max duration %s reached", s.cfg.MaxDuration), now, "max_duration_ms="+fmt.Sprint(s.cfg.MaxDuration.Milliseconds()))
					}
					markCancel()
				}
			case <-ctx.Done():
				if !cancelCalled {
					setDecision("external_signal", "interrupt received while Frames stream was active", time.Now().UTC(), "context_canceled")
					s.finalizeExternalSignalOutcome()
					markCancel()
				}
			}
		}
	}

	// Wait for a still-pending LoadGame response so no response is dropped.
	if loadPending {
		select {
		case res := <-loadCh:
			loadPending = false
			if err := finishLoad(res); err != nil && loadErr == nil {
				loadErr = err
				if fatalErr == nil {
					fatalErr = s.setFailure("loadgame", "loadgame_failed", err)
					if s.decisionAt.IsZero() {
						setDecision("loadgame_failed", "LoadGame did not return SUCCESS: "+err.Error(), time.Now().UTC(), "loadgame_outcome="+s.loadCall.Outcome)
					}
				}
			}
		case <-time.After(8 * time.Second):
			s.logf("LoadGame: WARNING response still pending 8 s after teardown; cancelling the call")
			loadCancel()
			select {
			case res := <-loadCh:
				loadPending = false
				loadCall.EndedUTC = utc(res.returnedAt)
				loadCall.EndedTMS = s.ms(res.returnedAt)
				if res.err != nil {
					fillCallError(loadCall, res.err)
				}
				s.logf("LoadGame: pending call returned after cancel: %v", res.err)
			case <-time.After(3 * time.Second):
				s.logf("LoadGame: WARNING call did not return after cancel")
			}
		}
	}

	// Cleanup: if Frames was opened but no terminal event arrived (e.g. the
	// loop was skipped), make sure the stream is cancelled and recorded.
	if s.framesOpened && s.framesReturnedAt.IsZero() {
		if !cancelCalled && framesCancel != nil {
			setDecision("cleanup_cancel", "Frames stream cleanup cancel", time.Now().UTC(), "cleanup")
			markCancel()
		}
	}
	if s.framesCall != nil {
		s.finishFramesCall(cancelCalled)
	}
	if fatalErr == nil && s.failErr != nil {
		fatalErr = s.failErr
	}
	if fatalErr != nil {
		return fatalErr
	}
	if loadErr != nil {
		return loadErr
	}
	return nil
}

func (s *session) handleFrameEvent(ev framesEvent) {
	rec := ev.rec
	sm := ev.summary
	at := ev.recvAt
	if s.framesMessages == 0 {
		s.framesStartedAt = at
		s.framesFirstMessageAt = at
		s.firstFramesSeq = rec.Seq
		s.logf("Frames: first message seq=%d recv=%s payload=%d bytes frames=%d time=%d..%d sendingworldtime=%d queued=%d",
			rec.Seq, utc(at), rec.PayloadLen, sm.Frames, sm.FirstFrameTimeMS, sm.LastFrameTimeMS, sm.SendingWorldTimeMS, sm.NumberOfFramesQueued)
	}
	s.framesMessages++
	s.framesTotal += int64(sm.Frames)
	s.framesPayloadBytes += int64(rec.PayloadLen)
	s.framesFrameBytes += int64(rec.FrameLen)
	s.framesPatchBytes += sm.PatchBytes
	s.framesReversePatchBytes += sm.ReversePatchBytes
	s.framesEvents += int64(sm.Events)
	s.framesCommands += int64(sm.Commands)
	s.framesMetrics += int64(sm.Metrics)
	s.framesTimestepsSkipped += int64(sm.TimestepsSkipped)
	s.framesSkippedTimesteps += int64(sm.SkippedTimesteps)
	if sm.HasFrames {
		if s.framesFirstAt.IsZero() {
			s.framesFirstAt = at
			s.framesFirstTime = sm.FirstFrameTimeMS
		}
		s.framesLastAt = at
		s.framesLastTime = sm.LastFrameTimeMS
		if sm.MaxFrameTimeMS > s.framesMaxTime {
			s.framesMaxTime = sm.MaxFrameTimeMS
		}
	}
	s.framesWithTimestepsSkipped += int64(sm.FramesWithTimestepsSkipped)
	s.framesWithSkippedTimesteps += int64(sm.FramesWithSkippedTimesteps)
	if sm.MaxTimestepsSkippedPerFrame > s.maxTimestepsSkippedPerFrame {
		s.maxTimestepsSkippedPerFrame = sm.MaxTimestepsSkippedPerFrame
	}
	for _, t := range sm.FrameTimes {
		if s.havePrevFrame {
			d := int64(t) - int64(s.prevFrameTime)
			if t < s.prevFrameTime {
				s.timeDecreases++
			}
			switch {
			case d < 0:
				s.frameDeltaHist["negative"]++
			case d <= 50:
				s.frameDeltaHist["0-50"]++
			case d <= 100:
				s.frameDeltaHist["51-100"]++
			case d <= 500:
				s.frameDeltaHist["101-500"]++
			case d <= 5000:
				s.frameDeltaHist["501-5000"]++
			default:
				s.frameDeltaHist[">5000"]++
			}
			if d > 50 {
				s.gapsOver50MS++
			}
			if d > s.maxFrameDeltaMS {
				s.maxFrameDeltaMS = d
			}
		} else {
			s.havePrevFrame = true
		}
		s.prevFrameTime = t
	}
	s.lastFramesMessageAt = at
	s.lastFramesSeq = rec.Seq
	s.lastFramesRec = rec
	s.lastFramesSummary = sm
	if !s.decisionAt.IsZero() && at.After(s.decisionAt) {
		s.messagesAfterDecision++
	}
	if !s.framesCancelCalledAt.IsZero() && at.After(s.framesCancelCalledAt) {
		s.messagesAfterCancel++
	}
}

func (s *session) checkEndTriggers(now time.Time, setDecision func(string, string, time.Time, ...string), markCancel func()) {
	if s.cfg.StopFile != "" {
		if _, err := os.Stat(s.cfg.StopFile); err == nil {
			setDecision("stop_file", "stop file appeared: "+s.cfg.StopFile, now, "stop_file="+s.cfg.StopFile)
			markCancel()
			return
		}
	}
	if s.cfg.SmokeSeconds > 0 && !s.framesStartedAt.IsZero() && now.Sub(s.framesStartedAt).Seconds() >= s.cfg.SmokeSeconds {
		setDecision("smoke_duration", fmt.Sprintf("smoke test duration %.1fs elapsed after first Frames message", s.cfg.SmokeSeconds), now,
			fmt.Sprintf("smoke_seconds=%.3f", s.cfg.SmokeSeconds), fmt.Sprintf("elapsed_since_first_frame_s=%.3f", now.Sub(s.framesStartedAt).Seconds()))
		markCancel()
		return
	}
	os := s.oracle.snapshot()
	lastAge := time.Duration(0)
	if !s.lastFramesMessageAt.IsZero() {
		lastAge = now.Sub(s.lastFramesMessageAt)
	}
	if s.framesMessages > 0 && os.SawPlayingAfterLoad && os.GameState == int32(cadeapi.GameState_DONE) && os.GameStateAt.After(s.loadRequestedAt) {
		ref := os.GameStateAt
		if s.lastFramesMessageAt.After(ref) {
			ref = s.lastFramesMessageAt
		}
		if now.Sub(ref) >= s.cfg.DrainAfterDone {
			setDecision("oracle_gamestate_DONE_drain",
				fmt.Sprintf("Oracle reported gamestate DONE at %s; Frames stayed quiet for the %.0fs drain window (last Frames message %s)", utc(os.GameStateAt), s.cfg.DrainAfterDone.Seconds(), utc(s.lastFramesMessageAt)),
				now,
				"oracle_gamestate=DONE at "+utc(os.GameStateAt),
				fmt.Sprintf("oracle_gamestate_seq=%d", os.LastDoneSeq),
				fmt.Sprintf("oracle_saw_playing_after_loadgame=%v", os.SawPlayingAfterLoad),
				"last_frames_message_utc="+utc(s.lastFramesMessageAt),
				fmt.Sprintf("quiet_since_last_frames_ms=%d", lastAge.Milliseconds()),
				fmt.Sprintf("drain_after_done_ms=%d", s.cfg.DrainAfterDone.Milliseconds()),
				fmt.Sprintf("last_frame_time_ms=%d", s.framesLastTime),
				fmt.Sprintf("max_frame_time_ms=%d", s.framesMaxTime),
				fmt.Sprintf("frames_messages=%d", s.framesMessages))
			markCancel()
			return
		}
	}
	if s.framesMessages > 0 && lastAge >= s.cfg.QuietTimeout {
		setDecision("frames_quiet_timeout",
			fmt.Sprintf("no Frames message for %.1fs (>= quiet timeout %.0fs); last Frame.time=%d ms; Oracle gamestate=%s; falling back to silence rule", lastAge.Seconds(), s.cfg.QuietTimeout.Seconds(), s.framesLastTime, cadeapi.GameState_name[os.GameState]),
			now,
			fmt.Sprintf("quiet_since_last_frames_ms=%d", lastAge.Milliseconds()),
			fmt.Sprintf("quiet_timeout_ms=%d", s.cfg.QuietTimeout.Milliseconds()),
			"last_frames_message_utc="+utc(s.lastFramesMessageAt),
			fmt.Sprintf("last_frame_time_ms=%d", s.framesLastTime),
			fmt.Sprintf("max_frame_time_ms=%d", s.framesMaxTime),
			fmt.Sprintf("frames_messages=%d", s.framesMessages),
			"oracle_gamestate="+cadeapi.GameState_name[os.GameState],
			fmt.Sprintf("oracle_gamestate_after_loadgame=%v", os.GameStateAt.After(s.loadRequestedAt)),
			fmt.Sprintf("oracle_saw_playing_after_loadgame=%v", os.SawPlayingAfterLoad),
			fmt.Sprintf("oracle_paused=%v", os.Paused),
			fmt.Sprintf("oracle_nomoredata=%v", os.NoMoreData))
		// task-13: a silence fallback is NEVER a controlled end, for any
		// configuration. The replay did not reach the DONE-drain window or a
		// proven Frames EOF/OK, so the capture is incomplete: record failure
		// and exit 1 regardless of any diagnostic fields. verify rejects
		// frames_quiet_timeout unconditionally (end_rule + capture_result),
		// so the live exit code and the offline verdict always agree.
		// Note: Oracle may already have reported DONE (e.g. --quiet-timeout is
		// shorter than --drain-after-done); the failure is "DONE drain/EOF was
		// not reached", not "no DONE".
		s.setFailure("frames_quiet", "incomplete_quiet_timeout",
			fmt.Errorf("Frames silent for %.1fs (quiet timeout %.0fs) at last Frame.time=%d ms; Oracle gamestate=%s. The DONE-drain window or Frames EOF/OK was not reached, so this quiet fallback is an incomplete capture, not a controlled end", lastAge.Seconds(), s.cfg.QuietTimeout.Seconds(), s.framesLastTime, cadeapi.GameState_name[os.GameState]))
		markCancel()
		return
	}
}

func (s *session) framesRecvLoop(ctx context.Context, stream grpc.ClientStream, call *capture.CallRecord, ch chan framesEvent) {
	defer close(ch)
	for {
		var payload []byte
		err := stream.RecvMsg(&payload)
		at := time.Now().UTC()
		if err != nil {
			tr := trailerMap(stream.Trailer())
			ch <- framesEvent{err: err, eof: err == io.EOF, returnedAt: at, trailer: tr, stage: "frames_stream"}
			return
		}
		if s.cfg.FaultInject == "frames_record" {
			ch <- framesEvent{err: fmt.Errorf("fault injection: frames_record (record/write failure before persisting message after %d recorded messages)", s.framesMessages), returnedAt: at, stage: "frames_record"}
			return
		}
		// Raw bytes go to disk before any decoding happens.
		rec, rerr := s.rec.RecordAt(capture.Header{Dir: "s2c", Stream: "frames", RPC: "Frames", Path: wire.PathFrames, Kind: "stream_message", CallID: call.CallID, Attempt: 1}, payload, at)
		if rerr != nil {
			ch <- framesEvent{err: fmt.Errorf("recording Frames message: %w", rerr), returnedAt: at, stage: "frames_record"}
			return
		}
		if s.cfg.FaultInject == "frames_decode" {
			ch <- framesEvent{rec: rec, err: fmt.Errorf("fault injection: frames_decode at seq=%d", rec.Seq), returnedAt: time.Now().UTC(), stage: "frames_decode"}
			return
		}
		seq, derr := protosum.DecodeFrameSequence(payload)
		if derr != nil {
			ch <- framesEvent{rec: rec, err: derr, returnedAt: time.Now().UTC(), stage: "frames_decode"}
			return
		}
		sm := protosum.SummarizeFrameSequence(seq)
		s.noteFrameReceived(at, sm.LastFrameTimeMS)
		if s.cfg.FaultInject == "frames_stream_error" {
			ch <- framesEvent{err: status.Error(codes.Internal, "fault injection: frames_stream_error"), returnedAt: time.Now().UTC(), stage: "frames_stream"}
			return
		}
		ch <- framesEvent{rec: rec, summary: sm, recvAt: at}
	}
}

func (s *session) finishFramesCall(cancelCalled bool) {
	call := s.framesCall
	if call == nil {
		return
	}
	retAt := s.framesReturnedAt
	if retAt.IsZero() {
		retAt = time.Now().UTC()
	}
	call.EndedUTC = utc(retAt)
	call.EndedTMS = s.ms(retAt)
	call.DurationMS = float64(retAt.Sub(mustParseUTC(call.StartedUTC)).Nanoseconds()) / 1e6
	call.Trailer = s.framesTrailer
	if s.framesEOF {
		call.GRPCCode = "OK"
		call.GRPCCodeNum = 0
		call.Outcome = "EOF(server closed)"
	} else if s.framesReturnErr != nil {
		st := grpcStatusOf(s.framesReturnErr)
		call.GRPCCode = st.Code().String()
		call.GRPCCodeNum = int(st.Code())
		call.GRPCMessage = st.Message()
		if st.Code() == codes.Canceled && cancelCalled {
			call.Outcome = "Canceled(active stop)"
		} else if st.Code() == codes.Canceled {
			call.Outcome = "Canceled(unexpected)"
		} else {
			call.Outcome = "error:" + st.Code().String()
		}
	} else {
		call.GRPCCode = ""
		call.Outcome = "unknown"
	}
	s.logf("shutdown: Frames recv returned at %s: eof=%v err=%v grpc_code=%s outcome=%s", utc(retAt), s.framesEOF, s.framesReturnErr, call.GRPCCode, call.Outcome)
}

// maxDurationIncomplete reports the error for a --max-duration stop that fired
// before any Frames message was received in a LoadGame capture. Such a run
// captured no replay data, so it is a failed incomplete capture (exit 1),
// unlike a mid-replay diagnostic cap stop, which is a controlled success.
func maxDurationIncomplete(cap time.Duration, framesMessages int64) error {
	if cap <= 0 || framesMessages > 0 {
		return nil
	}
	return fmt.Errorf("configured max duration %s expired before any Frames message was received; replay capture is incomplete", cap)
}

func (s *session) runSkipLoad(ctx context.Context) error {
	s.logf("skip-load diagnostic mode: no LoadGame and no Frames; listening to Oracle until the smoke/stop/max-duration condition")
	start := time.Now().UTC()
	ticker := time.NewTicker(200 * time.Millisecond)
	defer ticker.Stop()
	lastProgress := time.Now()
	setDecision := func(rule, summary string, at time.Time, signals ...string) {
		s.decisionRule = rule
		s.decisionSummary = summary
		s.decisionAt = at
		s.endSignals = append([]string{}, signals...)
		s.event("end decision: " + rule)
		s.logf("END DECISION: rule=%s at %s (%s); signals: %s", rule, utc(at), summary, strings.Join(signals, "; "))
	}
	for {
		select {
		case <-ctx.Done():
			setDecision("external_signal", "interrupt received in skip-load diagnostic mode", time.Now().UTC(), "context_canceled")
			return nil
		case now := <-ticker.C:
			if now.Sub(lastProgress) >= s.cfg.ProgressInterval {
				lastProgress = now
				os := s.oracle.snapshot()
				s.logf("progress: elapsed=%.1fs oracle_msgs=%d gamestate=%s paused=%v", now.Sub(s.start).Seconds(), os.Msgs, cadeapi.GameState_name[os.GameState], os.Paused)
			}
			if os := s.oracle.snapshot(); os.TermDone && s.oracleCancelAt.IsZero() {
				err := s.checkOracleTerminal(os)
				rule := "oracle_recv_error"
				switch os.TermStage {
				case "oracle_record":
					rule = "oracle_record_error"
				case "oracle_decode":
					rule = "oracle_decode_error"
				}
				setDecision(rule, err.Error(), now.UTC(), "oracle_terminal_stage="+os.TermStage, "error="+err.Error())
				return err
			}
			// --max-duration is a hard cap in skip-load mode too: without this
			// branch the loop only ended on smoke/stop-file/Oracle terminal, so
			// `--skip-load --max-duration 3s` never returned.
			if s.cfg.MaxDuration > 0 && now.Sub(s.start) >= s.cfg.MaxDuration {
				setDecision("max_duration", fmt.Sprintf("configured max duration %s reached (skip-load diagnostic)", s.cfg.MaxDuration), now.UTC(), "max_duration_ms="+fmt.Sprint(s.cfg.MaxDuration.Milliseconds()))
				return nil
			}
			if s.cfg.SmokeSeconds > 0 && now.Sub(start).Seconds() >= s.cfg.SmokeSeconds {
				setDecision("skip_load_smoke", fmt.Sprintf("skip-load diagnostic stopped after %.1fs", s.cfg.SmokeSeconds), now.UTC(), fmt.Sprintf("smoke_seconds=%.3f", s.cfg.SmokeSeconds), "no loadgame/frames in skip-load mode")
				return nil
			}
			if s.cfg.StopFile != "" {
				if _, err := os.Stat(s.cfg.StopFile); err == nil {
					setDecision("stop_file", "stop file appeared: "+s.cfg.StopFile, now.UTC(), "stop_file="+s.cfg.StopFile)
					return nil
				}
			}
		}
	}
}

// ensure imports that are only used in finalize.go stay referenced.
var _ = sort.Strings
var _ = net.IPv4len
