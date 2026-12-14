package prep

import (
	"errors"
	"slices"
)

func (g Game) clone() *Game {
	g.Us = slices.Clone(g.Us)
	g.Them = slices.Clone(g.Them)
	return &g
}

// Use shared options early. A shared pick remains available to the other
// team in later games, preserving the widest possible union for a decider.
// Reserve enough of the shared pool for both sides to fill this game.
func (r Result) draft(p Plan, previous Game) (*Game, error) {
	if len(r.AvailableMaps) == 0 {
		return nil, errors.New("没有可供下一局使用的地图，请核对地图池和禁重规则")
	}
	us, them := r.AvailableUs, r.AvailableThem
	if !p.AllowMirror {
		theirsOnly := make(map[string]bool, len(them))
		for _, name := range them {
			theirsOnly[name] = true
		}
		exclusive, common := []string{}, []string{}
		for _, name := range us {
			if theirsOnly[name] {
				common = append(common, name)
				delete(theirsOnly, name)
			} else {
				exclusive = append(exclusive, name)
			}
		}
		take := min(p.Size, len(common), max(0, len(them)-p.Size))
		us = slices.Concat(common[:take], exclusive)
		other := common[take:]
		for _, name := range them {
			if theirsOnly[name] {
				other = append(other, name)
			}
		}
		them = other
	}
	if min(len(us), len(them)) < p.Size {
		return nil, errors.New("剩余文明无法安排下一局双方阵容，请核对禁用、镜像和禁重规则")
	}
	g := previous.clone()
	g.Map, g.Winner, g.Observation = r.AvailableMaps[0], "", "unknown"
	for i := range g.Us {
		g.Us[i].Civ, g.Them[i].Civ = us[i], them[i]
	}
	return g, nil
}

func (p Plan) clone() Plan {
	p.Maps, p.Civs = slices.Clone(p.Maps), slices.Clone(p.Civs)
	p.BannedMaps, p.BannedCivs = slices.Clone(p.BannedMaps), slices.Clone(p.BannedCivs)
	p.Games = slices.Clone(p.Games)
	for i, g := range p.Games {
		p.Games[i] = *g.clone()
	}
	return p
}

// Revise replaces only the open draft or adds the first game after the
// settled prefix. Supplying a winner settles this game in the returned copy.
func Revise(p Plan, g Game) (Plan, error) {
	r, err := Evaluate(p)
	if err != nil {
		return Plan{}, err
	}
	if r.Finished {
		return Plan{}, errors.New("系列赛已结束，不能修订下一局")
	}
	q := p.clone()
	n := r.UsWins + r.ThemWins
	q.Games = append(q.Games[:n], *g.clone())
	if _, err := Evaluate(q); err != nil {
		return Plan{}, err
	}
	return q, nil
}

// Undo reopens the last settled game, discarding any subsequent unplayed
// draft. Re-evaluation restores both pools and the score from that prefix.
func Undo(p Plan) (Plan, error) {
	r, err := Evaluate(p)
	if err != nil {
		return Plan{}, err
	}
	n := r.UsWins + r.ThemWins
	if n == 0 {
		return Plan{}, errors.New("还没有可撤销的局分")
	}
	q := p.clone()
	q.Games = q.Games[:n]
	q.Games[n-1].Winner = ""
	return q, nil
}
