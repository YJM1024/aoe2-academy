package ingest

import (
	"fmt"
	"os"
	"sort"

	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/recording"
)

const Version = "sage-de-4"
const LegacyVersion = "sage-de-3"

func (s *Source) Decode() (*engine.Facts, *recording.Report, error) {
	if s.Format == "sage" {
		x, err := s.Load()
		return x, nil, err
	}
	f, e := os.Open(s.Files["match.aoe2record"])
	if e != nil {
		return nil, nil, e
	}
	defer f.Close()
	rec, e := recording.Parse(f)
	if e != nil {
		return nil, nil, e
	}
	x := &engine.Facts{ID: s.Digest, Source: s.Format, Tracks: map[string]int64{"commands": int64(len(rec.Timeline))},
		Gaps: []string{"仅解析指令与时钟前缀，未重演；无队列状态、经济、行动结果、玩家视野。"}}
	counts := map[string]int{}
	for _, g := range rec.Gaps {
		counts[g.Reason]++
	}
	var labels []string
	for reason, n := range counts {
		labels = append(labels, fmt.Sprintf("%s (%d)", reason, n))
	}
	sort.Strings(labels)
	x.Gaps = append(x.Gaps, labels...)
	for i, v := range rec.Timeline {
		ev := engine.Event{Source: "commands", Kind: v.Kind, Row: i + 1, Side: int(v.Slot), At: int64(v.TimeMS)}
		ev.ByteOffset, ev.ByteLength, ev.BuildingID = v.Offset, v.Length, v.BuildingID
		if v.TechID != nil {
			ev.Tech = int(*v.TechID)
		}
		if ev.Side <= 0 || ev.Side > 8 {
			ev.Side = -1
		}
		if v.Position != nil {
			ev.X = &v.Position[0]
			ev.Y = &v.Position[1]
		}
		x.Events = append(x.Events, ev)
	}
	x.CommandEnd = int64(rec.ClockMS)
	return x, &rec, nil
}
