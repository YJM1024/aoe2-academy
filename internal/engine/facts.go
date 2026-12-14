// Package engine derives reports only from observations, never from playback interpolation.
package engine

import (
	"cmp"
	"fmt"
	"slices"
)

// All timestamps use elapsed game milliseconds. Pointers distinguish missing numbers from zero.
type Facts struct {
	ID         string
	Source     string
	CommandEnd int64
	Tracks     map[string]int64
	Gaps       []string
	Clock      []int64
	Frames     []Frame
	Events     []Event
	Transients []Life
}
type Frame struct {
	Window                                         int
	At                                             int64
	Side                                           int
	Age, Population, MaxPopRaw, Civilian, Military *float32
	Food, Wood, Gold, Stone                        *float32
	Sites                                          []Site      `json:",omitempty"`
	CombatEntities                                 map[int]int `json:",omitempty"`
}
type Site struct {
	ID, Master, Row int
	X, Y            *float32
	Task            int
	Work            *float32
}
type Event struct {
	At                         int64
	Source                     string
	Row                        int
	Kind, Tag                  string
	Side, Entity, Object, Tech int
	Units                      []int   `json:",omitempty"`
	ByteOffset, ByteLength     int     `json:",omitempty"`
	BuildingID                 *uint32 `json:",omitempty"`
	X, Y                       *float32
}
type Life struct {
	ID, Side, Row    int
	Created, Deleted int64
}

// Ordered returns a validated view without mutating the caller's slices.
// Ingest can use Validate directly while it has exclusive ownership.
func (x *Facts) Ordered() (*Facts, error) {
	if x == nil {
		return nil, fmt.Errorf("missing facts")
	}
	v := *x
	if !slices.IsSortedFunc(v.Frames, frameOrder) {
		v.Frames = slices.Clone(v.Frames)
	}
	if !slices.IsSortedFunc(v.Events, eventOrder) {
		v.Events = slices.Clone(v.Events)
	}
	if err := v.Validate(); err != nil {
		return nil, err
	}
	return &v, nil
}
func frameOrder(a, b Frame) int { return cmp.Or(cmp.Compare(a.Side, b.Side), cmp.Compare(a.At, b.At)) }
func eventOrder(a, b Event) int { return cmp.Compare(a.At, b.At) }

func (x *Facts) Validate() error {
	if len(x.Clock) == 0 && x.Source != "recording" {
		return fmt.Errorf("empty game clock")
	}
	for i, t := range x.Clock {
		if t < 0 || (i > 0 && t <= x.Clock[i-1]) {
			return fmt.Errorf("invalid clock at window %d", i)
		}
	}
	if !slices.IsSortedFunc(x.Frames, frameOrder) {
		slices.SortFunc(x.Frames, frameOrder)
	}
	for i, f := range x.Frames {
		if f.Side <= 0 || f.Window < 0 || f.Window >= len(x.Clock) || f.At != x.Clock[f.Window] {
			return fmt.Errorf("invalid frame %d", i)
		}
		if i > 0 && x.Frames[i-1].Side == f.Side && x.Frames[i-1].At == f.At {
			return fmt.Errorf("duplicate player observation %d/%d", f.Side, f.At)
		}
	}
	// Preserve source order within a timestamp. Order across tracks does not imply causation.
	if !slices.IsSortedFunc(x.Events, eventOrder) {
		slices.SortStableFunc(x.Events, eventOrder)
	}
	return nil
}
func (f Frame) Ranges() []Site {
	var out []Site
	seen := map[int]bool{}
	for _, s := range f.Sites {
		if s.Master == 87 && (s.Task == 4 || s.Task == 7) && s.Work != nil && !seen[s.ID] {
			seen[s.ID] = true
			out = append(out, s)
		}
	}
	slices.SortFunc(out, func(a, b Site) int { return cmp.Compare(a.ID, b.ID) })
	return out
}
