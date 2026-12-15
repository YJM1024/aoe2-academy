package viewer

import (
	"fmt"
	"math"
	"math/rand/v2"

	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/playback"
)

// The synthetic scene has no Facts, persistent identity or contribution to
// corpus statistics. Positions, build times and inventories are scripted.
func demo() *review {
	grid, gaia := landscape()
	m := match{ID: "demo-valley-1", Title: "林谷争夺战", Subtitle: "合成演示 · 双靶场与山口争夺", Source: "demo",
		LastMS: 1620000, Map: grid, Players: []player{{1, "青岚"}, {2, "赤松"}},
		Limits: []string{"合成教学场景。地形、行动和经济读数均为编排，仅供练习全图复盘。"}}
	add := func(sec int64, side, priority int, x, y float32, kind, title, note string) {
		m.Events = append(m.Events, event{ID: fmt.Sprintf("demo-%02d", len(m.Events)+1), AtMS: sec * 1000, EndMS: (sec + 12) * 1000, Side: side, Kind: kind, Title: title, Note: note, Priority: priority, X: &x, Y: &y})
	}
	add(45, 1, 30, 23, 29, "build_order", "第一间房屋", "房屋靠近林线。留意后续村民往返果丛的路线。")
	add(135, 2, 35, 63, 50, "economy", "开辟林边伐木点", "观察木材从哪里运回，再找一处可替换的林线。")
	add(285, 1, 38, 25, 40, "economy", "磨坊落在果丛旁", "果丛和农田共用磨坊。下一名村民应留在这里还是转去伐木？")
	add(450, 1, 52, 29, 25, "economy", "分人采集主金", "采矿点离城镇中心较远。沿北侧林线观察可能的来袭路线。")
	add(585, 2, 55, 54, 47, "age", "进入封建时代", "红方比蓝方早十五秒升级。哪条路线能让前出的斥候尽快获得信息？")
	add(660, 1, 62, 34, 28, "build_order", "首座靶场建成", "靶场朝向北侧山口。比较从这里抵达主金和中央高地的距离。")
	add(735, 2, 65, 46, 48, "production", "马厩补充斥候", "斥候可以先探山口，也可以绕向蓝方木线。哪条路线更容易撤回？")
	add(870, 1, 75, 34, 32, "build_order", "第二座靶场开工", "在已有靶场南侧开工。观察木材库存能否兼顾住房与补田。")
	add(930, 1, 100, 34, 32, "dual_range", "双靶场接续出兵", "蓝方弓兵在两座靶场外集结。现在沿山口推进，还是留一队保护北侧主金？")
	add(1005, 2, 88, 43, 42, "scout", "斥候回探山口", "红方斥候靠近山口。对照双方行进距离，判断是否还有绕行时间。")
	add(1080, 1, 92, 40, 40, "advance", "弓兵抢占高地", "前队抵达高地，后继部队仍在路上。前压会让两队相隔多远？")
	add(1170, 2, 74, 48, 44, "tower_observed", "高地后方立塔", "塔位覆盖山口出口。沿南侧果丛寻找另一条接近红方基地的路线。")
	add(1320, 1, 80, 26, 33, "age", "蓝方进入城堡时代", "比较升级前后的食物和黄金余量，选择下一轮投入方向。")
	add(1455, 2, 70, 46, 52, "production", "第二座靶场增援", "红方开始从第二座靶场增援。观察增援与前队之间的空隙。")
	add(1575, 1, 82, 43, 42, "advance", "山口重新集结", "对照两侧的资源和军力，选择继续集结还是分队绕行。")
	v := &review{match: m, metrics: []engine.MetricDomain{}, at: func(ms int64) (frame, error) {
		f := frame{AtMS: ms, Entities: append([]playback.Entity{}, gaia...)}
		for side := 1; side <= 2; side++ {
			populate(&f, side, float64(ms)/1000)
		}
		return f, nil
	}, features: indexFeatures(m.Events, engine.FeatureSet{})}
	v.trends = demoTrends(m, v.at)
	return v
}

const size = 80

func object(id, master, owner int, model string, x, y float64) playback.Entity {
	return playback.Entity{ID: id, MasterID: master, RefMasterID: master, OwnerID: owner, Model: model, X: float32(x), Y: float32(y), State: 2}
}

func landscape() (*terrain, []playback.Entity) {
	rng := rand.New(rand.NewPCG(17, 93))
	grid := &terrain{size, size, make([]uint16, size*size), make([]uint16, size*size)}
	var gaia []playback.Entity
	grow := func(master int, x, y float64) {
		gaia = append(gaia, object(len(gaia)+1, master, 0, "Entity", x, y))
	}
	for i := range grid.Terrain {
		x, y := float64(i%size)+.5, float64(i/size)+.5
		value := math.Sin(x*.25) + math.Cos(y*.33) + .55*math.Sin((x+y)*.65) + rng.Float64()*.35
		pool := min(math.Hypot((x-41)*.74, y-24), math.Hypot((x-39)*.74, y-56)) + .22*value
		center := math.Hypot(x-40, y-40)
		code := uint16(14)
		switch {
		case pool < 3.4:
			code = 1
		case pool < 4.4:
			code = 2
		case x > 23 && x < 57 && math.Abs(y-40-(x-40)*.5-math.Sin((x-40)*.4)) < .85:
			code = 24
		case math.Min(math.Hypot(x-26, y-33), math.Hypot(x-54, y-47)) < 4+value*.6:
			code = 3
		case value > 1.1:
			code = 12
		case value < -.7:
			code = 0
		}
		grid.Terrain[i] = code
		if pool > 5 {
			grid.Elevation[i] = uint16(max(0, math.Floor(3.6-center*.45+value*.3), math.Floor(value*.8)))
		}
		for _, c := range [][4]float64{{9, 10, 7, 5}, {31, 13, 8, 4}, {61, 12, 6, 7}, {15, 29, 4, 6}, {26, 50, 8, 4}, {51, 29, 5, 4}, {8, 54, 4, 8}, {38, 68, 5, 5}} {
			for _, d := range []float64{1, -1} {
				dx, dy := 40+(x-40)*d-c[0], 40+(y-40)*d-c[1]
				if math.Hypot(dx/c[2], dy/c[3]) < .9+.12*value && rng.Float64() < .67 {
					grow(349, x, y)
					grid.Terrain[i] = 12
				}
			}
		}
	}
	for _, c := range [][3]int{{66, 30, 23}, {102, 18, 39}, {59, 23, 42}, {66, 44, 34}, {102, 14, 18}, {59, 61, 32}} {
		for _, d := range []int{1, -1} {
			for _, offset := range [][2]int{{0, 0}, {1, 0}, {-1, 0}, {0, 1}, {1, 1}, {0, -1}, {2, 1}} {
				x, y := c[1]+offset[0], c[2]+offset[1]
				grow(c[0], 40+float64(d)*(float64(x)-39.5), 40+float64(d)*(float64(y)-39.5))
			}
		}
	}
	return grid, gaia
}

// Rotate the blue layout about the central hill for the opposite start.
func populate(f *frame, side int, sec float64) {
	t := int(sec)
	put := func(id, master int, model string, x, y float64) {
		if side == 2 {
			x, y = size-x, size-y
		}
		f.Entities = append(f.Entities, object(side*10000+id, master, side, model, x, y))
	}
	site := func(id, kind, ready int, x, y float64) {
		if t >= ready-30 {
			put(id, kind, "BuildingEntity", x, y)
			if t < ready {
				f.Entities[len(f.Entities)-1].State = 0
			}
		}
	}
	site(1, 109, 0, 26, 33)
	site(2, 562, 135, 17, 30)
	site(3, 68, 285, 25, 40)
	site(4, 584, 450, 29, 25)
	site(5, 12, 555, 31, 38)
	if side == 1 {
		site(6, 87, 660, 34, 28)
		site(7, 87, 900, 34, 32)
		site(8, 79, 1220, 30, 21)
	} else {
		site(6, 101, 645, 34, 32)
		site(7, 87, 820, 31, 29)
		site(8, 79, 1170, 32, 36)
		site(9, 87, 1440, 34, 28)
	}
	for i, xy := range [][2]float64{{23, 29}, {21, 30}, {25, 28}, {29, 29}, {30, 31}, {31, 33}, {22, 35}, {21, 37}, {27, 39}, {36, 35}, {34, 37}, {22, 26}, {27, 26}, {32, 25}, {33, 39}, {31, 43}} {
		site(10+i, 70, 45+i*98, xy[0], xy[1])
	}
	for i, xy := range [][2]float64{{23, 32}, {26, 30}, {29, 35}, {26, 36}, {23, 38}, {20, 34}, {29, 40}, {26, 43}, {20, 41}, {20, 26}, {32, 41}} {
		site(40+i, 50, 340+i*100, xy[0], xy[1])
	}
	feudal, castle := 615-side*15, 1260+side*60
	age := 0
	if t >= feudal {
		age++
	}
	if t >= castle {
		age++
	}
	eco := 3 + (t-min(130, max(0, t-feudal+130))-min(160, max(0, t-castle+160)))/25
	army := 1 + max(0, (t-660)/32) - max(0, (t-1110)/78)
	if side == 2 {
		// Red has fewer early reinforcements and less idle time at home.
		eco += min(2, max(0, (t-610)/130))
		army = 1 + max(0, (t-645)/42) + max(0, (t-1395)/45)
	}
	for i := range eco {
		x, y := 25., 35.
		switch {
		case t >= 450 && i%4 == 0:
			x, y = 29, 24
		case t >= 135 && i%3 == 0:
			x, y = 18, 30
		case t >= 285 && i%2 == 0:
			x, y = 24, 41
		case t >= 340:
			x, y = 25, 34
		}
		a := float64(i) * 2.4
		r := 1.2 + float64(i%5)*.35 + .7*math.Sin(sec*.44+a)
		put(100+i, []int{83, 293}[i%2], "CombatEntity", x+r*math.Cos(a), y+r*.74*math.Sin(a))
	}
	for i := range army {
		master := 4
		if i == 0 || (side == 2 && i < 5) {
			master = 448
		} else if i%5 == 0 {
			master = 93
		} else if side == 2 {
			master = 7
		}
		progress := min(1., max(0., (sec-960-float64(i)*8)/70))
		x, y := 36+progress*4, 31+progress*9
		if i == 0 {
			x, y = 37+5*math.Cos(sec*.08), 36+4*math.Sin(sec*.08)
		}
		if side == 1 {
			push := min(1., max(0., (sec-1180)/30))
			x, y = x+push*2.5, y+push*1.8
		} else if i >= 19 && t >= 1440 {
			// The first reinforcements leave the new range after 24:00.
			move := min(1., max(0., (sec-1440-float64(i-19)*18)/80))
			x, y = 35+5*move, 29+11*move
		}
		a := float64(i)*2.4 + .35*math.Sin(sec*.26+float64(i))
		r := .8 + float64(i%4)*.6
		put(200+i, master, "CombatEntity", x+r*math.Cos(a), y+r*math.Sin(a))
	}
	food := 65 + (t*3+side*41)%280
	if t >= feudal-330 && t < feudal-130 {
		food = 180 + (t-feudal+330)*2
	}
	if t >= castle-360 && t < castle-160 {
		food = 260 + (t-castle+360)*3
	}
	value := func(n int) *float32 { v := float32(n); return &v }
	f.Players = append(f.Players, reading{nil, side, value(age), value(eco + army), value(eco), value(army),
		value(food), value(42 + (t*2+side*107)%245), value(50 + max(0, t-450)*side%235), value(200 - 100*max(0, age-1))})
}
