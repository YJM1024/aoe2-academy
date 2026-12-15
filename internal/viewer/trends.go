package viewer

import (
	"encoding/json"
	"errors"
	"sync"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

type trendIndex struct {
	match, source string
	encode        func() ([]byte, error)
}
type trendRow struct {
	AtMS    int64     `json:"atMs"`
	Gap     bool      `json:"gap,omitempty"`
	Players []reading `json:"players"`
}
type trendPage struct {
	Match  string     `json:"match"`
	Source string     `json:"source"`
	Rows   []trendRow `json:"rows"`
}

func playerReading(f engine.Frame) reading {
	return reading{MaxPopRaw: f.MaxPopRaw, ID: f.Side, Age: f.Age, Pop: f.Population, Eco: f.Civilian, Army: f.Military, Food: f.Food, Wood: f.Wood, Gold: f.Gold, Stone: f.Stone}
}

// No sampling by importance: an empty observation must break the plotted
// line. Preserve zero and missing fields separately, as in /api/frame.
func trendReader(x *engine.Facts) *trendIndex {
	if x == nil || x.Source != "sage" || len(x.Clock) == 0 || len(x.Frames) == 0 {
		return nil
	}
	return &trendIndex{x.ID, x.Source, sync.OnceValues(func() ([]byte, error) {
		ordered, err := x.Ordered()
		if err != nil {
			return nil, err
		}
		rows := make([]trendRow, len(ordered.Clock))
		limit := engine.ObservationGapMS(ordered.Clock)
		for i, t := range ordered.Clock {
			rows[i] = trendRow{AtMS: t, Gap: i > 0 && t-ordered.Clock[i-1] > limit, Players: []reading{}}
		}
		for _, f := range ordered.Frames {
			rows[f.Window].Players = append(rows[f.Window].Players, playerReading(f))
		}
		return json.Marshal(trendPage{x.ID, x.Source, rows})
	})}
}

func demoTrends(m match, at func(int64) (frame, error)) *trendIndex {
	return &trendIndex{m.ID, m.Source, sync.OnceValues(func() ([]byte, error) {
		if m.Source != "demo" {
			return nil, errors.New("scripted data only")
		}
		rows := []trendRow{}
		for ms := m.FirstMS; ms <= m.LastMS; ms += 1000 {
			f, err := at(ms)
			if err != nil {
				return nil, err
			}
			rows = append(rows, trendRow{AtMS: ms, Players: f.Players})
		}
		return json.Marshal(trendPage{m.ID, m.Source, rows})
	})}
}
