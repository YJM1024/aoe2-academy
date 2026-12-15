package intake

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/access"
	"github.com/YJM1024/aoe2-academy/internal/alignment"
	"github.com/YJM1024/aoe2-academy/internal/capability"
	"github.com/YJM1024/aoe2-academy/internal/playclock"
	"github.com/YJM1024/aoe2-academy/internal/replaypack"
)

func TestHistoryVersions(t *testing.T) {
	for _, at := range []int64{9, 11} {
		o := response{Support: &capability.Report{}}
		diff := &replaypack.Difference{AtMS: at}
		o.observationHistory(alignment.Report{Status: "different", First: &alignment.Difference{AtMS: 10}}, diff, true)
		first := o.History.(map[string]any)["first"]
		if first == nil || (first == diff) != (at < 10) || o.Support != nil {
			t.Fatal("first difference or withdrawn capabilities")
		}
	}
	for _, status := range []string{"unverified", "different"} {
		o := response{Support: &capability.Report{}}
		a := alignment.Report{Status: status}
		if status == "different" {
			a.First = &alignment.Difference{AtMS: 10}
		}
		o.observationHistory(a, nil, true)
		if o.Support != nil || o.History.(map[string]any)["status"] != status {
			t.Fatal("independent reference ignored")
		}
	}
	a, b, h := os.Getenv("AOE2_NEW_RECORDING"), os.Getenv("AOE2_RECORDINGS"), os.Getenv("AOE2_HOLDOUT")
	if a == "" || b == "" || h == "" {
		t.Skip("requires original, historical builds and holdout set")
	}
	u := newClient(t, filepath.Join(t.TempDir(), "store"), "历史核验")
	var previous string
	for _, tc := range []struct {
		path, build, save string
		packets, unknown  int
	}{
		{a, "188329", "0x44e666", 8056, 575},
		{filepath.Join(b, "de-66.6.aoe2record"), "158041", "0x429999", 3333, 297},
		{filepath.Join(b, "de-61.5.aoe2record"), "107882", "0x3d8000", 6508, 309},
		{filepath.Join(h, "test_recording.aoe2record"), "107882", "0x3d8000", 2674, 136},
		{filepath.Join(h, "MP11.aoe2record"), "160062", "0x429999", 0, 0},
	} {
		id := u.call(t, true, "import", tc.path).Job.MaterialID
		r := u.call(t, true, "history", "-build", tc.build, "-save", tc.save, id)
		result := r.History.(map[string]any)
		ref := result["reference"].(map[string]any)
		if result["status"] != "equal" || result["first"] != nil || ref["packets"] != float64(tc.packets) || ref["unknown"] != float64(tc.unknown) ||
			r.Replay.Status != "unsupported" || r.Support.Replayable || r.Support.Resumable {
			t.Errorf("unexpected comparison for build %s, status %v, packets %v, unknown %v", tc.build, result["status"], ref["packets"], ref["unknown"])
		}
		for _, opt := range []string{"-rules", "-mode", "-view", "-mod", "-platform"} {
			if u.call(t, false, "history", opt, "forged", id).Error.Code != "mismatch" {
				t.Fatal("non-exact combination")
			}
		}
		if previous != "" {
			u.call(t, false, "history", id, previous)
		}
		previous = id
	}
	u.call(t, false, "history", "-build", "158041", previous)
}

func TestPlayCommands(t *testing.T) {
	ctx := t.Context()
	var got []playclock.Command
	collect := func(cmd playclock.Command) error { got = append(got, cmd); return nil }
	if err := commands(ctx, `[{"op":"seek","ms":0},{"op":"speed","rate":0.25},{"op":"speed","rate":"2"}]`, nil, collect); err != nil || len(got) != 3 || got[1].Rate != "0.25" || got[2].Rate != "2" {
		t.Fatal("rate or script", err)
	}
	if err := commands(ctx, "-", strings.NewReader("{\"op\":\"play\"}\n{\"op\":\"next\"}"), collect); err != nil || len(got) != 5 {
		t.Fatal("line mode", err)
	}
	for _, bad := range []string{`[]`, `[{"op":"seek"}]`, `[{"op":"play","op":"pause"}]`, `[{"op":"speed","rate":3}]`, `[{"op":"seek","ms":-1}]`, strings.Repeat(" ", scriptLimit+1)} {
		if commands(ctx, bad, nil, collect) == nil {
			t.Fatal("invalid command accepted")
		}
	}
	if e := commands(ctx, "-", strings.NewReader(strings.Repeat("{\"op\":\"next\"}\n", 257)), collect); !errors.Is(e, errOutput) {
		t.Fatal("step limit")
	}
}

func TestControlledPack(t *testing.T) {
	src := os.Getenv("ACADEMY_DES05_CANCEL")
	if src == "" {
		t.Skip("requires authorized short-lived object sample")
	}
	path := t.TempDir()
	home := filepath.Join(path, "library")
	a, b := newClient(t, home, "甲"), newClient(t, home, "乙")
	id := a.call(t, true, "import", src).Job.MaterialID
	a.call(t, false, "seek", id, "0")
	pack := a.call(t, true, "pack", id).Pack
	if pack == nil || pack.FirstMS != 1040 || len(pack.Blocks) < 2 {
		t.Fatal("incomplete pack")
	}
	for _, v := range []struct {
		from, to string
		time     int64
		source   string
		row      int
	}{
		{"1008202", "1008203", 1008202, "events", 2604}, {"1009008", "1009009", 1009008, "commands", 4198}, {"1009021", "1009022", 1009021, "entities", 3187281},
	} {
		match := false
		for _, ev := range *a.call(t, true, "events", id, v.from, v.to).Events {
			if ev.AtMS == v.time && ev.Source == v.source && ev.Row == v.row {
				match = true
			}
		}
		if !match {
			t.Errorf("missing %s row %d", v.source, v.row)
		}
	}
	if len(*a.call(t, true, "events", id, "0", "0").Events) != 0 {
		t.Fatal("empty interval")
	}
	a.call(t, false, "events", id, "1", "0")
	if r := a.call(t, true, "seek", id, "1009008"); r.Seek.AtMS != 1008085 {
		t.Fatal("borrowed future observation")
	}
	destination := filepath.Join(path, "standalone")
	a.call(t, true, "export", id, destination)
	a.call(t, false, "export", id, destination)
	a.call(t, false, "export", id, filepath.Join(home, "invalid"))
	internal, _ := filepath.Glob(filepath.Join(home, "snapshot-*", "archive.pack"))
	if len(internal) != 1 {
		t.Fatal("archive count")
	}
	outside := client{home: filepath.Join(path, "no-db")}
	outside.call(t, false, "offline", internal[0], "1008085")
	if v := outside.call(t, true, "offline", destination, "1009008"); v.Offline.Frame.AtMS != 1008085 || v.Offline.Manifest.RootSHA256 != pack.RootSHA256 {
		t.Fatal("independent copy mismatch")
	}
	if _, e := os.Stat(outside.home); !os.IsNotExist(e) {
		t.Fatal("offline used a database")
	}
	share := func() string {
		return a.call(t, true, "share-view", "-player", "2", "-until", "260338", id, "乙").Link
	}
	ref := share()
	a.call(t, false, "share", id, "乙")
	for _, cmd := range [][]string{{"open", ref}, {"verify", ref}, {"row", ref, "world", "1"}, {"seek", ref, "1"}, {"history", ref}, {"sync", ref}, {"pack", ref}, {"events", ref, "0", "1"}, {"export", ref, destination}, {"view", ref, "260339"}} {
		if b.call(t, false, cmd...).Error.Code != "denied" {
			t.Fatal("bypassed scope", cmd[0])
		}
	}
	var old playerEntity
	for i, ms := range []string{"258336", "259337", "260338"} {
		v := b.call(t, true, "view", ref, ms).View
		found := false
		for _, o := range v.Entities {
			if o.ID != 4944 {
				continue
			}
			found = true
			if o.LastSeenMS == nil || o.X == nil || o.Y == nil || o.Remembered != (i == 1) {
				t.Fatalf("wrong visibility at %s", ms)
			}
			if i == 1 && (*o.LastSeenMS != 258336 || *o.X != *old.X || *o.Y != *old.Y) {
				t.Fatal("unseen position changed")
			}
			old = o
		}
		if !found {
			t.Errorf("missing observation at %s", ms)
		}
	}
	// Deliver the first bounded segment, revoke while the terminal is not
	// ready for the next, then prove that the cached result cannot continue.
	var output bytes.Buffer
	n := 0
	code := Run(t.Context(), []string{"-home", home, "-json", "play", ref, `[{"op":"seek","ms":259337},{"op":"pause"}]`}, b.token, Terminal{Out: &output, Ready: func(context.Context) error {
		n++
		if n == 2 {
			a.call(t, true, "revoke-view", id, "乙")
		}
		return nil
	}})
	if code == 0 || n != 2 || output.Len() != 4096 {
		t.Fatalf("late playback delivery %d %d %d", code, n, output.Len())
	}
	for _, bad := range []string{"queue_id", "fog", "row", "action", "visibility", "sha256", "master_count", "players"} {
		if strings.Contains(output.String(), fmt.Sprintf("%q", bad)) {
			t.Fatal("restricted payload", bad)
		}
	}
	newer := share()
	if newer == ref {
		t.Fatal("link recycled")
	}
	b.call(t, false, "view", ref, "259337")
	l, e := openLibrary(t.Context(), home)
	if e != nil {
		t.Fatal(e)
	}
	defer l.db.Close()
	s, e := l.acl.Authenticate(t.Context(), b.token)
	if e != nil {
		t.Fatal(e)
	}
	g, e := l.acl.ResolveView(t.Context(), s, newer)
	if e != nil {
		t.Fatal(e)
	}
	// Begin an owner export, then revoke the exact session while the
	// source handle remains open. The final transaction must not publish.
	ownerToken := a.call(t, true, "login", "甲").Token
	owner, e := l.acl.Authenticate(t.Context(), ownerToken)
	if e != nil {
		t.Fatal(e)
	}
	grant, e := l.acl.Resolve(t.Context(), owner, id)
	if e != nil {
		t.Fatal(e)
	}
	ar, e := l.controlled(t.Context(), response{session: owner, grants: []access.Grant{grant}})
	if e != nil {
		t.Fatal(e)
	}
	defer ar.close()
	if e = l.acl.Logout(t.Context(), ownerToken); e != nil {
		t.Fatal(e)
	}
	denied := filepath.Join(path, "no-publication.pack")
	if e = l.export(t.Context(), owner, grant, ar, denied); !errors.Is(e, access.ErrDenied) {
		t.Fatal("late owner publication", e)
	}
	if _, e = os.Stat(denied); !os.IsNotExist(e) {
		t.Fatal("post-logout export delivered")
	}
	a.call(t, true, "delete", id)
	var late bytes.Buffer
	if _, e = l.deliver(t.Context(), Terminal{Out: &late}, response{session: s, viewGrant: &g}, []byte("private")); !errors.Is(e, access.ErrDenied) || late.Len() != 0 {
		t.Fatal("late delete")
	}
	if _, e = os.Stat(internal[0]); !os.IsNotExist(e) {
		t.Fatal("controlled package survived deletion")
	}
	b.call(t, false, "view", newer, "259337")
	outside.call(t, true, "offline", destination, "259337")
	// Flip the first compressed byte of a real block in the external copy.
	f, e := os.OpenFile(destination, os.O_RDWR, 0)
	if e != nil {
		t.Fatal(e)
	}
	var v [1]byte
	off := pack.Blocks[1].Offset
	if _, e = f.ReadAt(v[:], off); e != nil {
		t.Fatal(e)
	}
	v[0] ^= 1
	if _, e = f.WriteAt(v[:], off); e != nil {
		t.Fatal(e)
	}
	f.Close()
	bad := outside.call(t, false, "offline", destination)
	if bad.Block == nil || bad.Block.ID != pack.Blocks[1].ID {
		t.Fatal("bad block location")
	}
	var buf bytes.Buffer
	if Run(t.Context(), []string{"-json", "offline", destination, "play", "-"}, "", Terminal{In: strings.NewReader("{\"op\":\"seek\",\"ms\":1040}\n"), Out: &buf}) != 0 || !json.Valid(buf.Bytes()) {
		t.Fatal("independent first block could not play")
	}
}

func TestMigrationCLI(t *testing.T) {
	old, sum := os.Getenv("ACADEMY_OBS"), os.Getenv("ACADEMY_OBS_SHA256")
	if old == "" || sum == "" {
		t.Skip("requires the authorized SAGEOBS1 package and independent file digest")
	}
	d := t.TempDir()
	u := client{home: filepath.Join(d, "unused")}
	dest := filepath.Join(d, "copy.pack")
	u.call(t, false, "migrate", "-sha256", strings.Repeat("0", 64), old, dest)
	if _, e := os.Stat(dest); !os.IsNotExist(e) {
		t.Fatal("unverified file published")
	}
	m := u.call(t, true, "migrate", "-sha256", sum, old, dest).Migrate
	if m.Origin != "SAGEOBS1" || m.FirstMS != 4946 || m.LastMS != 1909997 {
		t.Fatal("wrong legacy scope")
	}
	stage, e := stageFile(filepath.Join(d, "not-authorized.pack"))
	if e != nil {
		t.Fatal(e)
	}
	defer stage.close()
	file, e := os.Open(dest)
	if e != nil {
		t.Fatal(e)
	}
	defer file.Close()
	if _, e = io.Copy(stage, file); e != nil {
		t.Fatal(e)
	}
	// Before final grant validation, a complete copy must still fail
	// through the actual standalone entry, even under a different name.
	u.call(t, false, "offline", filepath.Join(d, stage.tmp))
	v := u.call(t, true, "offline", dest).Offline
	if v.Header == nil || len(v.Header.Report.Gaps) == 0 || v.Header.Map.Frames != 1893 {
		t.Fatal("lost gaps")
	}
	for _, tail := range [][]string{{"events", "0", "100"}, {"play", `[{"op":"next"}]`}} {
		if u.call(t, false, append([]string{"offline", dest}, tail...)...).Error.Code != "missing_track" {
			t.Fatal("unknown track presented as empty")
		}
	}
	frame := u.call(t, true, "offline", dest, "4946").Offline.Frame
	if len(frame.Entities) == 0 || frame.Entities[0].Generation != 0 || frame.Entities[0].Action != nil || len(frame.Events) != 0 || len(frame.Fog) != 0 {
		t.Fatal("invented legacy tracks")
	}
	original, e := os.ReadFile(old)
	if e != nil || digest(original) != sum {
		t.Fatal("old package changed")
	}
	wrong := filepath.Join(d, "link")
	if e = os.Symlink(old, wrong); e != nil {
		t.Fatal(e)
	}
	u.call(t, false, "migrate", "-sha256", sum, wrong, dest+".other")
	// Swap the filename between two real commands on the same reader.
	var b bytes.Buffer
	in := strings.NewReader("{\"op\":\"seek\",\"ms\":4946}\n{\"op\":\"play\"}\n")
	out := &swapWriter{Buffer: &b, swap: func() {
		if e := os.Rename(dest, dest+".saved"); e != nil {
			t.Fatal(e)
		}
	}}
	if Run(t.Context(), []string{"-json", "offline", dest, "play", "-"}, "", Terminal{In: in, Out: out}) != 1 ||
		!bytes.Contains(b.Bytes(), []byte(`"code":"integrity"`)) {
		t.Fatal("changed offline path went unnoticed")
	}
}

type swapWriter struct {
	*bytes.Buffer
	swap func()
}

func (s *swapWriter) Write(b []byte) (int, error) {
	n, e := s.Buffer.Write(b)
	if s.swap != nil {
		s.swap()
		s.swap = nil
	}
	return n, e
}
