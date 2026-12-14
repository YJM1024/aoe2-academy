// Package prep checks a self-contained rehearsal. It has no access to recorded
// matches, identities or ratings. The caller owns the history and the rules.
package prep

import (
	"errors"
	"fmt"
	"slices"
	"strings"
	"unicode"
)

// Plan describes a simple first-to-majority series. Both sides draw from the
// same pool with global bans. Across games civilization reuse is per team.
type Plan struct {
	Size         int      `json:"size"`
	BestOf       int      `json:"bestOf"`
	Maps         []string `json:"maps"`
	Civs         []string `json:"civs"`
	BannedMaps   []string `json:"bannedMaps"`
	BannedCivs   []string `json:"bannedCivs"`
	NoRepeatMaps bool     `json:"noRepeatMaps"`
	NoRepeatCivs bool     `json:"noRepeatCivs"`
	AllowMirror  bool     `json:"allowMirror"`
	Games        []Game   `json:"games"`
}

// Game is either a settled game ("us"/"them"), or the one editable draft
// (empty Winner). Observation is an explicit rehearsal signal for this game.
type Game struct {
	Map         string `json:"map"`
	Us          []Seat `json:"us"`
	Them        []Seat `json:"them"`
	Strategy    string `json:"strategy"`
	Observation string `json:"observation"`
	Winner      string `json:"winner"`
}

// Seat uses a unique participant label within this game. Spend reserves part
// of that player's own budget in abstract points for one active branch.
type Seat struct {
	Name   string `json:"name"`
	Civ    string `json:"civ"`
	Role   string `json:"role"`
	Budget int    `json:"budget"`
	Spend  int    `json:"spend"`
}

// Result lists unconsumed choices. Next is the submitted draft if present,
// otherwise a legal, uncommitted example for the next game. It is nil at
// series end. Changes compares Next with the last settled game.
type Result struct {
	UsWins        int      `json:"usWins"`
	ThemWins      int      `json:"themWins"`
	Finished      bool     `json:"finished"`
	Winner        string   `json:"winner"`
	Next          *Game    `json:"next"`
	AvailableMaps []string `json:"availableMaps"`
	AvailableUs   []string `json:"availableUs"`
	AvailableThem []string `json:"availableThem"`
	Goal          string   `json:"goal"`
	Branch        string   `json:"branch"`
	Stop          string   `json:"stop"`
	Cards         []Card   `json:"cards"`
	Changes       []string `json:"changes"`
	Warnings      []string `json:"warnings"`
}

type Card struct {
	Name      string `json:"name"`
	Role      string `json:"role"`
	Action    string `json:"action"`
	Remaining int    `json:"remaining"`
}

// Default creates an independent, fictional example. An unsupported size
// stays invalid so Evaluate can report the caller's error.
func Default(size int) Plan {
	p := Plan{
		Size: size, BestOf: 3, NoRepeatMaps: true, NoRepeatCivs: true, AllowMirror: true,
		Maps: []string{"阿拉伯", "竞技场", "四湖", "黑森林", "游牧", "黄金坑", "海岛", "山岭"},
		Civs: []string{
			"法兰克", "不列颠", "玛雅", "意大利", "条顿", "蒙古", "日本", "葡萄牙",
			"立陶宛", "埃塞俄比亚", "拜占庭", "西班牙", "中国", "凯尔特", "高丽", "波斯",
			"维京", "匈奴", "阿兹特克", "哥特", "萨拉森", "柏柏尔", "马扎尔", "斯拉夫",
			"越南", "高棉", "马来", "缅甸", "马里", "印加", "土耳其", "库曼",
		},
		BannedMaps: []string{}, BannedCivs: []string{},
	}
	if size < 1 || size > 4 {
		return p
	}
	game := Game{Map: p.Maps[0], Strategy: "control", Observation: "unknown"}
	for i, role := range []string{"lead", "support", "scout", "eco"}[:size] {
		game.Us = append(game.Us, Seat{fmt.Sprintf("我方%d", i+1), p.Civs[i], role, 100, 60})
		game.Them = append(game.Them, Seat{fmt.Sprintf("对方%d", i+1), p.Civs[i+size], role, 100, 60})
	}
	p.Games = []Game{game}
	return p
}

func validName(name string) bool {
	return name != "" && strings.TrimSpace(name) == name && strings.IndexFunc(name, unicode.IsControl) < 0
}

func pool(label string, choices, bans []string) ([]string, error) {
	allowed := make(map[string]bool, len(choices))
	for _, name := range choices {
		if !validName(name) || allowed[name] {
			return nil, fmt.Errorf("%s池中名称无效或重复 %q", label, name)
		}
		allowed[name] = true
	}
	for _, name := range bans {
		if !allowed[name] {
			return nil, fmt.Errorf("禁用%s %q 不在池内或已禁用", label, name)
		}
		delete(allowed, name)
	}
	remaining := make([]string, 0, len(allowed))
	for _, name := range choices {
		if allowed[name] {
			remaining = append(remaining, name)
		}
	}
	return remaining, nil
}

// Evaluate replays only the settled prefix. It never mutates p or shares any
// writable storage with its result.
func Evaluate(p Plan) (Result, error) {
	if p.Size < 1 || p.Size > 4 {
		return Result{}, errors.New("每队需有 1 至 4 人")
	}
	if !slices.Contains([]int{1, 3, 5, 7}, p.BestOf) {
		return Result{}, errors.New("局制须为 BO1、BO3、BO5 或 BO7")
	}
	if len(p.Games) == 0 {
		return Result{}, errors.New("请先填写首局阵容")
	}
	maps, err := pool("地图", p.Maps, p.BannedMaps)
	if err != nil {
		return Result{}, err
	}
	civs, err := pool("文明", p.Civs, p.BannedCivs)
	if err != nil {
		return Result{}, err
	}
	r := Result{
		AvailableMaps: maps, AvailableUs: civs, AvailableThem: slices.Clone(civs),
		Cards: []Card{}, Changes: []string{}, Warnings: []string{},
	}
	var previous *Game
	for i, game := range p.Games {
		if r.Finished {
			return Result{}, fmt.Errorf("系列赛已结束，不能追加第 %d 局", i+1)
		}
		if err := r.validateGame(p, game); err != nil {
			return Result{}, fmt.Errorf("第 %d 局，%w", i+1, err)
		}
		switch game.Winner {
		case "":
			if i != len(p.Games)-1 {
				return Result{}, fmt.Errorf("第 %d 局未结算，不能追加后续对局", i+1)
			}
			r.Next = game.clone()
		case "us", "them":
			r.settle(p, game)
			previous = &p.Games[i]
		default:
			return Result{}, fmt.Errorf("第 %d 局胜方无效", i+1)
		}
	}
	if r.Finished {
		return r, nil
	}
	if r.Next == nil {
		r.Next, err = r.draft(p, *previous)
		if err != nil {
			return Result{}, err
		}
	}
	left := p.BestOf - r.UsWins - r.ThemWins
	if p.NoRepeatMaps && len(r.AvailableMaps) < left {
		r.Warnings = append(r.Warnings, "若打满系列赛，可用地图不足。请核对地图池和禁重规则。")
	}
	if p.NoRepeatCivs && min(len(r.AvailableUs), len(r.AvailableThem)) < left*p.Size {
		r.Warnings = append(r.Warnings, "若打满系列赛，剩余文明不足以排满全部席位。")
	} else if left == 2 && p.NoRepeatCivs && !p.AllowMirror {
		// Even with enough picks per team, user overrides can leave both
		// teams needing the same few civilizations in the next game.
		future := r
		future.AvailableUs, future.AvailableThem = slices.Clone(r.AvailableUs), slices.Clone(r.AvailableThem)
		future.consumeCivs(*r.Next)
		if _, err := future.draft(p, *r.Next); err != nil {
			r.Warnings = append(r.Warnings, "按本局安排，下一局无法避免镜像。请调换本局文明。")
		}
	}
	r.prepare(previous)
	return r, nil
}

func (r Result) validateGame(p Plan, game Game) error {
	if !slices.Contains(r.AvailableMaps, game.Map) {
		return fmt.Errorf("地图 %q 不在可用池中", game.Map)
	}
	if _, ok := routes[game.Strategy]; !ok {
		return errors.New("策略无效")
	}
	if _, ok := routes[game.Strategy].responses[game.Observation]; !ok {
		return errors.New("观察条件无效，未确认时请选择 unknown")
	}
	names := map[string]bool{}
	used := map[string]bool{}
	for _, team := range []struct {
		side      string
		seats     []Seat
		available []string
	}{
		{"我方", game.Us, r.AvailableUs},
		{"对方", game.Them, r.AvailableThem},
	} {
		if len(team.seats) != p.Size {
			return fmt.Errorf("%s须安排 %d 个席位", team.side, p.Size)
		}
		if p.AllowMirror {
			clear(used)
		}
		leads := 0
		for _, seat := range team.seats {
			if !validName(seat.Name) || names[seat.Name] {
				return fmt.Errorf("%s席位名 %q 无效或重复占位", team.side, seat.Name)
			}
			names[seat.Name] = true
			if !slices.Contains(team.available, seat.Civ) || used[seat.Civ] {
				return fmt.Errorf("%s的文明 %q 不可用或重复", seat.Name, seat.Civ)
			}
			used[seat.Civ] = true
			switch seat.Role {
			case "lead":
				leads++
			case "support", "eco", "scout":
			default:
				return fmt.Errorf("%s的职责无效", seat.Name)
			}
			if seat.Spend <= 0 || seat.Spend > seat.Budget || int64(seat.Budget) > 1<<53-1 {
				return fmt.Errorf("%s的投入须大于零且不能超过本人的有效预算", seat.Name)
			}
		}
		if leads != 1 {
			return fmt.Errorf("%s须指定一名且仅一名主导者", team.side)
		}
	}
	return nil
}

func (r *Result) settle(p Plan, game Game) {
	if game.Winner == "us" {
		r.UsWins++
	} else {
		r.ThemWins++
	}
	if max(r.UsWins, r.ThemWins) > p.BestOf/2 {
		r.Finished, r.Winner = true, game.Winner
	}
	if p.NoRepeatMaps {
		r.AvailableMaps = slices.DeleteFunc(r.AvailableMaps, func(name string) bool { return name == game.Map })
	}
	if p.NoRepeatCivs {
		r.consumeCivs(game)
	}
}

func (r *Result) consumeCivs(game Game) {
	remove := func(pool []string, team []Seat) []string {
		return slices.DeleteFunc(pool, func(name string) bool {
			return slices.ContainsFunc(team, func(s Seat) bool { return s.Civ == name })
		})
	}
	r.AvailableUs = remove(r.AvailableUs, game.Us)
	r.AvailableThem = remove(r.AvailableThem, game.Them)
}
