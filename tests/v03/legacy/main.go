// Hash migrated observations in the uncompressed v1 wire order.
// The independently decoded reference comes from the Python terminal suite.
package main

import (
	"context"
	"crypto/sha256"
	"encoding/binary"
	"fmt"
	"math"
	"os"

	"github.com/YJM1024/aoe2-academy/internal/replaypack"
	"github.com/YJM1024/aoe2-academy/internal/statefeed"
)

func check(err error) {
	if err != nil {
		panic(err)
	}
}
func main() {
	f, err := os.Open(os.Args[1])
	check(err)
	defer f.Close()
	st, err := f.Stat()
	check(err)
	ctx := context.Background()
	r, err := replaypack.Open(ctx, f, st.Size())
	check(err)
	h := sha256.New()
	info := r.Header().Map
	if info.Width != 120 || info.Height != 120 || info.Frames != 1893 {
		panic("map")
	}
	for i, v := range info.Terrain {
		h.Write([]byte{byte(v), byte(info.Elevation[i])})
	}
	models := map[string]byte{"Entity": 0, "CombatEntity": 1, "BuildingEntity": 2}
	count := 0
	check(r.Read(ctx, 0, r.Manifest().LastMS, func(frame statefeed.Frame) error {
		if frame.Window != count || len(frame.Events)+len(frame.Players)+len(frame.Fog) != 0 {
			panic("invented track")
		}
		count++
		var b [23]byte
		put := binary.LittleEndian.PutUint32
		put(b[:], uint32(frame.AtMS))
		put(b[4:], uint32(len(frame.Entities)))
		h.Write(b[:8])
		for _, e := range frame.Entities {
			if e.Generation != 0 || e.Action != nil || e.Facing != nil || e.Row != 0 || len(e.LastSeen) != 0 {
				panic("invented entity evidence")
			}
			model, ok := models[e.Model]
			if !ok {
				panic("model")
			}
			put(b[:], uint32(e.ID))
			put(b[4:], uint32(e.MasterID))
			put(b[8:], uint32(e.RefMasterID))
			put(b[12:], math.Float32bits(*e.X))
			put(b[16:], math.Float32bits(*e.Y))
			b[20], b[21], b[22] = byte(e.OwnerID), model, byte(*e.State)
			h.Write(b[:])
		}
		return nil
	}))
	if count != info.Frames {
		panic("incomplete migration")
	}
	fmt.Printf("%x\n", h.Sum(nil))
}
