package access_test

import (
	"bytes"
	"context"
	"crypto/sha256"
	"database/sql"
	"errors"
	"path/filepath"
	"strings"
	"sync"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/access"
	"modernc.org/sqlite"
)

const passphrase = "本机账户的测试口令请勿用于其他场合"

type directory struct {
	*access.Store
	db *sql.DB
}

func open(t *testing.T, path string) directory {
	t.Helper()
	db, err := sql.Open("sqlite", "file:"+path+"?_pragma=busy_timeout(10000)&_pragma=foreign_keys(1)&_txlock=immediate")
	check(t, err)
	t.Cleanup(func() { check(t, db.Close()) })
	store, err := access.New(t.Context(), db)
	check(t, err)
	return directory{store, db}
}

func check(t *testing.T, err error) {
	t.Helper()
	if err != nil {
		t.Fatal(err)
	}
}

func denied(t *testing.T, err error) {
	t.Helper()
	if !errors.Is(err, access.ErrDenied) {
		t.Fatalf("need access denied, got %v", err)
	}
}

func (d directory) register(t *testing.T, name string) (access.Session, string) {
	t.Helper()
	ctx := t.Context()
	check(t, d.Register(ctx, name, passphrase))
	token, err := d.Login(ctx, name, passphrase)
	check(t, err)
	session, err := d.Authenticate(ctx, token)
	check(t, err)
	if session.Name() != name || session.ID() == "" || session.ID() == token {
		t.Fatal("missing or unsafe identity")
	}
	return session, token
}

func TestLoginAndExpiry(t *testing.T) {
	ctx := t.Context()
	d := open(t, filepath.Join(t.TempDir(), "accounts.db"))
	for _, name := range []string{"", "-help", "../elsewhere", "A\x00B", "甲\n乙", "  "} {
		if !errors.Is(d.Register(ctx, name, passphrase), access.ErrName) {
			t.Fatal("invalid account name accepted")
		}
	}
	for _, password := range []string{"", "十一字以下", "twelve bytes\n", string(bytes.Repeat([]byte("A"), 1025))} {
		if !errors.Is(d.Register(ctx, "甲", password), access.ErrPassword) {
			t.Fatal("invalid password accepted")
		}
	}
	a, first := d.register(t, "甲")
	initial, err := d.Ensure(ctx, a, "private")
	check(t, err)
	if !errors.Is(d.Register(ctx, "甲", passphrase), access.ErrTaken) {
		t.Fatal("duplicate account accepted")
	}
	for _, name := range []string{"甲", "乙"} {
		token, err := d.Login(ctx, name, passphrase+"x")
		denied(t, err)
		if token != "" {
			t.Fatal("login failure returned a token")
		}
	}
	for _, invalid := range []string{"", a.ID(), a.Name(), first + "x", strings.Repeat("!", len(first))} {
		session, err := d.Authenticate(ctx, invalid)
		denied(t, err)
		if session.ID() != "" {
			t.Fatal("invalid token disclosed identity")
		}
	}
	second, err := d.Login(ctx, "甲", passphrase)
	check(t, err)
	if first == second {
		t.Fatal("repeated login reused token")
	}
	var salt, verifier, digest []byte
	check(t, d.db.QueryRow("SELECT salt, verifier FROM access_accounts").Scan(&salt, &verifier))
	want := sha256.Sum256([]byte(first))
	check(t, d.db.QueryRow("SELECT digest FROM access_sessions WHERE digest=?", want[:]).Scan(&digest))
	if len(salt) < 16 || len(verifier) != 32 || !bytes.Equal(digest, want[:]) || bytes.Equal(verifier, []byte(passphrase)) {
		t.Fatal("credentials must be stored as salted verifier and session digest")
	}
	check(t, d.Logout(ctx, first))
	block := func() error { t.Fatal("delivered from wrong session"); return nil }
	denied(t, d.WithGrant(ctx, a, initial, block))
	denied(t, d.Delete(ctx, a, initial.ID()))
	_, err = d.Authenticate(ctx, first)
	denied(t, err)
	_, err = d.Ensure(ctx, a, "after logout")
	denied(t, err)
	active, err := d.Authenticate(ctx, second)
	check(t, err)
	denied(t, d.WithGrant(ctx, active, initial, block))
	refreshed, err := d.Resolve(ctx, active, initial.ID())
	check(t, err)
	_, err = d.db.Exec("UPDATE access_sessions SET expires=0")
	check(t, err)
	denied(t, d.WithGrant(ctx, active, refreshed, block))
	_, err = d.Authenticate(ctx, second)
	denied(t, err)
	_, err = d.Ensure(ctx, active, "after expiry")
	denied(t, err)
}

func TestPrivateSharesAndDeletion(t *testing.T) {
	ctx := t.Context()
	path := filepath.Join(t.TempDir(), "materials.db")
	d := open(t, path)
	a, ownerToken := d.register(t, "甲")
	b, readerToken := d.register(t, "乙")
	c, _ := d.register(t, "丙")
	const key = "recording/digest/parse-v1"
	owned, err := d.Ensure(ctx, a, key)
	check(t, err)
	if !owned.Owned() || owned.Owner() != a.ID() || owned.Key() != key {
		t.Fatal("incorrect ownership")
	}
	other, err := d.Ensure(ctx, b, key)
	check(t, err)
	if other.ID() == owned.ID() {
		t.Fatal("identical material crossed accounts")
	}
	for _, ref := range []string{owned.ID(), key, "missing", ""} {
		got, err := d.Resolve(ctx, b, ref)
		denied(t, err)
		if got != (access.Grant{}) {
			t.Fatal("denial disclosed material")
		}
	}
	_, err = d.Share(ctx, b, owned.ID(), c.Name())
	denied(t, err)
	_, err = d.Share(ctx, a, owned.ID(), a.Name())
	denied(t, err)
	_, err = d.Share(ctx, a, owned.ID(), "未知")
	denied(t, err)
	link, err := d.Share(ctx, a, owned.ID(), b.Name())
	check(t, err)
	third, err := d.Share(ctx, a, owned.ID(), c.Name())
	check(t, err)
	validateShare := func(actor access.Session, ref string) error {
		tx, err := d.db.BeginTx(ctx, nil)
		check(t, err)
		defer tx.Rollback()
		return d.ValidateShareTx(ctx, tx, actor, ref)
	}
	check(t, validateShare(a, link))
	denied(t, validateShare(b, link))
	if link == third || link == owned.ID() {
		t.Fatal("share references must be recipient specific")
	}
	_, err = d.Resolve(ctx, c, link)
	denied(t, err)
	_, err = d.Resolve(ctx, b, owned.ID())
	denied(t, err)
	cached, err := d.Resolve(ctx, b, link)
	check(t, err)
	if cached.ID() != owned.ID() || cached.Owned() || cached.Owner() != a.ID() {
		t.Fatal("recipient not bound to intended read-only material")
	}
	_, err = d.Share(ctx, b, link, c.Name())
	denied(t, err)
	if leaked, err := d.Share(ctx, b, owned.ID(), c.Name()); leaked != "" || !errors.Is(err, access.ErrDenied) {
		t.Fatal("existing share disclosed on duplicate request")
	}
	denied(t, d.Delete(ctx, b, link))
	denied(t, d.Revoke(ctx, b, link, c.Name()))
	block := func() error { t.Fatal("stale data delivered"); return nil }
	denied(t, d.WithGrant(ctx, c, cached, block))
	check(t, d.Revoke(ctx, a, owned.ID(), b.Name()))
	denied(t, validateShare(a, link))
	check(t, validateShare(a, third))
	denied(t, d.WithGrant(ctx, b, cached, block))
	_, err = d.Resolve(ctx, b, link)
	denied(t, err)
	_, err = d.Resolve(ctx, c, third)
	check(t, err)
	newLink, err := d.Share(ctx, a, owned.ID(), b.Name())
	check(t, err)
	if newLink == link {
		t.Fatal("regrant reactivated the old link")
	}
	denied(t, validateShare(a, link))
	check(t, validateShare(a, newLink))
	denied(t, d.WithGrant(ctx, b, cached, block))
	renewed, err := d.Resolve(ctx, b, newLink)
	check(t, err)
	delivered := 0
	check(t, d.WithGrant(ctx, b, renewed, func() error { delivered++; return nil }))
	if delivered != 1 {
		t.Fatal("valid recipient did not receive exactly one result")
	}
	check(t, d.Delete(ctx, a, owned.ID()))
	check(t, d.db.Close())
	d = open(t, path)
	// Reopen with real, still-valid sessions. Old capabilities stay revoked.
	denied(t, validateShare(a, newLink))
	denied(t, d.WithGrant(ctx, b, renewed, block))
	_, err = d.Ensure(ctx, a, key)
	denied(t, err)
	_, err = d.Ensure(ctx, a, "other input")
	check(t, err)
	stale := a
	a, err = d.Authenticate(ctx, ownerToken)
	check(t, err)
	b, err = d.Authenticate(ctx, readerToken)
	check(t, err)
	reimport, err := d.Ensure(ctx, a, key)
	check(t, err)
	if reimport.ID() == owned.ID() {
		t.Fatal("reimport reused a deleted identifier")
	}
	_, err = d.Ensure(ctx, stale, key)
	denied(t, err)
	denied(t, d.WithGrant(ctx, a, owned, block))
	_, err = d.Ensure(ctx, b, key)
	check(t, err)
	for _, old := range []string{link, newLink, third, owned.ID(), reimport.ID()} {
		_, err = d.Resolve(ctx, b, old)
		denied(t, err)
	}
	_, err = d.Resolve(ctx, a, owned.ID())
	denied(t, err)
	_, err = d.Resolve(ctx, c, third)
	denied(t, err)
	_, err = d.Resolve(ctx, b, other.ID())
	check(t, err)
}

func TestConcurrentUse(t *testing.T) {
	ctx := t.Context()
	path := filepath.Join(t.TempDir(), "shared.db")
	first, second := open(t, path), open(t, path)
	a, _ := first.register(t, "甲")
	b, _ := first.register(t, "乙")
	var wg sync.WaitGroup
	const n = 8
	var ids, links [n]string
	for i := range n {
		wg.Go(func() {
			d := []directory{first, second}[i%2]
			g, err := d.Ensure(ctx, a, "only one")
			if err != nil {
				t.Error(err)
				return
			}
			ids[i] = g.ID()
			links[i], err = d.Share(ctx, a, g.ID(), b.Name())
			if err != nil {
				t.Error(err)
			}
		})
	}
	wg.Wait()
	for i := range n {
		if ids[i] == "" || ids[i] != ids[0] || links[i] == "" || links[i] != links[0] {
			t.Fatal("racing duplicate import or share diverged")
		}
	}

	// A result was fetched on a different connection before the revocation.
	ready := make(chan error, 1)
	finish := make(chan struct{})
	result := make(chan error, 1)
	go func() {
		g, err := first.Resolve(ctx, b, links[0])
		ready <- err
		<-finish
		if err == nil {
			err = first.WithGrant(ctx, b, g, func() error { return errors.New("delivered after revocation") })
		}
		result <- err
	}()
	if err := <-ready; err != nil {
		close(finish)
		t.Fatal(err)
	}
	err := second.Revoke(ctx, a, ids[0], b.Name())
	close(finish)
	check(t, err)
	denied(t, <-result)

	// Conversely, an already-authorized delivery holds the SQLite writer
	// lock. A second connection cannot commit revocation until it finishes.
	link, err := first.Share(ctx, a, ids[0], b.Name())
	check(t, err)
	g, err := first.Resolve(ctx, b, link)
	check(t, err)
	second.db.SetMaxOpenConns(1)
	_, err = second.db.Exec("PRAGMA busy_timeout=0")
	check(t, err)
	tx, err := first.db.BeginTx(ctx, nil)
	check(t, err)
	defer tx.Rollback()
	check(t, first.ValidateTx(ctx, tx, b, g))
	err = second.Revoke(ctx, a, ids[0], b.Name())
	var busy *sqlite.Error
	if !errors.As(err, &busy) || busy.Code() != 5 { // SQLITE_BUSY
		t.Fatalf("revocation overtook active delivery: %v", err)
	}
	check(t, tx.Commit())
	check(t, second.Revoke(ctx, a, ids[0], b.Name()))
	denied(t, first.WithGrant(ctx, b, g, func() error { t.Fatal("old share accepted"); return nil }))
}

func TestAtomicPublication(t *testing.T) {
	ctx := t.Context()
	d := open(t, filepath.Join(t.TempDir(), "transactions.db"))
	a, _ := d.register(t, "甲")
	tx, err := d.db.BeginTx(ctx, nil)
	check(t, err)
	grant, err := d.EnsureTx(ctx, tx, a, "digest")
	check(t, err)
	check(t, d.ValidateTx(ctx, tx, a, grant))
	check(t, tx.Rollback())
	_, err = d.Resolve(ctx, a, grant.ID())
	denied(t, err)
	live, err := d.Ensure(ctx, a, "digest")
	check(t, err)
	tx, err = d.db.BeginTx(ctx, nil)
	check(t, err)
	check(t, d.DeleteTx(ctx, tx, a, live.ID()))
	denied(t, d.ValidateTx(ctx, tx, a, live))
	check(t, tx.Rollback())
	_, err = d.Resolve(ctx, a, live.ID())
	check(t, err)
	cancelled, cancel := context.WithCancel(ctx)
	cancel()
	if err := d.WithGrant(cancelled, a, live, func() error {
		t.Fatal("cancelled delivery")
		return nil
	}); !errors.Is(err, context.Canceled) {
		t.Fatalf("cancelled caller got %v", err)
	}
}
