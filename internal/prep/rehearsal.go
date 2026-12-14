package prep

import "fmt"

// A response uses only the selected route and explicit signal. The opponent's
// assumed roster and previous outcome are deliberately absent from this table.
type route struct {
	title, goal string
	responses   map[string]response
}

type response struct {
	action, stop, risk string
}

var routes = map[string]route{
	"control": {
		"控图", "先确认一个可持续补给的通路，保住回程。",
		map[string]response{
			"unknown":   {"只查最近的入口，暂不占第二处。", "下一轮投入前仍未确认就撤回采集区。", "没看到跟进仍可能是侦察断档。"},
			"pressure":  {"放弃远端目标，收缩到最靠近采集区的入口。", "回程受阻就取消争夺，先换采集点。", "回收太晚会同时丢掉通路和采集。"},
			"expansion": {"先确认外侧连接，保留一路回接。", "看不到回程就不再向外延伸。", "对方扩张不代表其他方向安全。"},
			"closed":    {"沿封闭边界找一处替代通路，守住已有入口。", "下次投入前未找到就停止绕行。", "持续绕行会拖慢本家发展。"},
		},
	},
	"pressure": {
		"前压", "只从一路试探，保留本家接续生产所需的余量。",
		map[string]response{
			"unknown":   {"留在可撤回的位置，只补看一次前沿。", "下一轮投入前仍看不清就收回外队。", "视野缺口不能证明目标无人照看。"},
			"pressure":  {"取消追加前压，先接回受压的一处采集。", "采集仍未恢复就留在本家。", "两头追加会耗尽回接余量。"},
			"expansion": {"沿原路试探已见的外侧采集点，不拆成两路。", "对方回接或本家受压就立即撤回。", "外侧目标可能只是短暂暴露。"},
			"closed":    {"在入口确认封闭范围，改保本地生产。", "入口不可通行就停止追加前线投入。", "持续等候会错过转型窗口。"},
		},
	},
	"economy": {
		"发展", "保住连续生产，确认替代采集点后再扩大投入。",
		map[string]response{
			"unknown":   {"维持现有采集，先查最近的替代点。", "下一轮分配前仍未查清就暂缓外扩。", "过早外扩可能占用应急预算。"},
			"pressure":  {"暂停外扩，把受压采集转回已确认的安全点。", "没有替代点就收回外队，先恢复生产。", "等待支援可能延长停采。"},
			"expansion": {"先补一处能接上现有生产的采集点。", "供给断档或本家受压就暂停第二处扩张。", "照搬对方规模可能透支库存。"},
			"closed":    {"保留入口观察，优先补足本地生产。", "发现新的外侧接触就先复核回程。", "对方封闭一处不代表其他方向无压力。"},
		},
	},
}

var duties = map[string]struct{ support, scout, eco string }{
	"unknown":   {"在本家待命", "补查最近的入口", "预留应急供给"},
	"pressure":  {"优先接回应急采集点", "核实受压方向和退路", "先查可换的采集点"},
	"expansion": {"守住外队的回程", "查清外侧采集和回接路线", "核对扩大生产所需的余量"},
	"closed":    {"回接已有入口", "沿边界找可通行的位置", "核对本地采集的接续"},
}

func (r *Result) prepare(previous *Game) {
	g := r.Next
	plan := routes[g.Strategy]
	reply := plan.responses[g.Observation]
	tasks := duties[g.Observation]
	r.Goal, r.Branch, r.Stop = plan.goal, reply.action, reply.stop
	r.Warnings = append(r.Warnings, reply.risk)
	leader := ""
	for _, s := range g.Us {
		if s.Role == "lead" {
			leader = s.Name
		}
	}
	for _, s := range g.Us {
		action := reply.action
		switch s.Role {
		case "lead":
			if len(g.Us) > 1 {
				action += "只确认一路集合，未收到复述就取消联动。"
			}
		case "support":
			action = fmt.Sprintf("%s，向%s复述路线后接应。未确认就留守本家。", tasks.support, leader)
		case "scout":
			action = fmt.Sprintf("%s，向%s报告最后看清的位置。失去视野就返回。", tasks.scout, leader)
		case "eco":
			action = fmt.Sprintf("%s，断供时通知%s，先补本地采集。", tasks.eco, leader)
		}
		remaining := s.Budget - s.Spend
		if remaining == 0 {
			r.Warnings = append(r.Warnings, s.Name+"没有剩余预算，追加前先取消原投入。")
		}
		r.Cards = append(r.Cards, Card{s.Name, s.Role, action, remaining})
	}
	if previous == nil {
		return
	}
	if previous.Map != g.Map {
		r.Changes = append(r.Changes, previous.Map+" → "+g.Map+"，重新确认路线。")
	}
	if previous.Strategy != g.Strategy {
		r.Changes = append(r.Changes, routes[previous.Strategy].title+" → "+plan.title+"，重讲停止条件。")
	}
	if previous.Observation != g.Observation {
		r.Changes = append(r.Changes, "观察条件已变，重新核对分支。")
	}
	for i, s := range g.Us {
		old := previous.Us[i]
		if s.Name != old.Name {
			r.Changes = append(r.Changes, old.Name+" → "+s.Name+"，重新确认分工。")
		}
		if s.Civ != old.Civ {
			r.Changes = append(r.Changes, s.Name+"换文明，"+old.Civ+" → "+s.Civ+"。")
		}
		if s.Role != old.Role || s.Budget != old.Budget || s.Spend != old.Spend {
			r.Changes = append(r.Changes, s.Name+"需重新确认职责和预算。")
		}
	}
}
