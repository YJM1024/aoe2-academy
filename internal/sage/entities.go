package sage

import (
	"github.com/parquet-go/parquet-go"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

// Lifetimes are local to one material. The birth/deletion clock is distinct
// from the window clock, especially for objects that only lived between two
// snapshots. The generation number does not assert a known exact birth time.
type lifetime struct {
	birth, first, last int64
	window             int
	closed             bool
}

func (d *decoder) identity(r parquet.Row) (int, error) {
	id, duct := number(r[1]), r[2].String()
	birth, death := ms(r[3]), ms(r[4])
	if r[1].IsNull() {
		return 0, d.issue("id", "missing object id")
	}
	if r[5].IsNull() {
		return 0, d.issue("doppleFlag", "unknown object provenance")
	}
	if r[5].Boolean() {
		return 0, nil
	}
	if birth > d.at {
		return 0, d.issue("sage:creationTime", "creation after observation")
	}
	if death > d.at || death >= 0 && death < birth {
		return 0, d.issue("sage:deletionTime", "invalid lifetime")
	}
	switch duct {
	case "Updated", "Created", "Deleted", "Transient":
	default:
		return 0, d.issue("sage:ductType", "unknown object change")
	}
	h := d.history[id]
	n := len(h)
	fresh := n == 0 || h[n-1].closed || duct == "Created" || duct == "Transient"
	if !fresh {
		prev := h[n-1]
		fresh = birth >= 0 && prev.birth >= 0 && birth != prev.birth ||
			(birth < 0 || prev.birth < 0) && d.win > prev.window+1
	}
	if fresh {
		d.generations++
		if d.generations > 1_000_000 {
			return 0, d.issue("id", "object generation limit exceeded")
		}
		first := birth
		if first < 0 {
			first = d.at
		}
		h = append(h, lifetime{birth: birth, first: first})
		d.history[id] = h
	}
	cur := &h[len(h)-1]
	cur.last, cur.window = d.at, d.win
	cur.closed = duct == "Deleted" || duct == "Transient" || death >= 0
	if death >= 0 {
		cur.last = death
	}
	return len(h), nil
}

// resolve is conservative at simultaneous reuse boundaries. A table-local
// ordinal cannot tell whether a command preceded a same-tick replacement.
func (d *decoder) resolve(id int, at int64) int {
	generation := 0
	for i, life := range d.history[id] {
		if life.first <= at && at <= life.last {
			if generation != 0 {
				return 0
			}
			generation = i + 1
		}
	}
	return generation
}

func (d *decoder) entity(r parquet.Row) (int, error) {
	gen, err := d.identity(r)
	if err != nil || gen == 0 {
		return gen, err
	}
	duct := r[2].String()
	id, owner := number(r[1]), number(r[6])
	model := r[7].String()
	if duct == "Transient" {
		if ms(r[3]) < 0 || ms(r[4]) < 0 {
			d.gap("entities", "短命对象缺少创建或移除时刻")
		} else if owner > 0 && model == "BuildingEntity" {
			d.retained++
			d.facts.Transients = append(d.facts.Transients, engine.Life{ID: id, Side: owner, Created: ms(r[3]), Deleted: ms(r[4]), Row: d.row})
		}
		return gen, nil
	}
	if duct == "Deleted" {
		return gen, nil
	}
	// A garrison or transport coordinate is not evidence of a walk on the map.
	if r[11].IsNull() || number(r[11]) == 0 {
		if finite(r[9]) && finite(r[10]) && r[9].Float() >= 0 && r[10].Float() >= 0 {
			d.hit("position")
		} else {
			d.gap("position", "坐标缺测或无效")
		}
	}
	if finite(r[17]) {
		d.hit("facing")
	}
	if !r[18].IsNull() {
		d.hit("action")
	}
	if finite(r[20]) {
		d.hit("action_start")
	}
	if finite(r[21]) {
		d.hit("action_stop")
	}
	if !r[22].IsNull() {
		d.hit("interruption")
	}
	if owner <= 0 || (model != "BuildingEntity" && model != "CombatEntity") {
		return gen, nil
	}
	f := d.frame(owner)
	master := number(r[8])
	if model == "CombatEntity" {
		if f.CombatEntities == nil {
			f.CombatEntities = map[int]int{}
		}
		f.CombatEntities[master]++
	} else if !r[12].IsNull() && r[12].Boolean() && id >= 0 {
		d.retained++
		f.Sites = append(f.Sites, engine.Site{ID: id, Master: master, Row: d.row, X: decimal(r[9]), Y: decimal(r[10]), Task: number(r[13]), Work: decimal(r[14])})
	}
	return gen, nil
}
