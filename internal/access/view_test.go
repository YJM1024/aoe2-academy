package access_test

import (
	"github.com/YJM1024/aoe2-academy/internal/access"
	"path/filepath"
	"sync"
	"testing"
)

func TestViewGrantIsolation(t *testing.T) {
	ctx := t.Context()
	path := filepath.Join(t.TempDir(), "access.db")
	d := open(t, path)
	a, _ := d.register(t, "A")
	b, token := d.register(t, "B")
	c, _ := d.register(t, "C")
	m, e := d.Ensure(ctx, a, "subject")
	check(t, e)
	link, e := d.ShareView(ctx, a, m.ID(), "B", 2, 100)
	check(t, e)
	for _, actor := range []access.Session{a, c} {
		_, e = d.ResolveView(ctx, actor, link)
		denied(t, e)
	}
	_, e = d.Resolve(ctx, b, link)
	denied(t, e)
	_, e = d.Share(ctx, a, m.ID(), "B")
	denied(t, e)
	_, e = d.ShareView(ctx, a, m.ID(), "B", 1, 120)
	denied(t, e)
	second := open(t, path)
	g, e := second.ResolveView(ctx, b, link)
	check(t, e)
	if g.ID() != m.ID() || g.Seat() != 2 || g.Until() != 100 {
		t.Fatal("changed scope")
	}
	check(t, d.RevokeView(ctx, a, m.ID(), "B"))
	full, e := d.Share(ctx, a, m.ID(), "B")
	check(t, e)
	_, e = d.ShareView(ctx, a, m.ID(), "B", 1, 120)
	denied(t, e)
	check(t, d.Revoke(ctx, a, m.ID(), "B"))
	_, e = d.Resolve(ctx, b, full)
	denied(t, e)
	fresh, e := d.ShareView(ctx, a, m.ID(), "B", 2, 100)
	check(t, e)
	if fresh == link {
		t.Fatal("reused link")
	}
	tx, e := second.db.BeginTx(ctx, nil)
	check(t, e)
	denied(t, d.ValidateViewTx(ctx, tx, b, g))
	check(t, tx.Rollback())
	check(t, d.Logout(ctx, token))
	_, e = second.ResolveView(ctx, b, fresh)
	denied(t, e)
	link, e = d.ShareView(ctx, a, m.ID(), "C", 1, 80)
	check(t, e)
	_, e = d.ResolveView(ctx, c, link)
	check(t, e)
	_, e = d.db.Exec("UPDATE access_sessions SET expires=0 WHERE actor=?", c.ID())
	check(t, e)
	_, e = d.ResolveView(ctx, c, link)
	denied(t, e)
	check(t, d.Delete(ctx, a, m.ID()))
	var n int
	check(t, d.db.QueryRow("SELECT count(*) FROM access_views").Scan(&n))
	if n != 0 {
		t.Fatal("orphaned views")
	}
}
func TestViewGrantRace(t *testing.T) {
	ctx := t.Context()
	path := filepath.Join(t.TempDir(), "access.db")
	d, other := open(t, path), open(t, path)
	a, _ := d.register(t, "A")
	b, _ := d.register(t, "B")
	m, e := d.Ensure(ctx, a, "record")
	check(t, e)
	for range 8 {
		var wg sync.WaitGroup
		var x, y string
		var ex, ey error
		wg.Go(func() { x, ex = d.Share(ctx, a, m.ID(), "B") })
		wg.Go(func() { y, ey = other.ShareView(ctx, a, m.ID(), "B", 1, 125) })
		wg.Wait()
		if (ex == nil) == (ey == nil) {
			t.Fatal("roles not exclusive", ex, ey)
		}
		if ex == nil {
			denied(t, ey)
			_, e = d.Resolve(ctx, b, x)
			check(t, e)
			check(t, d.Revoke(ctx, a, m.ID(), "B"))
		} else {
			denied(t, ex)
			_, e = d.ResolveView(ctx, b, y)
			check(t, e)
			check(t, d.RevokeView(ctx, a, m.ID(), "B"))
		}
	}
}
