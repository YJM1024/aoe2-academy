package playback

import (
	"encoding/binary"
	"errors"
	"io"
	"math"
	"slices"
)

// IDs are nonnegative int32s, leaving bit 31 available for a copy run.
const (
	archiveCopy    uint32 = 1 << 31
	archiveLiteral        = 23
)

var archiveModels = []string{"Entity", "CombatEntity", "BuildingEntity"}

func (t *Timeline) encodeBlock(start, end int) ([]byte, error) {
	var raw []byte
	var prev []uint32
	positions := make(map[uint32]int)
	order := binary.LittleEndian
	for w := start; w < end; w++ {
		ids, ms := t.windows[w], t.clock[w]
		if len(ids) == 0 || len(ids) > archiveMaxEntities || ms < 0 || ms > math.MaxUint32 ||
			(w > 0 && ms <= t.clock[w-1]) {
			return nil, errors.New("invalid window size or time")
		}
		raw = order.AppendUint32(raw, uint32(ms))
		raw = order.AppendUint32(raw, uint32(len(ids)))
		// Timeline indices identify exact observations, even if an entity
		// with the same ID has since moved or changed owner.
		clear(positions)
		for j, index := range prev {
			positions[index] = j
		}
		for j := 0; j < len(ids); {
			index := ids[j]
			if p, ok := positions[index]; ok {
				run := 1
				for j+run < len(ids) && p+run < len(prev) && ids[j+run] == prev[p+run] {
					run++
				}
				raw = order.AppendUint32(raw, archiveCopy|uint32(run))
				raw = order.AppendUint32(raw, uint32(p))
				j += run
				continue
			}
			if uint64(index) >= uint64(len(t.objects)) {
				return nil, errors.New("invalid entity reference")
			}
			e := t.objects[index]
			model := slices.Index(archiveModels, e.Model)
			if model < 0 || !validObservation(e, t.info) {
				return nil, errors.New("invalid entity")
			}
			raw = order.AppendUint32(raw, uint32(e.ID))
			raw = order.AppendUint32(raw, uint32(e.MasterID))
			raw = order.AppendUint32(raw, uint32(e.RefMasterID))
			raw = order.AppendUint32(raw, math.Float32bits(e.X))
			raw = order.AppendUint32(raw, math.Float32bits(e.Y))
			raw = append(raw, byte(e.OwnerID), byte(model), byte(e.State))
			j++
		}
		if len(raw) > archiveMaxRaw {
			return nil, errors.New("uncompressed archive block too large")
		}
		prev = ids
	}
	return raw, nil
}

func validObservation(e Entity, info Info) bool {
	return e.ID >= 0 && e.ID <= math.MaxInt32 && e.OwnerID >= 0 && e.OwnerID <= 8 &&
		e.MasterID == int(int32(e.MasterID)) && e.RefMasterID == int(int32(e.RefMasterID)) &&
		e.X >= 0 && e.X < float32(info.Width) && e.Y >= 0 && e.Y < float32(info.Height) &&
		(e.State == 0 || e.State == 2 || e.State == 3 && e.OwnerID == 0 && e.Model == "Entity")
}

func decodeArchiveBlock(raw []byte, info Info, entry archiveEntry, count int) (*Timeline, error) {
	t := &Timeline{windows: make([][]uint32, count), clock: make([]int64, count)}
	order := binary.LittleEndian
	var prev []uint32
	seen := make(map[int]bool)
	for w := range count {
		if len(raw) < 8 {
			return nil, io.ErrUnexpectedEOF
		}
		ms, size := order.Uint32(raw), order.Uint32(raw[4:])
		raw = raw[8:]
		if size == 0 || size > archiveMaxEntities ||
			(w == 0 && ms != entry.First) || (w > 0 && int64(ms) <= t.clock[w-1]) ||
			(w == count-1 && ms != entry.Last) {
			return nil, errors.New("invalid window size or time")
		}
		t.clock[w] = int64(ms)
		ids := make([]uint32, 0, size)
		for len(ids) < int(size) {
			if len(raw) < 4 {
				return nil, io.ErrUnexpectedEOF
			}
			tag := order.Uint32(raw)
			if tag&archiveCopy != 0 {
				if len(raw) < 8 {
					return nil, io.ErrUnexpectedEOF
				}
				n, p := tag&^archiveCopy, order.Uint32(raw[4:])
				if n == 0 || n > size-uint32(len(ids)) || p > uint32(len(prev)) || n > uint32(len(prev))-p {
					return nil, errors.New("invalid copy run")
				}
				ids = append(ids, prev[p:p+n]...)
				raw = raw[8:]
				continue
			}
			if len(raw) < archiveLiteral || int(raw[21]) >= len(archiveModels) {
				return nil, errors.New("invalid literal or model")
			}
			e := Entity{
				ID: int(tag), MasterID: int(int32(order.Uint32(raw[4:]))), RefMasterID: int(int32(order.Uint32(raw[8:]))),
				X: math.Float32frombits(order.Uint32(raw[12:])), Y: math.Float32frombits(order.Uint32(raw[16:])),
				OwnerID: int(raw[20]), Model: archiveModels[raw[21]], State: int(raw[22]),
			}
			if !validObservation(e, info) {
				return nil, errors.New("invalid entity")
			}
			ids = append(ids, uint32(len(t.objects)))
			t.objects = append(t.objects, e)
			raw = raw[archiveLiteral:]
		}
		clear(seen)
		for _, index := range ids {
			id := t.objects[index].ID
			if seen[id] {
				return nil, errors.New("duplicate entity in window")
			}
			seen[id] = true
		}
		t.windows[w], prev = ids, ids
	}
	if len(raw) != 0 {
		return nil, errors.New("trailing bytes in archive block")
	}
	return t, nil
}
