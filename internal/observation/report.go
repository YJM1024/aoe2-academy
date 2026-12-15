// Package observation describes source evidence. It never extrapolates between
// samples or treats orders, visibility masks or action targets as world state.
package observation

import (
	"fmt"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

// Report's JSON is a compact inventory. Raw rows remain in the immutable
// source. Facts is the legacy analysis projection, not a replay track.
type Report struct {
	Format     string           `json:"format"`
	Build      uint32           `json:"build,omitempty"`
	SaveCode   uint32           `json:"saveCode,omitempty"`
	Rules      string           `json:"rules,omitempty"`
	Mode       string           `json:"mode,omitempty"`
	Mod        string           `json:"mod,omitempty"`
	Platform   string           `json:"platform,omitempty"`
	Tracks     map[string]Track `json:"tracks"`
	Gaps       []Gap            `json:"gaps"`
	Facts      *engine.Facts    `json:"-"`
	PlayerRows map[[2]int]int   `json:"-"`
}

// FirstMS and LastMS are discrete hits, not a continuous interval. A static
// table or missing time uses -1. Intervals ignore multiple rows at one instant.
type Track struct {
	Source        string    `json:"source"`
	Precision     string    `json:"precision"`
	Samples       int64     `json:"samples"`
	FirstMS       int64     `json:"firstMs"`
	LastMS        int64     `json:"lastMs"`
	MinIntervalMS int64     `json:"minIntervalMs"`
	MaxIntervalMS int64     `json:"maxIntervalMs"`
	Segments      []Segment `json:"segments"`
}

type Segment struct {
	FirstMS int64 `json:"firstMs"`
	LastMS  int64 `json:"lastMs"`
	Samples int64 `json:"samples"`
}

// Gap identifies affected samples, or the two observed boundaries surrounding
// a break. Window is zero-based, -1 if unavailable. Row is one-based or 0.
type Gap struct {
	Track   string `json:"track"`
	Reason  string `json:"reason"`
	FirstMS int64  `json:"firstMs"`
	LastMS  int64  `json:"lastMs"`
	Window  int    `json:"window"`
	Row     int    `json:"row"`
}

// Issue is safe to display. Producers use schema constants and bounded
// numeric locations only, never upstream exceptions, filenames or row text.
type Issue struct {
	Table     string `json:"table"`
	Column    string `json:"column"`
	Reason    string `json:"reason"`
	Row       int    `json:"row"`
	Window    int    `json:"window"`
	EndWindow int    `json:"endWindow"`
	FirstMS   int64  `json:"firstMs"`
	LastMS    int64  `json:"lastMs"`
}

func (i *Issue) Error() string {
	where := i.Table
	if i.Column != "" {
		where += "." + i.Column
	}
	if i.Row > 0 {
		where += fmt.Sprintf(" row %d", i.Row)
	}
	switch {
	case i.Window < 0:
		where += " (window unknown)"
	case i.EndWindow > i.Window:
		where += fmt.Sprintf(" windows %d..%d", i.Window, i.EndWindow)
	default:
		where += fmt.Sprintf(" window %d", i.Window)
	}
	if i.FirstMS >= 0 {
		where += fmt.Sprintf(" [%d..%d ms]", i.FirstMS, i.LastMS)
	}
	return where + ": " + i.Reason
}

// Record's source, row and order are table-local. Two tables with the same
// timestamp do not establish cross-table causality. Values uses original
// column names so command coordinates cannot be mistaken for observations.
type Record struct {
	Manifest string         `json:"manifest,omitempty"`
	Source   string         `json:"source"`
	Row      int            `json:"row"`
	Window   int            `json:"window"`
	AtMS     int64          `json:"atMs"`
	Order    int            `json:"order"`
	Objects  []Reference    `json:"objects,omitempty"`
	Values   map[string]any `json:"values"`
}

// Generation is counted locally from one. Zero means the reference cannot
// be assigned to a unique observed incarnation at this instant.
type Reference struct {
	Field      string `json:"field"`
	ID         int    `json:"id"`
	Generation int    `json:"generation"`
}

// Add appends one point in verified source order. Breaks separate evidence
// without discarding the actual elapsed interval between the bounding hits.
func (t *Track) Add(at int64, split bool) {
	t.AddSamples(at, 1, split)
}

// AddSamples records all rows at the same instant as a single clock hit.
func (t *Track) AddSamples(at, count int64, split bool) {
	if t.Samples == 0 {
		t.FirstMS = at
		split = true
	} else if step := at - t.LastMS; step > 0 {
		if t.MinIntervalMS == 0 || step < t.MinIntervalMS {
			t.MinIntervalMS = step
		}
		t.MaxIntervalMS = max(t.MaxIntervalMS, step)
	}
	if split {
		t.Segments = append(t.Segments, Segment{FirstMS: at})
	}
	seg := &t.Segments[len(t.Segments)-1]
	seg.LastMS = at
	seg.Samples += count
	t.LastMS = at
	t.Samples += count
}
