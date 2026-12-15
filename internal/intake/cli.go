package intake

import (
	"context"
	"database/sql"
	"errors"
	"flag"
	"io"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"time"

	"github.com/YJM1024/aoe2-academy/internal/access"
	"github.com/YJM1024/aoe2-academy/internal/alignment"
	"github.com/YJM1024/aoe2-academy/internal/capability"
	"github.com/YJM1024/aoe2-academy/internal/jobs"
	"github.com/YJM1024/aoe2-academy/internal/replayport"
)

// Terminal isolates credential input and output readiness from the application.
// Ready may wait for a pipe to drain, but never while holding a database lock.
type Terminal struct {
	In       io.Reader
	Out      io.Writer
	Ready    func(context.Context) error
	Password func() (string, error)
	Started  func(id string)
}

type request struct {
	name, home, sha string
	seat            int
	until           int64
	args            []string
	json, queue     bool
	timeout         time.Duration
	filters         map[string]string
}

var errUsage = errors.New("invalid command")

func flags() *flag.FlagSet {
	f := flag.NewFlagSet("intake", flag.ContinueOnError)
	f.SetOutput(io.Discard)
	return f
}

func parse(args []string) (request, error) {
	var c request
	f := flags()
	f.StringVar(&c.home, "home", "", "")
	f.BoolVar(&c.json, "json", false, "")
	if err := f.Parse(args); err != nil && !errors.Is(err, flag.ErrHelp) {
		return c, errUsage
	}
	if f.NArg() == 0 {
		c.name = "help"
		return c, nil
	}
	c.name = f.Arg(0)
	rest := f.Args()[1:]
	f = flags()
	count := 1
	switch c.name {
	case "help", "whoami", "logout", "list":
		count = 0
	case "import", "retry":
		f.BoolVar(&c.queue, "queue", false, "")
		f.DurationVar(&c.timeout, "timeout", jobs.DefaultTimeout, "")
	case "support", "history":
		c.filters = map[string]string{}
		for _, name := range []string{"build", "save", "rules", "mod", "mode", "view", "source", "platform", "format", "protocol"} {
			f.Func(name, "", func(v string) error {
				if v == "" || c.filters[name] != "" {
					return errUsage
				}
				c.filters[name] = v
				return nil
			})
		}
	case "share-view":
		f.IntVar(&c.seat, "player", 0, "")
		f.Int64Var(&c.until, "until", -1, "")
		count = 2
	case "migrate":
		f.StringVar(&c.sha, "sha256", "", "")
		count = 2
	case "offline":
		count = len(rest)
		if count < 1 || count > 4 {
			return c, errUsage
		}
	case "play", "view", "seek", "revoke-view", "export", "share", "revoke":
		count = 2
	case "events", "row":
		count = 3
	case "sync", "pack", "verify", "align", "register", "login", "status", "run", "cancel", "inspect", "open", "replay", "delete":
	default:
		return c, errUsage
	}
	if err := f.Parse(rest); errors.Is(err, flag.ErrHelp) {
		c.name = "help"
		return c, nil
	} else if err != nil {
		return c, errUsage
	}
	c.args = f.Args()
	if len(c.args) != count && !((c.name == "align" || c.name == "sync" || c.name == "history") && len(c.args) == 2) {
		return c, errUsage
	}
	if (c.name == "import" || c.name == "retry") && c.timeout <= 0 {
		return c, errUsage
	}
	if c.name == "offline" || c.name == "migrate" {
		return c, nil
	}
	if c.name == "share-view" && ((c.seat != 1 && c.seat != 2) || c.until < 0) {
		return c, errUsage
	}
	if c.home == "" {
		dir, err := os.UserConfigDir()
		if err != nil {
			return c, errHome
		}
		c.home = filepath.Join(dir, "aoe2-academy", "intake")
	}
	return c, nil
}

func (c request) match(r capability.Report) (capability.Report, error) {
	k := r.Key
	for name, v := range c.filters {
		switch name {
		case "build", "save":
			base := 10
			if name == "save" {
				base = 0
			}
			n, err := strconv.ParseUint(v, base, 32)
			if err != nil {
				return capability.Report{}, errUsage
			}
			if name == "save" {
				k.SaveCode = uint32(n)
			} else {
				k.Build = uint32(n)
			}
		case "rules":
			k.Rules = v
		case "mod":
			k.Mod = v
		case "mode":
			k.Mode = v
		case "view":
			k.View = v
		case "source":
			k.Source = v
		case "platform":
			k.Platform = v
		case "format":
			k.Format = v
		case "protocol":
			k.Protocol = v
		}
	}
	return capability.Match(r, k)
}

type response struct {
	OK        bool                 `json:"ok"`
	Error     *problem             `json:"error,omitempty"`
	Help      string               `json:"help,omitempty"`
	Name      string               `json:"name,omitempty"`
	Token     string               `json:"token,omitempty"`
	Job       *jobs.Job            `json:"job,omitempty"`
	Materials *[]summary           `json:"materials,omitempty"`
	Material  *material            `json:"material,omitempty"`
	Record    any                  `json:"record,omitempty"`
	Support   *capability.Report   `json:"support,omitempty"`
	Replay    *replayport.Decision `json:"replay,omitempty"`
	Alignment *alignment.Report    `json:"alignment,omitempty"`
	Link      string               `json:"link,omitempty"`
	extension
	viewGrant *access.ViewGrant
	streamed  bool
	session   access.Session
	grants    []access.Grant
}

// Run handles one authenticated command. Parse errors and internal errors are
// translated at the edge so that paths, SQL, credentials and raw rows cannot
// appear in diagnostics.
func Run(ctx context.Context, args []string, token string, t Terminal) int {
	c, err := parse(args)
	var result response
	var l *library
	if err == nil && c.name == "help" {
		result.Help = help
	} else if err == nil && (c.name == "offline" || c.name == "migrate") {
		result, err = c.external(ctx, t)
	} else if err == nil {
		l, err = openLibrary(ctx, c.home)
		if err == nil {
			defer l.db.Close()
			result, err = l.execute(ctx, c, token, t)
		}
	}
	if result.streamed {
		if err != nil {
			return 1
		}
		return 0
	}
	if err != nil && result.viewGrant != nil {
		err = restrictedError(err)
	}
	if err != nil {
		result = response{extension: extension{Sync: result.Sync, Block: badBlock(err)}, viewGrant: result.viewGrant, Error: describe(err), Job: result.Job, session: result.session, grants: result.grants}
	} else {
		result.OK = true
	}
	data, e := render(c, result)
	if len(data) > maxResponse && isNew(c.name) {
		err = errOutput
		data, e = render(c, response{Error: describe(err)})
	}
	if e != nil {
		return 1
	}
	// A SIGINT still needs a durable cancellation receipt. Recheck the
	// session even for a failed operation returning job details.
	if ctx.Err() != nil && err != nil {
		ctx = context.WithoutCancel(ctx)
	}
	n, e := l.deliver(ctx, t, result, data)
	if e != nil {
		if n == 0 {
			b, _ := render(c, response{Error: describe(e)})
			t.Out.Write(b)
		}
		return 1
	}
	if err != nil {
		return 1
	}
	return 0
}

func (l *library) execute(ctx context.Context, c request, token string, t Terminal) (response, error) {
	var out response
	a := c.args
	if c.name == "login" || c.name == "register" {
		pwd, err := t.Password()
		if err != nil {
			return out, access.ErrPassword
		}
		out.Name = a[0]
		if c.name == "register" {
			return out, l.acl.Register(ctx, a[0], pwd)
		}
		out.Token, err = l.acl.Login(ctx, a[0], pwd)
		return out, err
	}
	s, err := l.acl.Authenticate(ctx, token)
	if err != nil {
		return out, err
	}
	out.session = s
	switch c.name {
	case "history", "sync", "pack", "verify", "events", "seek", "play", "view", "export", "share-view":
		return l.archiveCommand(ctx, c, out, t)
	case "revoke-view":
		err = l.acl.RevokeView(ctx, s, a[0], a[1])
	case "whoami":
		out.Name = s.Name()
	case "logout":
		return response{}, l.acl.Logout(ctx, token)
	case "import", "retry", "run", "status", "cancel":
		var j jobs.Job
		switch c.name {
		case "import":
			j, err = l.queue.Start(ctx, s.ID(), a[0], c.timeout)
			if err == nil && c.queue {
				j, err = l.pin(ctx, j)
			}
		case "retry":
			j, err = l.queue.Retry(ctx, s.ID(), a[0], c.timeout)
			if err == nil && c.queue && j.Key == "" {
				j, err = l.pin(ctx, j)
			}
		case "cancel":
			j, err = l.queue.Cancel(ctx, s.ID(), a[0])
		default:
			j, err = l.queue.Get(ctx, s.ID(), a[0])
		}
		if err == nil && !c.queue && (c.name == "import" || c.name == "run" || c.name == "retry") {
			if !c.json && t.Started != nil {
				if e := l.update(ctx, func(tx *sql.Tx) error {
					if e := l.acl.ValidateSessionTx(ctx, tx, s); e != nil {
						return e
					}
					t.Started(j.ID)
					return nil
				}); e != nil {
					return out, e
				}
			}
			j, err = l.run(ctx, s, j)
		}
		if j.MaterialID != "" {
			g, e := l.acl.Resolve(ctx, s, j.MaterialID)
			if e != nil {
				return out, e
			}
			out.grants = []access.Grant{g}
		}
		if j.ID != "" {
			out.Job = &j
		}
	case "list":
		var items []summary
		items, out.grants, err = l.list(ctx, s)
		out.Materials = &items
	case "share":
		out.Link, err = l.acl.Share(ctx, s, a[0], a[1])
	case "revoke":
		err = l.acl.Revoke(ctx, s, a[0], a[1])
	case "delete":
		err = l.remove(ctx, s, a[0])
	default:
		m, e := l.read(ctx, s, a[0])
		if e != nil {
			return out, e
		}
		out.grants = []access.Grant{m.grant}
		switch c.name {
		case "open", "inspect":
			out.Material = m.report
		case "row":
			out.Record, err = m.row(ctx, a[1], a[2])
		case "support":
			var r capability.Report
			r, err = c.match(m.report.Support)
			out.Support = &r
		case "replay":
			var decision replayport.Decision
			decision, err = replayport.CheckRecording(ctx, m.report.Recording)
			out.Replay = &decision
		case "align":
			ref := m
			if len(a) == 2 {
				ref, e = l.read(ctx, s, a[1])
				if e != nil {
					return out, e
				}
				out.grants = append(out.grants, ref.grant)
			}
			var r alignment.Report
			r, err = m.align(ctx, ref)
			out.Alignment = &r
		}
	}
	return out, err
}

func (l *library) deliver(ctx context.Context, t Terminal, r response, data []byte) (int, error) {
	if r.session.ID() == "" {
		return t.Out.Write(data)
	}
	total := 0
	for len(data) > 0 {
		if t.Ready != nil {
			if err := t.Ready(ctx); err != nil {
				return total, err
			}
		}
		// No waiting for an input, another connection or a client between
		// authorization and the corresponding bounded write. A revoked
		// reader can never receive a later chunk using its cached grant.
		err := l.update(context.WithoutCancel(ctx), func(tx *sql.Tx) error {
			if r.viewGrant != nil {
				if e := l.acl.ValidateViewTx(ctx, tx, r.session, *r.viewGrant); e != nil {
					return e
				}
			} else if strings.HasPrefix(r.Link, "v_") {
				if e := l.acl.ValidateViewLinkTx(ctx, tx, r.session, r.Link); e != nil {
					return e
				}
			} else if r.Link != "" {
				if e := l.acl.ValidateShareTx(ctx, tx, r.session, r.Link); e != nil {
					return e
				}
			} else if len(r.grants) == 0 {
				if e := l.acl.ValidateSessionTx(ctx, tx, r.session); e != nil {
					return e
				}
			}
			for _, g := range r.grants {
				if e := l.acl.ValidateTx(ctx, tx, r.session, g); e != nil {
					return e
				}
			}
			if e := ctx.Err(); e != nil {
				return e
			}
			part := data[:min(4096, len(data))]
			n, e := t.Out.Write(part)
			total += n
			data = data[n:]
			if e == nil && n != len(part) {
				return io.ErrShortWrite
			}
			return e
		})
		if err != nil {
			return total, err
		}
	}
	return total, nil
}
