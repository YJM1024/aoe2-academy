package intake

import (
	"bytes"
	"encoding/json"
	"errors"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/access"
)

type client struct{ home, token, password string }

func (u client) call(t *testing.T, ok bool, args ...string) response {
	t.Helper()
	var b bytes.Buffer
	in := Terminal{Out: &b, Password: func() (string, error) { return u.password, nil }}
	code := Run(t.Context(), append([]string{"-home", u.home, "-json"}, args...), u.token, in)
	var r response
	if json.Unmarshal(b.Bytes(), &r) != nil || (code == 0) != ok || r.OK != ok || (r.Error == nil) != ok {
		t.Fatalf("unexpected %s exit %d, error %+v", args[0], code, r.Error)
	}
	for _, secret := range []string{u.home, u.password, u.token} {
		if secret != "" && strings.Contains(b.String(), secret) {
			t.Fatal("private value in response")
		}
	}
	return r
}

func newClient(t *testing.T, home, name string) client {
	t.Helper()
	u := client{home: home, password: "测试密码-仅本机使用-12345" + name}
	u.call(t, true, "register", name)
	u.token = u.call(t, true, "login", name).Token
	if u.token == "" {
		t.Fatal("empty session")
	}
	return u
}

func TestAccounts(t *testing.T) {
	home := filepath.Join(t.TempDir(), "本机库 #1")
	a := newClient(t, home, "甲")
	if a.call(t, true, "whoami").Name != "甲" {
		t.Fatal("wrong account")
	}
	a.call(t, false, "register", "甲")
	forged := client{home: home, token: "甲", password: "not-a-valid-credential"}
	forged.call(t, false, "login", "甲")
	forged.call(t, false, "list")
	a.call(t, false, "register", "甲", "extra")
	a.call(t, false, "--owner", "甲", "list")
	a.call(t, true, "logout")
	a.call(t, false, "whoami")
	if err := os.Chmod(home, 0755); err != nil {
		t.Fatal(err)
	}
	if got := a.call(t, false, "list"); got.Error.Code != "library" {
		t.Fatal("unprotected directory accepted")
	}
}

func TestRejectedInput(t *testing.T) {
	d := t.TempDir()
	u := newClient(t, filepath.Join(d, "library"), "档案员")
	input := filepath.Join(d, "sensitive.aoe2record")
	if err := os.WriteFile(input, []byte("corrupt"), 0600); err != nil {
		t.Fatal(err)
	}
	r := u.call(t, false, "import", input)
	if r.Job == nil || r.Job.State != "failed" || r.Job.MaterialID != "" || strings.Contains(r.Error.Message, "sensitive") {
		t.Fatal("missing failure boundary")
	}
	if u.call(t, true, "status", r.Job.ID).Job.State != "failed" {
		t.Fatal("failure not persisted")
	}
	u.call(t, false, "import", filepath.Join(u.home, "intake.sqlite"))
	u.call(t, false, "import", filepath.Join(d, "absent"))
	if len(*u.call(t, true, "list").Materials) != 0 {
		t.Fatal("failure published")
	}
	if slots, _ := filepath.Glob(filepath.Join(u.home, "snapshot-*")); len(slots) != 0 {
		t.Fatal("stage not cleaned")
	}
}

func TestIntakeRecording(t *testing.T) {
	src, zip := os.Getenv("AOE2_NEW_RECORDING"), os.Getenv("ACADEMY_E2E_ZIP")
	if src == "" || zip == "" {
		t.Skip("requires the authorized 188329 original and its ZIP")
	}
	d := t.TempDir()
	home := filepath.Join(d, "library")
	a := newClient(t, home, "甲")
	b := newClient(t, home, "乙")
	queued := a.call(t, true, "import", "-queue", src).Job
	if queued.State != "queued" || queued.MaterialID != "" {
		t.Fatal("unexpected queue state")
	}
	b.call(t, false, "status", queued.ID)
	a.call(t, true, "cancel", queued.ID)
	a.call(t, false, "run", queued.ID)
	job := a.call(t, true, "retry", queued.ID).Job
	if job.Attempt != 2 || job.State != "succeeded" || job.Reused || !job.Playable || !job.PendingAnalysis {
		t.Fatal("retry did not publish once")
	}
	id := job.MaterialID
	z := a.call(t, true, "import", zip).Job
	if !z.Reused || z.MaterialID != id {
		t.Fatal("ZIP did not reuse original")
	}
	m := a.call(t, true, "inspect", id).Material
	if len(m.Transports) != 2 || m.Recording.Build != 188329 || m.Recording.SaveCode != 0x44e666 ||
		m.Manifest == m.RecordingSHA || m.RecordingSHA != m.Files["match.aoe2record"] {
		t.Fatal("source identity mismatch")
	}
	support := a.call(t, true, "support", "-build", "188329", "-save", "0x44e666", id).Support
	if !support.Readable || support.Replayable || support.Resumable {
		t.Fatal("unsupported claim")
	}
	a.call(t, false, "support", "-save", "0x44e667", id)
	a.call(t, false, "support", "-view", "player", id)
	a.call(t, true, "row", id, "commands", "1")
	a.call(t, false, "row", id, "commands", "0")
	r := a.call(t, true, "replay", id).Replay
	if r.Status != "unsupported" || r.Commands != len(m.Recording.Timeline) {
		t.Fatal("incorrect fallback")
	}
	a.call(t, false, "align", id)
	b.call(t, false, "inspect", id)
	link := a.call(t, true, "share", id, "乙").Link
	b.call(t, true, "open", link)
	b.call(t, false, "delete", link)

	// Read through the real grant, then revoke it in another connection
	// before delivery. An old result cannot outlive its authorization.
	l, err := openLibrary(t.Context(), home)
	if err != nil {
		t.Fatal(err)
	}
	defer l.db.Close()
	c, err := parse([]string{"open", link})
	if err != nil {
		t.Fatal(err)
	}
	pending, err := l.execute(t.Context(), c, b.token, Terminal{})
	if err != nil {
		t.Fatal(err)
	}
	data, err := render(c, pending)
	if err != nil {
		t.Fatal(err)
	}
	a.call(t, true, "revoke", id, "乙")
	var recipient bytes.Buffer
	if n, err := l.deliver(t.Context(), Terminal{Out: &recipient}, pending, data); !errors.Is(err, access.ErrDenied) || n != 0 || recipient.Len() != 0 {
		t.Fatal("late output")
	}
	b.call(t, false, "open", link)
	newLink := a.call(t, true, "share", id, "乙").Link
	if newLink == link {
		t.Fatal("revoked link was recycled")
	}

	// Verify the source boundary even if a private path is guessed. Changing
	// a read-only catalog payload must invalidate the cached result.
	files, _ := filepath.Glob(filepath.Join(home, "snapshot-*", "*", "match.aoe2record"))
	if len(files) != 1 {
		t.Fatal("multiple or missing material versions")
	}
	b.call(t, false, "import", files[0])
	path := filepath.Join(filepath.Dir(filepath.Dir(files[0])), "report.json")
	if os.Chmod(path, 0600) != nil || os.WriteFile(path, []byte("{}"), 0400) != nil || os.Chmod(path, 0400) != nil {
		t.Fatal("could not change private test copy")
	}
	a.call(t, false, "inspect", id)
	a.call(t, false, "import", src)
	a.call(t, true, "delete", id)
	b.call(t, false, "open", newLink)
	a.call(t, false, "status", job.ID)
	if _, err = os.Stat(files[0]); !errors.Is(err, os.ErrNotExist) {
		t.Fatal("controlled source not removed")
	}
	next := a.call(t, true, "import", src).Job
	if next.MaterialID == id || next.Reused {
		t.Fatal("deleted version revived")
	}
	b.call(t, false, "open", newLink)
}

// Check the JSON delivered to the account, including the distinction between
// a missing list, an empty list and a list containing a null element.
func TestIntakeExports(t *testing.T) {
	first, second := os.Getenv("AOE_PLAYBACK_KOTD4"), os.Getenv("ACADEMY_DES05_CANCEL")
	if first == "" || second == "" {
		t.Skip("requires both authorized state exports")
	}
	u := newClient(t, filepath.Join(t.TempDir(), "library"), "档案员")
	var ids []string
	for _, tc := range []struct {
		path                                  string
		windows, start, end, minimum, maximum int64
	}{
		{first, 1893, 4946, 1909997, 468, 1018},
		{second, 1801, 1040, 1802424, 546, 1040},
	} {
		j := u.call(t, true, "import", tc.path).Job
		if j.State != "succeeded" || j.Reused || !j.Playable || !j.PendingAnalysis {
			t.Fatal("expected a new playable export awaiting analysis")
		}
		id := j.MaterialID
		ids = append(ids, id)
		m := u.call(t, true, "inspect", id).Material
		w := m.Observation.Tracks["world"]
		if w.Samples != tc.windows || w.FirstMS != tc.start || w.LastMS != tc.end ||
			w.MinIntervalMS != tc.minimum || w.MaxIntervalMS != tc.maximum {
			t.Fatal("export clock mismatch")
		}
		a := u.call(t, true, "align", id).Alignment
		if a.Status != "matched" || a.First != nil || a.IndependentEngine || a.ReferenceManifest != m.Manifest {
			if a.First != nil {
				t.Errorf("first transcription difference at %s row %d field %s", a.First.Track, a.First.Row, a.First.Field)
			} else {
				t.Errorf("incorrect same-export comparison: %s", a.Status)
			}
		}
	}
	if u.call(t, false, "align", ids[0], ids[1]).Error.Code != "identity" {
		t.Fatal("cross-export comparison must fail")
	}
	for _, tc := range []struct{ row, want string }{{"2", "null"}, {"1527", "[]"}} {
		r := u.call(t, true, "row", ids[0], "commands", tc.row)
		values := r.Record.(map[string]any)["values"].(map[string]any)
		v, present := values["unitIds.list.element"]
		raw, err := json.Marshal(v)
		if !present || err != nil || string(raw) != tc.want {
			t.Errorf("commands row %s did not preserve %s", tc.row, tc.want)
		}
	}
}
