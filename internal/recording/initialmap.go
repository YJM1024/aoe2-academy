package recording

import (
	"bytes"
	"compress/flate"
	"context"
	"errors"
	"io"
)

// Terrain contains the recorded terrain IDs and elevation levels at chapter
// start. Index both slices by y*Width+x. No sprites, objects or visibility.
type Terrain struct {
	Width, Height      int
	Terrain, Elevation []uint16
}

var errInitialMap = errors.New("recording: invalid or unsupported initial terrain layout")

// InitialTerrain reads the single-chapter DE header and log preamble only.
// Call Parse separately to validate the command stream. The map has structural
// redundancy but no verified checksum protecting individual elevation values.
func InitialTerrain(r io.Reader) (*Terrain, error) {
	if r == nil {
		return nil, errors.New("recording: nil reader")
	}
	var prefix [8]byte
	if _, err := io.ReadFull(r, prefix[:]); err != nil {
		return nil, err
	}
	n := u32(prefix[:])
	if n <= 8 || n > 16<<20 || u32(prefix[4:]) != 0 {
		return nil, errInitialMap
	}
	// Reuse the existing version, DEFLATE framing and log checks before
	// materializing the bounded world save.
	b := make([]byte, int(n)+40)
	copy(b, prefix[:])
	if _, err := io.ReadFull(r, b[8:]); err != nil {
		return nil, err
	}
	var h Report
	if err := h.header(b); err != nil {
		return nil, err
	}
	if h.Build != 188329 || h.SaveCode != 0x44e666 {
		return nil, errors.New("recording: unsupported initial terrain build or save version")
	}
	return inflateTerrain(context.Background(), b[8:n])
}

func inflateTerrain(ctx context.Context, compressed []byte) (*Terrain, error) {
	z := flate.NewReader(bytes.NewReader(compressed))
	defer z.Close()
	world, err := io.ReadAll(io.LimitReader(contextReader{ctx, z}, maxHeader+1))
	if err != nil || len(world) > maxHeader {
		return nil, errInitialMap
	}
	return decodeInitialMap(world)
}

// Wire reference: LibreMatch/genie 6eb7357074e9ada2f087e479fa108590f5625299,
// crates/formats/genie-save/src/generated/world.rs (RgeMap, ZoneMap, RgeTile,
// UmvDataList, UnifiedVisibleMap). The corresponding genie-core world/load/map
// loader flattens rows in file order and map/grid_size.rs indexes y*width+x.
// The earlier build's layout is accepted here only under the additional
// consistency checks verified on 188329. Reject ambiguous map signatures.
func decodeInitialMap(world []byte) (*Terrain, error) {
	magic := []byte{0xad, 0xde, 0xad, 0xde}
	start := bytes.Index(world, magic)
	if start < 0 || len(world)-start < 20 || bytes.Contains(world[start+1:], magic) {
		return nil, errInitialMap
	}
	p := world[start:]
	w, h, zones := u32(p[8:]), u32(p[12:]), u32(p[16:])
	// Conservative resource limits, not a claim about engine maxima.
	if u32(p[4:]) != 3 || w == 0 || h == 0 || w > 1024 || h > 1024 || zones == 0 || zones > 256 {
		return nil, errInitialMap
	}
	area := int(w * h)
	p = p[20:]
	var kinds uint32
	for i := uint32(0); i < zones; i++ {
		const countsSize = 512 * 4
		end := countsSize + 2*area
		if len(p) < end+8 {
			return nil, errInitialMap
		}
		// One passability float per terrain kind, followed by the zone count.
		count := u32(p[end:])
		if count == 0 || count > 256 || (i > 0 && count != kinds) || len(p) < end+8+4*int(count) {
			return nil, errInitialMap
		}
		kinds = count
		end += 4 + 4*int(count)
		num := u32(p[end:])
		if num == 0 || num > 512 {
			return nil, errInitialMap
		}
		var histogram [512]uint32
		for j := range area {
			id := u16(p[countsSize+2*j:])
			if uint32(id) >= num {
				return nil, errInitialMap
			}
			histogram[id]++
		}
		for j, n := range histogram {
			if u32(p[4*j:]) != n {
				return nil, errInitialMap
			}
		}
		p = p[end+4:]
	}
	// Two flags, then height rows of width fixed-size tiles. Require the
	// following variable-length section to lead to a second matching grid.
	if len(p) < 2+10*area || p[0] > 1 || p[1] > 1 || !hasMatchingGrid(p[2+10*area:], w, h) {
		return nil, errInitialMap
	}
	p = p[2:]
	grid := &Terrain{Width: int(w), Height: int(h), Terrain: make([]uint16, area), Elevation: make([]uint16, area)}
	for j := range area {
		// Byte 1 is a restore ID, not the terrain at the time of the save.
		if p[0] != p[2] || uint32(p[0]) >= kinds {
			return nil, errInitialMap
		}
		grid.Terrain[j], grid.Elevation[j] = uint16(p[0]), uint16(p[3])
		p = p[10:]
	}
	return grid, nil
}

// Skip the UMV identifiers and counted word lists without interpreting
// visibility. Bound every length by bytes remaining before multiplication.
func hasMatchingGrid(p []byte, w, h uint32) bool {
	if len(p) < 8 {
		return false
	}
	used, capacity := u32(p), u32(p[4:])
	p = p[8:]
	if used > capacity || used > uint32(len(p)/8) {
		return false
	}
	p = p[4*used:]
	for range used {
		if len(p) < 4 {
			return false
		}
		n := u32(p)
		p = p[4:]
		if n > uint32(len(p)/8) {
			return false
		}
		p = p[8*n:]
	}
	return len(p) >= 8+8*int(w*h) && u32(p) == w && u32(p[4:]) == h
}
