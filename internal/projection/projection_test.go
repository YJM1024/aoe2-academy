package projection

import (
	"context"
	"math"
	"reflect"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/observation"
	"github.com/YJM1024/aoe2-academy/internal/statefeed"
)

func ptr[T any](v T) *T { return &v }

// Minimal input rows for field-level invariants. The acceptance tests below
// exercise the real observation stream and reader, including nonuniform clocks.
func rows(w int) statefeed.Frame {
	at := int64(100 + w*10)
	f := statefeed.Frame{Window: w, AtMS: at, Events: []statefeed.Event{{AtMS: at, Row: 8}},
		Fog: []statefeed.Fog{{AtMS: at, X: 1, Y: 2, Mask: 4}, {AtMS: at, X: 1, Y: 2, Mask: 4}},
		Entities: []statefeed.Entity{{ID: 81, Generation: 1, OwnerID: 1, MasterID: 9, Model: "CombatEntity", DuctType: "Updated",
			X: ptr(float32(1.75)), Y: ptr(float32(2.5)), InsideObjID: ptr(0), LastSeen: []*uint32{nil, nil, ptr(uint32(at))},
			Facing: ptr(float32(3)), QueueID: ptr(4), Row: 1, Action: &statefeed.Action{Type: ptr(4)}}}}
	for i := 0; i < 3; i++ {
		f.Players = append(f.Players, observation.Record{Window: w, AtMS: at, Values: map[string]any{"id": i}})
	}
	return f
}

func TestProjectionMemory(t *testing.T) {
	p := newProjector(2, 120, 120, 200)
	first := rows(0)
	got, err := p.apply(t.Context(), first)
	want := statefeed.Frame{AtMS: 100, Window: 0, Entities: []statefeed.Entity{{ID: 81, Generation: 1, OwnerID: 1, MasterID: 9, Model: "CombatEntity", X: ptr(float32(1.75)), Y: ptr(float32(2.5)), LastSeenMS: ptr(int64(100))}}}
	if err != nil || !reflect.DeepEqual(got, want) {
		t.Fatal("whitelist or equal-mask deduplication")
	}
	*first.Entities[0].X = 5
	*got.Entities[0].Y = 6
	*got.Entities[0].LastSeenMS = 700
	want.Entities[0].Remembered = true
	for i := 1; i <= 5; i++ {
		f := rows(i)
		f.Entities[0].X = ptr(float32(1.1))
		f.Entities[0].LastSeen[2] = nil
		switch i {
		case 1:
			f.Entities[0].OwnerID = 2
		case 2:
			f.Entities[0].DuctType = "Deleted"
		case 3:
			f.Entities = nil
		case 4:
			f.Entities[0].Generation = 2
		case 5:
			f.Fog[0].Mask = 0
			f.Entities[0].LastSeen[2] = ptr(uint32(f.AtMS))
		}
		want.Window, want.AtMS = i, f.AtMS
		got, err = p.apply(t.Context(), f)
		if err != nil || !reflect.DeepEqual(got, want) {
			t.Fatalf("hidden change at step %d changed history", i)
		}
	}
	f := rows(6)
	f.Entities[0].Generation = 2
	f.Entities[0].OwnerID = 2
	got, err = p.apply(t.Context(), f)
	if err != nil || len(got.Entities) != 1 || got.Entities[0].Generation != 2 || got.Entities[0].Remembered || got.Entities[0].SeenWindow != 6 || *got.Entities[0].LastSeenMS != 160 {
		t.Fatal("reappearance crossed generation")
	}
}

func TestProjectionIdentityAndCutoff(t *testing.T) {
	for i := 0; i < 6; i++ {
		f := rows(0)
		switch i {
		case 0:
			f.Players = f.Players[:2]
		case 1:
			f.Players[2].Values["id"] = 1
		case 2:
			f.Players[0].Window = 1
		case 3:
			f.Window = 1
		case 4:
			f.Players[0].AtMS++
		case 5:
			f.AtMS++
		}
		if _, err := newProjector(2, 120, 120, 100).apply(t.Context(), f); err != ErrUnavailable {
			t.Fatalf("invalid identity or cutoff %d", i)
		}
	}
}
func TestProjectionRejectsUnprovedValues(t *testing.T) {
	for i := 0; i < 24; i++ {
		f := rows(0)
		e := &f.Entities[0]
		switch i {
		case 0:
			e.DoppleFlag = true
		case 1:
			e.Generation = 0
		case 2:
			e.OwnerID = 0
		case 3:
			e.Model = "BuildingEntity"
		case 4:
			e.InsideObjID = ptr(4)
		case 5:
			e.InsideObjID = nil
		case 6:
			e.DuctType = "Deleted"
		case 7:
			e.LastSeen[2] = ptr(uint32(101))
		case 8:
			e.LastSeen[2] = nil
		case 9:
			e.LastSeen = e.LastSeen[:2]
		case 10:
			e.X = ptr(float32(math.NaN()))
		case 11:
			e.Y = ptr(float32(-0.1))
		case 12:
			e.X = ptr(float32(120))
			f.Fog[0].X = 120
		case 13:
			f.Fog[0].Mask = 2
		case 14:
			f.Fog[0].AtMS--
			f.Fog[1].AtMS--
		case 15:
			f.Fog = nil
		case 16:
			f.Entities = append(f.Entities, *e)
		case 17:
			f.Fog[0].Mask = 2
			f.Fog[1].Mask = 2
		case 18:
			e.LastSeen[1] = e.LastSeen[2]
			e.LastSeen[2] = ptr(uint32(99))
		case 19:
			e.DeletedMS = ptr(f.AtMS)
		case 20:
			e.CreatedMS = ptr(f.AtMS + 1)
		case 21:
			f.Fog = append(f.Fog, f.Fog[0])
			f.Fog[1].Mask = 6
		case 22:
			e.LastSeen = nil
		case 23:
			e.Y = nil
		}
		p := newProjector(2, 120, 120, 100)
		got, err := p.apply(t.Context(), f)
		if len(got.Entities) != 0 || err != nil && err != ErrUnavailable {
			t.Fatalf("unproved value %d", i)
		}
		if (i == 8 || i == 9 || i == 14 || i == 15 || i == 22) && p.ready() {
			t.Fatalf("missing evidence %d accepted", i)
		}
	}
}

func (p *projector) apply(ctx context.Context, f statefeed.Frame) (statefeed.Frame, error) {
	if err := p.observe(ctx, f); err != nil {
		return statefeed.Frame{}, err
	}
	return p.snapshot(), nil
}
