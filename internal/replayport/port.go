// Package replayport is the boundary for a possible original-recording provider.
// There is no registered provider in production. Observation files have their own
// reader. Neither observations nor command packets can enter this port as pages.
package replayport

import (
	"context"
	"encoding/hex"
	"errors"
	"time"

	"github.com/YJM1024/aoe2-academy/internal/recording"
)

const Protocol = "replay/1"

var (
	ErrUnsupported = errors.New("replay unsupported")
	ErrIdentity    = errors.New("replay identity mismatch")
	ErrConflict    = errors.New("replay idempotency conflict")
	ErrCursor      = errors.New("invalid replay cursor")
	ErrRevoked     = errors.New("replay authority revoked")
	ErrPage        = errors.New("invalid replay page")
	ErrLimit       = errors.New("replay budget exceeded")
	ErrTemporary   = errors.New("temporary provider error")
	ErrClosed      = errors.New("replay run closed")
)

type ReplayPort interface {
	Probe(context.Context, CapabilityQuery) (CapabilitySet, error)
	Start(context.Context, ReplayRequest) (RunRef, error)
	Next(context.Context, RunRef, Cursor) (ReplayPage, error)
	Cancel(context.Context, RunRef) error
}

// One query covers one observer and one track. Different tracks have separate
// precision, permission, clock and coverage. They never inherit each other's status.
type CapabilityQuery struct {
	Protocol, Platform, Format                                    string
	Build, SaveCode                                               uint32
	RulesRevision, ModRevision, Mode, Competition, RosterRevision string
	View, Observer, Track                                         string
}

type Clock struct {
	Unit, Revision                string
	OriginTick, OriginMS, ErrorMS int64
}

type CapabilitySet struct {
	Query                                     CapabilityQuery
	ProviderRevision, Evidence, Precision     string
	Clock                                     Clock
	Licensed, Readable, Replayable, Resumable bool
}

type ReplayRequest struct {
	Capability                                  CapabilitySet
	OriginalRef, OriginalSHA256, ManifestSHA256 string
	Match, MatchRevision, ClockRevision         string
	Tenant, Recipient, Purpose, Key             string
	GrantRevision                               uint64
	FromMS, ToMS, CutoffMS                      int64
	MaxPages, MaxBytes                          int
	Timeout                                     time.Duration
}

type RunRef struct {
	ID, Evidence string
	Initial      Cursor
}

type Cursor struct {
	RunID    string
	Sequence uint64
}

// Records retain order at the same timestamp. Value is opaque provider data,
// never a verified state or authority to publish a fact.
type Record struct {
	AtMS, KnownMS                    int64
	Order                            uint64
	Entity, Generation, Field, Value string
}

type Gap struct {
	FromMS, ToMS int64
	Reason       string
}

type ReplayPage struct {
	Capability                                           CapabilitySet
	OriginalSHA256, ManifestSHA256, Match, MatchRevision string
	Cursor                                               Cursor
	FromMS, ToMS                                         int64
	Checkpoint                                           string
	Events, Deltas                                       []Record
	Gaps                                                 []Gap
	PreviousSHA256, SHA256                               string
	Next                                                 Cursor
	End                                                  bool
}

type Failure struct {
	Stage, Category, Track, Field string
	Expected, Actual              string
	Retryable                     bool
	LastTrusted                   Cursor
	FromMS, ToMS                  int64
	cause                         error
}

func (e *Failure) Error() string { return "replay " + e.Stage + ": " + e.Category }
func (e *Failure) Unwrap() error { return e.cause }

// Production has no provider selection, fallback, path, URL or import hook.
// A future registration would still require an independent review before publication.
func Production() ReplayPort { return &gate{} }

type Decision struct {
	Status     string `json:"status"`
	Reason     string `json:"reason"`
	Commands   int    `json:"commands"`
	Replayable bool   `json:"replayable"`
	Resumable  bool   `json:"resumable"`
}

func digest(s string) bool {
	if len(s) != 64 {
		return false
	}
	_, err := hex.DecodeString(s)
	return err == nil
}

// CheckRecording reports the explicit production downgrade without changing the
// parsed recording or discarding its usable prefix. It never requests a page.
func CheckRecording(ctx context.Context, report *recording.Report) (Decision, error) {
	if err := ctx.Err(); err != nil {
		return Decision{}, err
	}
	if report == nil || !digest(report.SourceSHA256) || report.Build == 0 || report.SaveCode == 0 {
		return Decision{}, ErrIdentity
	}
	q := CapabilityQuery{
		Protocol: Protocol, Platform: "unknown", Format: "aoe2record", Build: report.Build,
		SaveCode: report.SaveCode, RulesRevision: "unknown", ModRevision: "unknown",
		Mode: "unknown", Competition: "unknown", RosterRevision: "unknown",
		View: "spectator", Observer: "spectator", Track: "state",
	}
	_, err := Production().Probe(ctx, q)
	if !errors.Is(err, ErrUnsupported) {
		if err == nil {
			err = ErrIdentity
		} // requires an explicit new review path
		return Decision{}, err
	}
	return Decision{Status: "unsupported", Reason: "no_approved_provider", Commands: len(report.Timeline)}, nil
}
