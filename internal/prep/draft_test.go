package prep

import (
	"math/bits"
	"testing"
)

// Compare the automatic fill against explicit subset enumeration, including
// unequal pools and cases where assigning the first available pick strands
// the second team. The oracle doesn't use draft's ordering or matching logic.
func TestSmallPoolsAgainstEnumeration(t *testing.T) {
	const width = 5
	options := []string{"A", "B", "C", "D", "E"}
	poolFor := func(mask int) []string {
		var pool []string
		for i, name := range options {
			if mask&(1<<i) != 0 {
				pool = append(pool, name)
			}
		}
		return pool
	}
	possible := func(us, them, size int, mirror bool) bool {
		for a := us; a != 0; a = (a - 1) & us {
			if bits.OnesCount(uint(a)) != size {
				continue
			}
			for b := them; b != 0; b = (b - 1) & them {
				if bits.OnesCount(uint(b)) == size && (mirror || a&b == 0) {
					return true
				}
			}
		}
		return false
	}
	for size := 1; size <= 4; size++ {
		p := Default(size)
		for _, mirror := range []bool{false, true} {
			p.AllowMirror = mirror
			for us := range 1 << width {
				for them := range 1 << width {
					r := Result{AvailableMaps: p.Maps, AvailableUs: poolFor(us), AvailableThem: poolFor(them)}
					g, err := r.draft(p, p.Games[0])
					if possible(us, them, size, mirror) != (err == nil) {
						t.Fatalf("inconsistent feasibility %d players mirror=%v %b/%b: %v", size, mirror, us, them, err)
					}
					if err == nil {
						if err := r.validateGame(p, *g); err != nil {
							t.Fatalf("invalid draft: %v", err)
						}
					}
				}
			}
		}
	}
}

// With three choices, swapping both teams' picks immediately would leave
// only the same choice for both in game three. Use C before swapping.
func TestProtectDecider(t *testing.T) {
	p := Default(1)
	p.AllowMirror = false
	p.Civs = p.Civs[:3]
	p.Games[0].Winner = "us"
	g := evaluate(t, p).Next
	conflict := *g.clone()
	conflict.Us[0].Civ, conflict.Them[0].Civ = p.Civs[1], p.Civs[0]
	override, err := Revise(p, conflict)
	if err != nil || len(evaluate(t, override).Warnings) != 2 {
		t.Fatalf("missing next-game mirror warning: %v", err)
	}
	g.Winner = "them"
	series, err := Revise(p, *g)
	if err != nil {
		t.Fatal(err)
	}
	decider := evaluate(t, series).Next
	if decider.Us[0].Civ == decider.Them[0].Civ {
		t.Fatal("draft forced a mirror in the decider")
	}
}
