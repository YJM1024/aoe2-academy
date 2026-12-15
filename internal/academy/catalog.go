package academy

import (
	"cmp"
	"errors"
	"fmt"
	"io"
	"slices"
	"strconv"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

type CatalogQuery struct {
	Mode, Type, Series, Map, Build, Player, Band, Civ string
	Match, Metric                                     string
	Side                                              int
}

type CatalogResult struct {
	Version, Mode, View, Rules, MetadataSHA256 string
	StudyVersion                               string `json:",omitempty"`
	Count                                      int
	Matches                                    []CatalogMatch
	Reference                                  *CatalogReference `json:",omitempty"`
	Limits                                     []string
}

// Ref and Game identify the supplied evidence and its canonical game. Match
// is the import digest and identifies one particular set of source files.
type CatalogInfo struct {
	Match, Ref, Game, Type, Series, Format, Ruleset, Map, Build string
	Round                                                       int `json:",omitempty"`
}

type CatalogMatch struct {
	CatalogInfo
	Source, Parser         string
	HeaderBuild, HeaderMap bool
	StartMS, EndMS         int64
	Seats                  []CatalogSeat
	PreviousMap            string `json:",omitempty"`
	Comparison             string `json:",omitempty"`
}

type CatalogSeat struct {
	Side              int
	Player, Band, Civ string
	Signals           []CatalogSignal `json:",omitempty"`
	PreviousSide      int             `json:",omitempty"`
	PreviousCiv       string          `json:",omitempty"`
	Changes           []CatalogChange `json:",omitempty"`
	metric            *engine.MetricValue
}

func (q CatalogQuery) validate(withSheet bool) error {
	hasSeat := q.Player != "" || q.Civ != "" || q.Band != ""
	hasFilter := hasSeat || q.Map != "" || q.Type != "" || q.Build != ""
	if q.Mode != "peers" && (q.Match != "" || q.Metric != "" || q.Side != 0) {
		return errors.New("只有 peers 支持 -match、-side 和 -metric")
	}
	switch q.Mode {
	case "search":
		if (q.Type != "" && !catalogType(q.Type)) || (q.Player != "" && !catalogPlayer.MatchString(q.Player)) ||
			(q.Build != "" && !catalogNumber(q.Build, 32)) || !catalogMap(q.Map) || !catalogTokens(q.Series, q.Civ, q.Band) {
			return errors.New("检索条件无效")
		}
		if !withSheet && (hasSeat || q.Series != "" || q.Type != "") {
			return errors.New("赛事、天梯和选手资料需要 -metadata")
		}
	case "series":
		if !withSheet || hasFilter || q.Series == "" || !catalogTokens(q.Series) {
			return errors.New("系列赛对照只接受 -metadata 和 -series")
		}
	case "peers":
		if !withSheet || q.Series != "" || hasFilter || !catalogID.MatchString(q.Match) || q.Side < 1 || q.Side > 8 || !slices.Contains(catalogMetrics, q.Metric) {
			return errors.New("同水平对照需要 -metadata、-match、-side 和支持的 -metric，不接受其他筛选")
		}
	default:
		return errors.New("比赛查询模式应为 search、series 或 peers")
	}
	return nil
}

func (q CatalogQuery) accepts(m CatalogMatch) bool {
	if (q.Type != "" && m.Type != q.Type) || (q.Series != "" && m.Series != q.Series) ||
		(q.Map != "" && m.Map != q.Map) || (q.Build != "" && m.Build != q.Build) {
		return false
	}
	if q.Player == "" && q.Band == "" && q.Civ == "" {
		return true
	}
	return slices.ContainsFunc(m.Seats, func(s CatalogSeat) bool {
		return (q.Player == "" || q.Player == s.Player) && (q.Civ == "" || q.Civ == s.Civ) && (q.Band == "" || q.Band == s.Band)
	})
}

// Catalog reads only this store. Metadata is an optional, transient scope and
// is never merged into facts, cached reports, or subsequent queries.
func (s *Service) Catalog(q CatalogQuery, metadata io.Reader) (*CatalogResult, error) {
	if q.Mode == "" {
		q.Mode = "search"
	}
	if err := q.validate(metadata != nil); err != nil {
		return nil, err
	}
	out := &CatalogResult{Version: "catalog/1", Mode: q.Mode, View: "spectator", Rules: engine.Rules,
		Matches: []CatalogMatch{}, Limits: []string{"仅查本机资料。空字段表示未知。时钟末端不保证覆盖终局。"}}
	var scope []CatalogMatch
	if metadata != nil {
		var err error
		scope, out.MetadataSHA256, err = readCatalog(metadata)
		if err != nil {
			return nil, err
		}
		out.Limits = append(out.Limits, "仅含清单列出的比赛与席位。场次、身份、分段及未由录像头核实的资料由清单提供。")
	} else {
		matches, err := s.List()
		if err != nil {
			return nil, errors.New("无法读取比赛列表")
		}
		for _, m := range matches {
			scope = append(scope, CatalogMatch{CatalogInfo: CatalogInfo{Match: m.ID}, Seats: []CatalogSeat{}})
		}
	}
	selected := []CatalogMatch{}
	for i := range scope {
		m := &scope[i]
		if err := s.catalogLoad(m, q); err != nil {
			return nil, fmt.Errorf("第 %d 场校验失败，%w", i+1, err)
		}
		if q.accepts(*m) {
			selected = append(selected, *m)
		}
	}
	switch q.Mode {
	case "peers":
		return catalogPeers(out, selected, q)
	case "series":
		out.StudyVersion = engine.StudyVersion
		catalogSeries(selected)
		out.Limits = append(out.Limits, "只比较相邻局同一选手的候选与模式命中。次数受时长与缺测影响，未命中不证明没有实施，也无法确认调整意图。")
	}
	out.Matches, out.Count = selected, len(selected)
	return out, nil
}

// Load a single revision at a time. Never expose arbitrary source fields,
// notes, gaps or decoder errors from the underlying private data.
func (s *Service) catalogLoad(m *CatalogMatch, q CatalogQuery) error {
	invalid := errors.New("本地比赛、事实或报告无效或缺失")
	if !catalogID.MatchString(m.Match) {
		return invalid
	}
	k, err := s.resolve(m.Match)
	if err != nil {
		return invalid
	}
	x, err := s.facts(k)
	if err != nil || (x.Source != "recording" && x.Source != "sage") || x.Validate() != nil {
		return invalid
	}
	m.Source, m.Parser = x.Source, k.Parser
	var slots [9]bool
	for _, f := range x.Frames {
		if f.Side >= 1 && f.Side <= 8 {
			slots[f.Side] = true
		}
	}
	for _, e := range x.Events {
		if e.Source == "commands" && e.Side >= 1 && e.Side <= 8 {
			slots[e.Side] = true
		}
	}
	var size int
	if m.Format != "" {
		size = int(m.Format[0]-'0') * 2
	}
	if m.Source == "recording" {
		var header struct {
			Build   uint32 `json:"build"`
			Map     uint32 `json:"rms_map_id"`
			Players int    `json:"player_count"`
		}
		if s.repo.Recording(k, &header) != nil || header.Build == 0 || header.Players < 1 || header.Players > 8 {
			return invalid
		}
		build := strconv.FormatUint(uint64(header.Build), 10)
		if (size != 0 && header.Players != size) || (m.Build != "" && m.Build != build) {
			return errors.New("清单与录像头的构建或人数冲突")
		}
		m.Build, m.HeaderBuild = build, true
		if header.Map > 0 && header.Map != ^uint32(0) {
			key := fmt.Sprintf("rms-%d", header.Map)
			if m.Map != "" && m.Map != key {
				return errors.New("清单与录像头的地图编号冲突")
			}
			m.Map, m.HeaderMap = key, true
		}
	}
	count := 0
	for side, ok := range slots {
		if ok {
			count++
			if m.Ref == "" {
				m.Seats = append(m.Seats, CatalogSeat{Side: side})
			}
		}
	}
	if size > 0 && count > size {
		return errors.New("清单赛制容纳不了观测到的席位")
	}
	for _, seat := range m.Seats {
		if !slots[seat.Side] {
			return errors.New("清单席位缺少玩家观测或已归属指令")
		}
	}
	slices.SortFunc(m.Seats, func(a, b CatalogSeat) int { return cmp.Compare(a.Side, b.Side) })
	if !q.accepts(*m) {
		return nil
	}
	r, err := s.report(k)
	if err != nil {
		return invalid
	}
	if _, err = engine.Verify(x, r); err != nil {
		return invalid
	}
	m.StartMS, m.EndMS = r.Summary.Start, r.Summary.End
	switch q.Mode {
	case "series":
		return catalogSignals(m, x, r)
	case "peers":
		for _, domain := range engine.Metrics(x, r) {
			for _, v := range domain.Values {
				if v.Key == q.Metric && v.Side > 0 && v.Value != nil && v.Denominator > 0 {
					for i := range m.Seats {
						if m.Seats[i].Side == v.Side {
							m.Seats[i].metric = &v
						}
					}
				}
			}
		}
	}
	return nil
}
