// Package statefeed projects validated SAGE tables onto independent evidence
// streams. A frame groups rows for storage, without changing their timestamps.
package statefeed

import (
	"sort"

	"github.com/YJM1024/aoe2-academy/internal/observation"
	"github.com/YJM1024/aoe2-academy/internal/playback"
)

type Header struct {
	Digest string             `json:"digest"`
	Report observation.Report `json:"report"`
	Map    playback.Info      `json:"map"`
}

// Window is zero based, or -1 on the optional post-world tail.
// Events and Fog cover (previous world time, AtMS], including pre-roll on
// the first frame. Neither implies simultaneous observation by a player.
type Frame struct {
	AtMS     int64                `json:"at_ms"`
	Window   int                  `json:"window"`
	Entities []Entity             `json:"entities"`
	Players  []observation.Record `json:"players"`
	Events   []Event              `json:"events"`
	Fog      []Fog                `json:"fog"`
}

type Event struct {
	AtMS   int64              `json:"at_ms"`
	Source string             `json:"source"`
	Row    int                `json:"row"`
	Kind   string             `json:"kind"`
	Record observation.Record `json:"record"`
}

type Fog struct {
	AtMS int64  `json:"at_ms"`
	Row  int    `json:"row"`
	X    int    `json:"x"`
	Y    int    `json:"y"`
	Mask uint32 `json:"mask"`
}

type Entity struct {
	ID          int       `json:"id"`
	Generation  int       `json:"generation"`
	Row         int       `json:"row"`
	OwnerID     int       `json:"owner_id"`
	MasterID    int       `json:"master_id"`
	RefMasterID int       `json:"ref_master_id"`
	Model       string    `json:"model"`
	DuctType    string    `json:"duct_type"`
	DoppleFlag  bool      `json:"dopple_flag"`
	CreatedMS   *int64    `json:"created_ms"`
	DeletedMS   *int64    `json:"deleted_ms"`
	X           *float32  `json:"x"`
	Y           *float32  `json:"y"`
	Z           *float32  `json:"z"`
	Facing      *float32  `json:"facing"`
	State       *int      `json:"state"`
	InsideObjID *int      `json:"inside_obj_id"`
	Built       *bool     `json:"built"`
	QueueID     *int      `json:"queue_id"`
	WorkDone    *float32  `json:"work_done"`
	HeldType    *int      `json:"held_type"`
	HeldAmount  *float32  `json:"held_amount"`
	Action      *Action   `json:"action"`
	LastSeen    []*uint32 `json:"last_seen"`
	LastSeenMS  *int64    `json:"last_seen_ms,omitempty"`
	SeenWindow  int       `json:"seen_window"`
	Remembered  bool      `json:"remembered,omitempty"`
}

// Action timestamps are raw float32 values with unverified time units.
type Action struct {
	Model       string   `json:"model"`
	Type        *int     `json:"type"`
	State       *int     `json:"state"`
	StartTime   *float32 `json:"start_time"`
	StopTime    *float32 `json:"stop_time"`
	Interrupted *bool    `json:"interrupted"`
	TargetID    *int     `json:"target_id"`
	TargetX     *float32 `json:"target_x"`
	TargetY     *float32 `json:"target_y"`
	TargetZ     *float32 `json:"target_z"`
	Timer       *float32 `json:"timer"`
}

// Slice takes inclusive millisecond endpoints, matching reader cutoffs.
// The public CLI converts its exclusive upper bound before calling the reader.
func Slice(events []Event, from, to int64) []Event {
	if from > to {
		return nil
	}
	lo := sort.Search(len(events), func(i int) bool { return events[i].AtMS >= from })
	hi := sort.Search(len(events), func(i int) bool { return events[i].AtMS > to })
	return events[lo:hi:hi]
}
