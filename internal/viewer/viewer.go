// Package viewer serves one immutable, spectator-only match at a time.
package viewer

import (
	"errors"
	"fmt"
	"math"
	"path/filepath"
	"strings"

	"github.com/YJM1024/aoe2-academy/internal/academy"
	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/playback"
)

type match struct {
	ID       string           `json:"id"`
	Title    string           `json:"title"`
	Subtitle string           `json:"subtitle"`
	Source   string           `json:"source"`
	FirstMS  int64            `json:"firstMs"`
	LastMS   int64            `json:"lastMs"`
	Initial  *terrain         `json:"initialTerrain,omitempty"`
	Map      *terrain         `json:"map"`
	Players  []player         `json:"players"`
	Events   []event          `json:"events"`
	Limits   []string         `json:"limits"`
	Layers   map[string]int   `json:"layers,omitempty"`
	Reviews  []engine.Finding `json:"reviews,omitempty"`
	Unlinked int              `json:"unlinked"`
}
type terrain struct {
	Width     int      `json:"width"`
	Height    int      `json:"height"`
	Terrain   []uint16 `json:"terrain"`
	Elevation []uint16 `json:"elevation"`
}
type player struct {
	ID   int    `json:"id"`
	Name string `json:"name"`
}
type event struct {
	Report   bool     `json:"report"`
	ID       string   `json:"id"`
	AtMS     int64    `json:"atMs"`
	EndMS    int64    `json:"endMs"`
	Side     int      `json:"side"`
	Kind     string   `json:"kind"`
	Title    string   `json:"title"`
	Note     string   `json:"note"`
	Priority int      `json:"priority"`
	X        *float32 `json:"x,omitempty"`
	Y        *float32 `json:"y,omitempty"`
	OrderX   *float32 `json:"orderX,omitempty"`
	OrderY   *float32 `json:"orderY,omitempty"`
}
type frame struct {
	AtMS     int64             `json:"atMs"`
	Entities []playback.Entity `json:"entities"`
	Players  []reading         `json:"players"`
}
type reading struct {
	MaxPopRaw *float32 `json:"maxPopRaw,omitempty"`
	ID        int      `json:"id"`
	Age       *float32 `json:"age,omitempty"`
	Pop       *float32 `json:"pop,omitempty"`
	Eco       *float32 `json:"eco,omitempty"`
	Army      *float32 `json:"army,omitempty"`
	Food      *float32 `json:"food,omitempty"`
	Wood      *float32 `json:"wood,omitempty"`
	Gold      *float32 `json:"gold,omitempty"`
	Stone     *float32 `json:"stone,omitempty"`
}

type review struct {
	proof      *proofIndex
	production *productionIndex
	trends     *trendIndex
	match      match
	metrics    []engine.MetricDomain
	at         func(int64) (frame, error)
	features   map[string]eventFeatures
	queue      *queueIndex
}

type eventFeatures struct {
	Definitions []engine.FeatureDefinition
	Points      []engine.PointFeatures
}

// Register every visible event, including patterns and demo events without
// report evidence. Only the original candidate ID can select a point.
func indexFeatures(events []event, set engine.FeatureSet) map[string]eventFeatures {
	index := make(map[string]eventFeatures, len(events))
	for _, e := range events {
		index[e.ID] = eventFeatures{[]engine.FeatureDefinition{}, []engine.PointFeatures{}}
	}
	for _, p := range set.Points {
		if _, ok := index[p.PointID]; ok {
			index[p.PointID] = eventFeatures{set.Definitions, []engine.PointFeatures{p}}
		}
	}
	return index
}

func load(source, store string) (*review, error) {
	if source == "" {
		return demo(), nil
	}
	if strings.EqualFold(filepath.Ext(source), ".aoeobs") {
		return loadArchive(source)
	}
	db, err := academy.Open(store)
	if err != nil {
		return nil, err
	}
	defer db.Close()
	imported, err := db.Import(source)
	if err != nil {
		return nil, err
	}
	x, err := db.Facts(imported.ID)
	if err != nil {
		return nil, err
	}
	study, err := db.Study(imported.ID, 10000, true)
	if err != nil {
		return nil, err
	}
	r := imported.Report
	if study.Tactics.View != "spectator" || r.Summary.View != "spectator" || study.Features.View != "spectator" || study.Features.Match != x.ID {
		return nil, errors.New("expected spectator study")
	}
	m := match{ID: x.ID, Title: "指令时间线", Subtitle: "DE 录像 · 仅含已解析的指令", Source: "commands",
		FirstMS: r.Summary.Start, LastMS: r.Summary.End, Players: []player{}, Limits: study.Tactics.Limits}
	for _, p := range r.Summary.Players {
		m.Players = append(m.Players, player{p.Side, fmt.Sprintf("玩家 %d", p.Side)})
	}
	var timeline *playback.Timeline
	if x.Source == "sage" {
		// Read the archived copy identified by the import, never a mutable
		// external path that could already point to a different game.
		timeline, err = playback.Open(filepath.Join(store, "sources", x.ID))
		if err != nil {
			return nil, err
		}
		info := timeline.Info()
		m.Title, m.Subtitle, m.Source = "全图观测回放", fmt.Sprintf("SAGE · %d 个观测时刻", info.Frames), "sage"
		m.FirstMS, m.LastMS = info.FirstMS, info.LastMS
		m.Map = &terrain{info.Width, info.Height, info.Terrain, info.Elevation}
		m.Limits = append(m.Limits, "帧取请求时刻及之前最近的一次全图观测。事件在帧之间也可能发生。")
	} else {
		// Keep the initial terrain separate from the stateful playback capability.
		if t, e := db.InitialTerrain(x.ID); e == nil && t != nil {
			m.Initial = &terrain{t.Width, t.Height, t.Terrain, t.Elevation}
			m.Subtitle = "DE 录像 · 开局地形与指令"
			m.Limits = append(m.Limits, "仅显示开局地形和高度。地图不随时间更新，落点仅表示下令目标，不能证明执行、单位位置或到达。")
		} else {
			m.Limits = append(m.Limits, "未取得可验证的开局地形。坐标仅表示指令目标，无法确认单位位置或到达结果。")
		}
	}
	m.Events = collectEvents(x, r, study, m.Map)
	m.Layers, m.Unlinked = study.Tactics.Counts, study.Tactics.UnlinkedActions
	for _, n := range study.Tactics.Findings {
		if n.Layer == "L7" || n.Layer == "L6" {
			n.Inputs = nil // lower-level evidence stays in the study projection
			if rest, ok := strings.CutPrefix(n.Text, "本段优先复查 "); ok {
				kind, detail, _ := strings.Cut(rest, "，")
				if label, found := titles[kind]; found {
					n.Text = "本段优先复查 " + label + "，" + detail
				}
			}
			m.Reviews = append(m.Reviews, n)
		}
	}
	queue, err := engine.BuildReviewQueue(x, r, study.Behaviors, study.Tactics)
	if err != nil {
		return nil, fmt.Errorf("cannot verify review queue: %w", err)
	}
	return &review{
		match: m, metrics: engine.Metrics(x, r), at: snapshots(timeline, x.Frames),
		features: indexFeatures(m.Events, study.Features), queue: indexQueue(queue),
		proof: indexProof(x, r), production: indexProduction(x, study.Behaviors), trends: trendReader(x),
	}, nil
}

func snapshots(t *playback.Timeline, frames []engine.Frame) func(int64) (frame, error) {
	players := make(map[int64][]reading)
	for _, f := range frames {
		players[f.At] = append(players[f.At], playerReading(f))
	}
	return func(ms int64) (frame, error) {
		if t != nil {
			if f, ok := t.At(ms); ok {
				return frame{f.AtMS, f.Entities, append([]reading{}, players[f.AtMS]...)}, nil
			}
		}
		return frame{ms, []playback.Entity{}, []reading{}}, nil
	}
}

var titles = map[string]string{
	"wood_low": "低木材库存", "maxpop_zero": "人口字段为零", "military_drop": "军事人口下降",
	"dual_range": "双靶场同时生产", "tower_observed": "首次观测到瞭望塔", "cancel_build": "施工取消",
	"garrison": "驻扎与离开", "build_order": "建造指令", "research_order": "研究指令",
	"unclassified": "待分类指令", "parallel_production": "多处生产任务", "parallel_progress": "多处生产进度上升",
	"task_reset": "生产进度变化", "synchronized_garrison": "多单位相近时刻驻扎",
	"repeat_build": "连续建造指令", "repeat_queue": "连续排队指令", "repeat_trade": "连续交易指令",
	"repeat_research": "连续研究指令", "repeat_rally": "连续设置集结点",
}

// Match a point only to an observation explicitly cited at its start.
// In particular, never substitute an earlier or later unit position.
func collectEvents(x *engine.Facts, r *engine.Report, s *academy.Study, grid *terrain) []event {
	refs := make(map[string][]engine.Ref)
	for _, c := range r.Candidates {
		refs["point/"+c.ID] = c.Evidence
	}
	for _, p := range s.Behaviors.Patterns {
		refs["pattern/"+p.ID] = p.Evidence
	}
	type xy struct{ x, y *float32 }
	coords := make(map[engine.Ref]xy)
	for _, f := range x.Frames {
		for _, site := range f.Sites {
			coords[engine.Ref{Source: "entities", Row: site.Row, At: f.At}] = xy{site.X, site.Y}
		}
	}
	orders := make(map[int]*engine.Event)
	for i := range x.Events {
		e := &x.Events[i]
		if grid != nil {
			coords[engine.Ref{Source: e.Source, Row: e.Row, At: e.At}] = xy{e.X, e.Y}
		} else if e.Source == "commands" && e.Row > 0 {
			if _, duplicate := orders[e.Row]; duplicate {
				orders[e.Row] = nil // An ambiguous source row cannot locate an order.
			} else {
				orders[e.Row] = e
			}
		}
	}
	events := []event{}
	for _, n := range s.Tactics.Findings {
		if n.Layer != "L3" || (n.Status != "candidate" && n.Kind != "unclassified") {
			continue
		}
		e := event{Report: strings.HasPrefix(n.ID, "point/"), ID: strings.TrimPrefix(n.ID, "point/"), AtMS: n.Start, EndMS: n.End, Side: n.Side, Kind: n.Kind,
			Title: titles[n.Kind], Note: n.Text, Priority: n.Priority}
		if e.Title == "" {
			e.Title = n.Kind
		}
		key := n.ID
		if len(n.Inputs) == 1 && strings.HasPrefix(n.Inputs[0], "pattern/") {
			key = n.Inputs[0]
		}
		if evidence := refs[key]; grid == nil && len(evidence) == 1 && evidence[0].Source == "commands" {
			ref := evidence[0]
			if order := orders[ref.Row]; order != nil && order.At == ref.At && ref.At == n.Start {
				e.addOrder(order)
			}
		}
		if grid != nil && n.Kind != "unclassified" {
			for _, ref := range refs[key] {
				p := coords[ref]
				if ref.At == n.Start && p.x != nil && p.y != nil &&
					*p.x >= 0 && *p.x < float32(grid.Width) && *p.y >= 0 && *p.y < float32(grid.Height) {
					e.X, e.Y = p.x, p.y
					break
				}
			}
		}
		events = append(events, e)
	}
	return events
}

func (e *event) addOrder(order *engine.Event) {
	if e.Side != order.Side || order.Side < 1 || order.Side > 8 {
		e.Side = -1
	}
	if order.Kind == "build" && order.BuildingID != nil {
		e.Title += fmt.Sprintf(" · 建筑类型 %d", *order.BuildingID)
	} else if order.Kind == "research" {
		e.Title += fmt.Sprintf(" · 科技 %d", order.Tech)
	}
	e.Note += fmt.Sprintf(" 可回查指令第 %d 行。", order.Row)
	valid := func(v *float32) bool { return v != nil && *v >= 0 && *v <= math.MaxFloat32 }
	if valid(order.X) && valid(order.Y) {
		e.OrderX, e.OrderY = order.X, order.Y
	}
}
