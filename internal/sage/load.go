package sage

import (
	"fmt"
	"math"

	"github.com/parquet-go/parquet-go"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

func number(v parquet.Value) int {
	if v.IsNull() {
		return -1
	}
	if v.Kind() != parquet.Int32 {
		panic("expected INT32")
	}
	return int(v.Int32())
}
func ms(v parquet.Value) int64 {
	if v.IsNull() {
		return -1
	}
	if v.Kind() != parquet.Int32 {
		panic("expected clock")
	}
	return int64(v.Uint32())
}
func decimal(v parquet.Value) *float32 {
	if v.IsNull() {
		return nil
	}
	if v.Kind() != parquet.Float {
		panic("expected FLOAT")
	}
	x := v.Float()
	if math.IsNaN(float64(x)) || math.IsInf(float64(x), 0) {
		return nil
	}
	return &x
}

func (s *Source) Load() (*engine.Facts, error) {
	x := &engine.Facts{ID: s.Digest, Source: "sage", Tracks: map[string]int64{}, Gaps: []string{
		"无可靠玩家视野，仅供赛后全图复盘。", "保留 maxPop 原值，字段口径未核实，不判定卡人口或失误。",
	}}
	frames := map[[2]int]int{}
	get := func(win, side int) (*engine.Frame, error) {
		if win < 0 || win >= len(x.Clock) {
			return nil, fmt.Errorf("unknown window %d", win)
		}
		key := [2]int{win, side}
		if i, yes := frames[key]; yes {
			return &x.Frames[i], nil
		}
		frames[key] = len(x.Frames)
		x.Frames = append(x.Frames, engine.Frame{Side: side, Window: win, At: x.Clock[win]})
		return &x.Frames[len(x.Frames)-1], nil
	}
	type plan struct {
		name, fields string
		read         func(int, parquet.Row) error
	}
	unknownIssuers := 0
	for _, p := range []plan{
		{"world", "sage:windowId time", func(_ int, r parquet.Row) error {
			if number(r[0]) != len(x.Clock) {
				return fmt.Errorf("nonconsecutive world window")
			}
			x.Clock = append(x.Clock, ms(r[1]))
			return nil
		}},
		{"players", "sage:windowId id currentAge population maxPop civilianPop militaryPop food wood gold stone", func(_ int, r parquet.Row) error {
			win, side := number(r[0]), number(r[1])
			if side <= 0 {
				return nil
			}
			if _, dup := frames[[2]int{win, side}]; dup {
				return fmt.Errorf("duplicate player")
			}
			f, e := get(win, side)
			if e != nil {
				return e
			}
			f.Age = decimal(r[2])
			f.Population = decimal(r[3])
			f.MaxPopRaw = decimal(r[4])
			f.Civilian = decimal(r[5])
			f.Military = decimal(r[6])
			f.Food = decimal(r[7])
			f.Wood = decimal(r[8])
			f.Gold = decimal(r[9])
			f.Stone = decimal(r[10])
			return nil
		}},
		{"events", "worldTime sage:modelType tag subjectPlayerId subjectEntity objectEntity techId worldX worldY", func(i int, r parquet.Row) error {
			ev := engine.Event{At: ms(r[0]), Source: "events", Row: i, Kind: r[1].String(), Side: number(r[3]), Entity: number(r[4]), Object: number(r[5]), Tech: number(r[6]), X: decimal(r[7]), Y: decimal(r[8])}
			if ev.At < 0 {
				return fmt.Errorf("missing event time")
			}
			if !r[2].IsNull() && (ev.Kind == "lifeCycle" || ev.Kind == "techStatus" || ev.Kind == "garrison") {
				ev.Tag = r[2].String()
			}
			x.Events = append(x.Events, ev)
			return nil
		}},
		{"commands", "worldTime sage:modelType issuer location1X location1Y unitIds.list.element", func(i int, r parquet.Row) error {
			side := number(r[2])
			if side <= 0 || side > 8 {
				unknownIssuers++
				side = -1
			}
			ev := engine.Event{At: ms(r[0]), Source: "commands", Row: i, Kind: r[1].String(), Side: side, X: decimal(r[3]), Y: decimal(r[4])}
			if ev.At < 0 {
				return fmt.Errorf("missing command time")
			}
			for _, v := range r[5:] {
				if !v.IsNull() {
					ev.Units = append(ev.Units, number(v))
				}
			}
			x.Events = append(x.Events, ev)
			return nil
		}},
		{"entities", "ownerId doppleFlag sage:modelType sage:ductType sage:windowId id masterId built worldX worldY currentProductionQueueAction.objId currentProductionQueueAction.workDone sage:creationTime sage:deletionTime", func(i int, r parquet.Row) error {
			side := number(r[0])
			if side <= 0 || r[1].IsNull() || r[1].Boolean() {
				return nil
			}
			model, duct := r[2].String(), r[3].String()
			if model == "BuildingEntity" && duct == "Transient" {
				if ms(r[12]) >= 0 && ms(r[13]) >= ms(r[12]) {
					x.Transients = append(x.Transients, engine.Life{ID: number(r[5]), Side: side, Created: ms(r[12]), Deleted: ms(r[13]), Row: i})
				}
				return nil
			}
			if (duct != "Created" && duct != "Updated") || (model != "BuildingEntity" && model != "CombatEntity") {
				return nil
			}
			f, e := get(number(r[4]), side)
			if e != nil {
				return e
			}
			master := number(r[6])
			if model == "CombatEntity" {
				if f.CombatEntities == nil {
					f.CombatEntities = map[int]int{}
				}
				f.CombatEntities[master]++
				return nil
			}
			if r[7].IsNull() || !r[7].Boolean() || number(r[5]) < 0 {
				return nil
			}
			f.Sites = append(f.Sites, engine.Site{ID: number(r[5]), Master: master, Row: i, X: decimal(r[8]), Y: decimal(r[9]), Task: number(r[10]), Work: decimal(r[11])})
			return nil
		}},
	} {
		if s.Files[p.name+".parquet"] == "" {
			x.Gaps = append(x.Gaps, "缺少 "+p.name+" 轨道")
			continue
		}
		n, e := s.scan(p.name, p.fields, p.read)
		if e != nil {
			return nil, e
		}
		x.Tracks[p.name] = n
		if n == 0 {
			x.Gaps = append(x.Gaps, p.name+" 表无记录")
		}
	}
	if unknownIssuers > 0 {
		x.Gaps = append(x.Gaps, fmt.Sprintf("%d 条指令无法确认下令者，保留为未知。", unknownIssuers))
	}
	if err := x.Validate(); err != nil {
		return nil, err
	}
	return x, nil
}
