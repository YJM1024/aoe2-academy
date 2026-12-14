package recording

import "math"

// decode commits fields only after checking the envelope and the exact
// payload layout. Selection IDs and the meaning of unparsed flags are omitted.
func (c *Command) decode(packet []byte, build uint32) bool {
	if len(packet) < 4 || int(u16(packet[2:])) != len(packet)-4 || packet[1] == 0 || packet[1] > 8 {
		return false
	}
	p := packet[4:]
	extended := build == 158041 || build == 188329
	list := func(base, count int) bool { return len(p) == base+4*count }
	var kind string
	switch c.Code {
	case 0, 3:
		base := 20
		if build == 79888 {
			base = 18
		}
		if len(p) < base {
			return false
		}
		selected := int(int16(u16(p[12:])))
		if selected < -1 || !list(base, max(0, selected)) {
			return false
		}
		kind = "move"
		if c.Code == 0 {
			kind = "order"
		}
	case 1, 18, 23:
		base := 8
		if c.Code == 1 {
			base = 4
		}
		if len(p) < base || u32(p) > uint32(len(p)/4) || !list(base, int(u32(p))) {
			return false
		}
		kind = map[byte]string{1: "stop", 18: "stance", 23: "formation"}[c.Code]
	case 11:
		if len(p) != 1 {
			return false
		}
		kind = "resign"
	case 101:
		if len(p) < 13 || !list(13, int(u16(p[4:]))) {
			return false
		}
		kind = "research"
		id := u16(p[6:])
		c.TechID = &id
	case 102:
		if len(p) < 28 || !list(28, int(u16(p))) {
			return false
		}
		kind = "build"
	case 106, 128:
		if len(p) != 4 {
			return false
		}
		kind = "delete"
		if c.Code == 128 {
			kind = "back_to_work"
		}
	case 120:
		base := 20
		if extended {
			base = 21
		}
		if len(p) < base || !list(base, int(u16(p))) {
			return false
		}
		kind = "gather_point"
	case 122, 123:
		if len(p) != 8 {
			return false
		}
		kind = "sell"
		if c.Code == 123 {
			kind = "buy"
		}
	case 129:
		base := 12
		if extended {
			base = 16
		}
		if len(p) < base || !list(base, int(u16(p))) {
			return false
		}
		kind = "queue"
		id := u16(p[8:])
		c.UnitID = &id
	default:
		return false
	}
	switch c.Code {
	case 0, 3, 102, 120:
		xy := [2]float32{math.Float32frombits(u32(p[4:])), math.Float32frombits(u32(p[8:]))}
		for _, v := range xy {
			if math.IsNaN(float64(v)) || math.IsInf(float64(v), 0) {
				return false
			}
		}
		c.Position = &xy
		if c.Code == 102 {
			id := u32(p[12:])
			c.BuildingID = &id
		}
	}
	c.Kind = kind
	c.Slot = packet[1]
	return true
}
