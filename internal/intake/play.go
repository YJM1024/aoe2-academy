package intake

import (
	"bufio"
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"io"
	"sort"

	"github.com/YJM1024/aoe2-academy/internal/access"
	"github.com/YJM1024/aoe2-academy/internal/playclock"
	"github.com/YJM1024/aoe2-academy/internal/projection"
	"github.com/YJM1024/aoe2-academy/internal/replaypack"
	"github.com/YJM1024/aoe2-academy/internal/statefeed"
)

// These wire types must never embed the unrestricted frame. New source
// fields are private until explicitly added to this allowlist.
type playerFrame struct {
	AtMS     int64          `json:"at_ms"`
	Window   int            `json:"window"`
	Entities []playerEntity `json:"entities"`
}
type playerEntity struct {
	SeenWindow int      `json:"seen_window"`
	ID         int      `json:"id"`
	Generation int      `json:"generation"`
	OwnerID    int      `json:"owner_id"`
	MasterID   int      `json:"master_id"`
	Model      string   `json:"model"`
	X          *float32 `json:"x"`
	Y          *float32 `json:"y"`
	LastSeenMS *int64   `json:"last_seen_ms"`
	Remembered bool     `json:"remembered"`
}

func visible(f statefeed.Frame) *playerFrame {
	view := &playerFrame{f.AtMS, f.Window, make([]playerEntity, 0, len(f.Entities))}
	for _, e := range f.Entities {
		view.Entities = append(view.Entities, playerEntity{e.SeenWindow, e.ID, e.Generation, e.OwnerID, e.MasterID, e.Model, e.X, e.Y, e.LastSeenMS, e.Remembered})
	}
	return view
}
func restrictedError(err error) error {
	if errors.Is(err, errUsage) || errors.Is(err, playclock.ErrCommand) || errors.Is(err, context.Canceled) {
		return err
	}
	return access.ErrDenied
}

const scriptLimit = 64 << 10

func commands(ctx context.Context, script string, in io.Reader, apply func(playclock.Command) error) error {
	if len(script) > scriptLimit {
		return errOutput
	}
	if script != "-" {
		var list []playclock.Command
		if json.Unmarshal([]byte(script), &list) != nil || len(list) == 0 {
			return playclock.ErrCommand
		}
		if len(list) > 256 {
			return errOutput
		}
		for _, cmd := range list {
			if e := apply(cmd); e != nil {
				return e
			}
		}
		return nil
	}
	if in == nil {
		return errUsage
	}
	// Input can block indefinitely. No authorization transaction spans it.
	scan := bufio.NewReaderSize(io.LimitReader(in, scriptLimit+1), scriptLimit+1)
	type line struct {
		data string
		err  error
	}
	size := 0
	for n := 0; ; n++ {
		ready := make(chan line, 1)
		go func() { s, e := scan.ReadString('\n'); ready <- line{s, e} }()
		select {
		case <-ctx.Done():
			return ctx.Err()
		case l := <-ready:
			if l.err != nil && l.err != io.EOF {
				return l.err
			}
			if l.data == "" && l.err == io.EOF {
				if n == 0 {
					return playclock.ErrCommand
				}
				return nil
			}
			size += len(l.data)
			if size > scriptLimit || n >= 256 {
				return errOutput
			}
			var cmd playclock.Command
			if json.Unmarshal([]byte(l.data), &cmd) != nil {
				return playclock.ErrCommand
			}
			if e := apply(cmd); e != nil {
				return e
			}
			if l.err == io.EOF {
				return nil
			}
		}
	}
}

func (l *library) play(ctx context.Context, c request, t Terminal, out response, r *replaypack.Reader, script string, stable func() bool) (response, error) {
	var source playclock.Source = r
	manifest := r.Manifest()
	first, last := int64(0), manifest.LastMS
	if g := out.viewGrant; g != nil {
		p, e := projection.Restrict(r, g.Seat(), g.Until())
		if e != nil {
			return out, e
		}
		source, first, last = p, r.Header().Map.FirstMS, g.Until()
	}
	clock, e := playclock.New(source, first, last)
	if e != nil {
		return out, e
	}
	// No prefetch for a restricted player. An outstanding unrestricted
	// read is cancelled and joined before starting a new command.
	stop := func() {}
	defer func() { stop() }()
	validate := func() error {
		if stable != nil && !stable() {
			return errIntegrity
		}
		if l != nil {
			e := l.update(ctx, func(tx *sql.Tx) error {
				if g := out.viewGrant; g != nil {
					return l.acl.ValidateViewTx(ctx, tx, out.session, *g)
				}
				return l.acl.ValidateTx(ctx, tx, out.session, out.grants[0])
			})
			if e != nil {
				return e
			}
		}
		return ctx.Err()
	}
	e = commands(ctx, script, t.In, func(cmd playclock.Command) error {
		stop()
		if err := validate(); err != nil {
			return err
		}
		if manifest.Origin == "SAGEOBS1" && (cmd.Op == "next" || cmd.Op == "prev") {
			return errMissingTrack
		}
		step, e := clock.Apply(ctx, cmd)
		if e != nil {
			return e
		}
		if err := validate(); err != nil {
			return err
		}
		if step.Playing && out.viewGrant == nil {
			i := sort.Search(len(manifest.Blocks), func(i int) bool { return manifest.Blocks[i].FirstMS > step.MS })
			if i < len(manifest.Blocks) {
				sub, cancel := context.WithCancel(ctx)
				done := make(chan struct{})
				go func() {
					defer close(done)
					// A speculative failure never advances the cursor. The
					// actual read will retry and report any bad block.
					_ = r.Prefetch(sub, manifest.Blocks[i].FirstMS)
					if validate() != nil {
						r.Invalidate()
					}
				}()
				stop = func() { cancel(); <-done }
			}
		}
		line := out
		line.OK = true
		if manifest.Origin == "SAGEOBS1" {
			step.Events = nil
		}
		line.Play = step
		if out.viewGrant != nil {
			line.Play = map[string]any{"ms": step.MS, "ordinal": 0, "playing": step.Playing, "rate": step.Rate, "frame": visible(step.Frame), "events": []any{}}
		}
		data, e := render(c, line)
		if e != nil {
			return e
		}
		if len(data) > maxResponse {
			return errOutput
		}
		n, e := l.deliver(ctx, t, line, data)
		if e != nil && n > 0 {
			out.streamed = true
		}
		return e
	})
	if e == nil {
		out.streamed = true
	}
	return out, e
}
