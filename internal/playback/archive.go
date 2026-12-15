package playback

import (
	"bytes"
	"compress/zlib"
	"crypto/sha256"
	"encoding/binary"
	"encoding/hex"
	"errors"
	"fmt"
	"io"
	"slices"
	"sort"
	"sync"
)

// See docs/architecture/archive.md. The footer index allows sequential
// writes and random reads without keeping the compressed match in memory.
const (
	archiveMagic       = "SAGEOBS1"
	archiveWindows     = 32
	archiveMaxEntities = 1 << 17
	archiveMaxRaw      = 16 << 20
	archiveMaxPacked   = 17 << 20
)

type archiveHeader struct {
	Magic         [8]byte
	Source        [sha256.Size]byte
	Width, Height uint16
	Frames        uint32
}

type archiveEntry struct {
	First, Last uint32
	Packed, Raw uint32
	Digest      [sha256.Size]byte
}

// Archive is the spectator subset of a SAGE export. Its underlying ReaderAt
// must stay open and unchanged for the duration of all queries.
type Archive struct {
	reader  io.ReaderAt
	source  string
	info    Info
	index   []archiveEntry
	offsets []int64

	mu       sync.Mutex
	cached   *Timeline
	cachedID int
}

func (a *Archive) SourceSHA256() string { return a.source }

func (a *Archive) Info() Info {
	i := a.info
	i.Terrain = slices.Clone(i.Terrain)
	i.Elevation = slices.Clone(i.Elevation)
	return i
}

func (h archiveHeader) valid() bool {
	return string(h.Magic[:]) == archiveMagic && h.Width > 0 && h.Width <= 4096 &&
		h.Height > 0 && h.Height <= 4096 && h.Frames > 0 && h.Frames <= 1_000_000
}

func (h archiveHeader) blocks() int { return (int(h.Frames) + archiveWindows - 1) / archiveWindows }

// WriteArchive writes observed frames, not a simulation or a player view.
// sourceSHA256 identifies the original export, not these encoded bytes.
func (t *Timeline) WriteArchive(w io.Writer, sourceSHA256 string) error {
	if t == nil || w == nil || len(sourceSHA256) != sha256.Size*2 {
		return errors.New("invalid archive input or source SHA-256")
	}
	i := t.info
	h := archiveHeader{Width: uint16(i.Width), Height: uint16(i.Height), Frames: uint32(i.Frames)}
	copy(h.Magic[:], archiveMagic)
	if _, err := hex.Decode(h.Source[:], []byte(sourceSHA256)); err != nil {
		return fmt.Errorf("invalid source SHA-256: %w", err)
	}
	if !h.valid() || int(h.Width) != i.Width || int(h.Height) != i.Height || int(h.Frames) != i.Frames ||
		len(i.Terrain) != i.Width*i.Height || len(i.Elevation) != len(i.Terrain) ||
		len(t.clock) != i.Frames || len(t.windows) != i.Frames {
		return errors.New("invalid archive timeline")
	}
	tiles := make([]byte, len(i.Terrain)*2)
	for j, terrain := range i.Terrain {
		if terrain > 255 || i.Elevation[j] > 255 {
			return errors.New("invalid archive tile")
		}
		tiles[2*j], tiles[2*j+1] = byte(terrain), byte(i.Elevation[j])
	}
	hash := sha256.New()
	meta := io.MultiWriter(w, hash)
	if err := binary.Write(meta, binary.LittleEndian, h); err != nil {
		return err
	}
	if _, err := meta.Write(tiles); err != nil {
		return err
	}

	index := make([]archiveEntry, h.blocks())
	var packed bytes.Buffer
	z := zlib.NewWriter(&packed)
	for b := range index {
		start := b * archiveWindows
		end := min(start+archiveWindows, i.Frames)
		raw, err := t.encodeBlock(start, end)
		if err != nil {
			return fmt.Errorf("archive block %d: %w", b, err)
		}
		z.Reset(&packed)
		if _, err := z.Write(raw); err != nil {
			return err
		}
		if err := z.Close(); err != nil {
			return err
		}
		if packed.Len() > archiveMaxPacked {
			return errors.New("compressed archive block too large")
		}
		index[b] = archiveEntry{
			First: uint32(t.clock[start]), Last: uint32(t.clock[end-1]),
			Packed: uint32(packed.Len()), Raw: uint32(len(raw)), Digest: sha256.Sum256(packed.Bytes()),
		}
		if _, err := packed.WriteTo(w); err != nil {
			return err
		}
	}
	if err := binary.Write(meta, binary.LittleEndian, index); err != nil {
		return err
	}
	_, err := bytes.NewReader(hash.Sum(nil)).WriteTo(w)
	return err
}

// ReadArchive checks the header, map and entire index. Individual payloads
// are read and verified only on demand by At.
func ReadArchive(r io.ReaderAt, size int64) (*Archive, error) {
	var h archiveHeader
	headSize := int64(binary.Size(h))
	if r == nil || size < headSize+sha256.Size {
		return nil, errors.New("missing or truncated archive")
	}
	hash := sha256.New()
	head := io.TeeReader(io.NewSectionReader(r, 0, size), hash)
	if err := binary.Read(head, binary.LittleEndian, &h); err != nil {
		return nil, err
	}
	if !h.valid() {
		return nil, errors.New("unsupported or invalid SAGE archive header")
	}
	n := int(h.Width) * int(h.Height)
	offset := headSize + int64(n)*2
	tail := size - sha256.Size - int64(h.blocks()*binary.Size(archiveEntry{}))
	if tail <= offset {
		return nil, errors.New("truncated archive map or index")
	}
	tiles := make([]byte, 2*n)
	if _, err := io.ReadFull(head, tiles); err != nil {
		return nil, err
	}
	index := make([]archiveEntry, h.blocks())
	footer := io.NewSectionReader(r, tail, size-tail)
	if err := binary.Read(io.TeeReader(footer, hash), binary.LittleEndian, index); err != nil {
		return nil, err
	}
	var want [sha256.Size]byte
	if _, err := io.ReadFull(footer, want[:]); err != nil {
		return nil, err
	}
	if !bytes.Equal(hash.Sum(nil), want[:]) {
		return nil, errors.New("archive header or index checksum mismatch")
	}
	offsets := make([]int64, len(index))
	for b, entry := range index {
		count := min(archiveWindows, int(h.Frames)-b*archiveWindows)
		if entry.Packed == 0 || entry.Packed > archiveMaxPacked || entry.Raw > archiveMaxRaw ||
			entry.Raw < uint32(31+16*(count-1)) || int64(entry.Last)-int64(entry.First) < int64(count-1) ||
			(count == 1 && entry.Last != entry.First) || (b > 0 && entry.First <= index[b-1].Last) {
			return nil, fmt.Errorf("invalid archive index entry %d", b)
		}
		offsets[b] = offset
		offset += int64(entry.Packed)
	}
	if offset != tail {
		return nil, errors.New("archive lengths do not match file size")
	}
	info := Info{
		Width: int(h.Width), Height: int(h.Height), Frames: int(h.Frames),
		FirstMS: int64(index[0].First), LastMS: int64(index[len(index)-1].Last),
		Terrain: make([]uint16, n), Elevation: make([]uint16, n),
	}
	for j := range n {
		info.Terrain[j], info.Elevation[j] = uint16(tiles[2*j]), uint16(tiles[2*j+1])
	}
	return &Archive{reader: r, source: hex.EncodeToString(h.Source[:]), info: info, index: index, offsets: offsets}, nil
}

// At follows Timeline.At's inclusive cutoff. A damaged block yields an
// error, never a stale frame from a neighboring block.
func (a *Archive) At(ms int64) (Frame, bool, error) {
	b := sort.Search(len(a.index), func(i int) bool { return int64(a.index[i].First) > ms }) - 1
	if b < 0 {
		return Frame{}, false, nil
	}
	block, err := a.block(b)
	if err != nil {
		return Frame{}, false, fmt.Errorf("archive block %d: %w", b, err)
	}
	f, ok := block.At(ms)
	f.Window += b * archiveWindows
	return f, ok, nil
}

func (a *Archive) block(b int) (*Timeline, error) {
	a.mu.Lock()
	defer a.mu.Unlock()
	if a.cached != nil && a.cachedID == b {
		return a.cached, nil
	}
	entry := a.index[b]
	packed := make([]byte, entry.Packed)
	if _, err := a.reader.ReadAt(packed, a.offsets[b]); err != nil {
		return nil, err
	}
	if sha256.Sum256(packed) != entry.Digest {
		return nil, errors.New("checksum mismatch")
	}
	buf := bytes.NewReader(packed)
	z, err := zlib.NewReader(buf)
	if err != nil {
		return nil, err
	}
	defer z.Close()
	// Read one extra byte to reject oversized streams and require zlib's
	// own checksum to be consumed. A second stream is also invalid.
	raw := make([]byte, entry.Raw)
	if _, err := io.ReadFull(z, raw); err != nil {
		return nil, err
	}
	var extra [1]byte
	if n, err := z.Read(extra[:]); err != io.EOF || n != 0 || buf.Len() != 0 {
		return nil, errors.New("invalid compressed data or length")
	}
	count := min(archiveWindows, a.info.Frames-b*archiveWindows)
	block, err := decodeArchiveBlock(raw, a.info, entry, count)
	if err != nil {
		return nil, err
	}
	a.cached, a.cachedID = block, b
	return block, nil
}
