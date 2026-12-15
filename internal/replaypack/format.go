// Package replaypack stores observed evidence, never a simulation. A Reader
// holds a private, immutable ReaderAt for one material and authorization.
// Callers own that file and must reauthorize before publishing any result.
package replaypack

import (
	"bytes"
	"compress/zlib"
	"context"
	"crypto/sha256"
	"encoding/binary"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"math"
	"sync"

	"github.com/YJM1024/aoe2-academy/internal/sage"
	"github.com/YJM1024/aoe2-academy/internal/statefeed"
)

const (
	magic        = "SAGEOBS2"
	originSage   = "sage"
	originLegacy = "SAGEOBS1"
	chunkWindows = 8
	maxRaw       = 32 << 20
	maxPacked    = 33 << 20
	maxIndex     = 32 << 20
	maxBlocks    = 150000
	maxFile      = 32 << 30
)

var (
	ErrInvalid  = errors.New("invalid observation package")
	ErrIdentity = errors.New("observation source mismatch")
	ErrRange    = errors.New("invalid game time or interval")
	ErrStale    = errors.New("superseded observation request")
)

type Block struct {
	ID          int    `json:"id"`
	FirstMS     int64  `json:"first_ms"`
	LastMS      int64  `json:"last_ms"`
	Offset      int64  `json:"offset"`
	RawBytes    int64  `json:"raw_bytes"`
	PackedBytes int64  `json:"packed_bytes"`
	SHA256      string `json:"sha256"`
	Window      int    `json:"window"`
	Count       int    `json:"count"`
	Tail        bool   `json:"tail,omitempty"`
}

type Manifest struct {
	SourceSHA256 string  `json:"source_sha256"`
	RootSHA256   string  `json:"root_sha256"`
	Origin       string  `json:"origin"`
	FirstMS      int64   `json:"first_ms"`
	LastMS       int64   `json:"last_ms"`
	RawBytes     int64   `json:"raw_bytes"`
	PackedBytes  int64   `json:"packed_bytes"`
	IndexBytes   int64   `json:"index_bytes"`
	Size         int64   `json:"size"`
	Blocks       []Block `json:"blocks"`
}
type BlockError struct {
	ID              int
	FirstMS, LastMS int64
	Reason          string
}

func (e *BlockError) Error() string {
	return fmt.Sprintf("block %d [%d..%d ms]: %s", e.ID, e.FirstMS, e.LastMS, e.Reason)
}
func (e *BlockError) Unwrap() error         { return ErrInvalid }
func (b Block) failure(reason string) error { return &BlockError{b.ID, b.FirstMS, b.LastMS, reason} }

type Stats struct{ Hits, Misses, Prefetches, Discarded uint64 }
type directory struct {
	Codec    string           `json:"codec"`
	Protocol string           `json:"protocol"`
	Origin   string           `json:"origin"`
	View     string           `json:"view"`
	Clock    string           `json:"clock"`
	Boundary string           `json:"boundary"`
	Header   statefeed.Header `json:"header"`
	Blocks   []Block          `json:"blocks"`
}
type Reader struct {
	r                 io.ReaderAt
	m                 Manifest
	header            statefeed.Header
	mu                sync.Mutex
	epoch, generation uint64
	stats             Stats
	cache             [2]*chunk
}

func (r *Reader) Manifest() Manifest {
	m := r.m
	m.Blocks = append([]Block(nil), m.Blocks...)
	return m
}
func (r *Reader) Header() statefeed.Header {
	var h statefeed.Header
	b, _ := json.Marshal(r.header)
	_ = json.Unmarshal(b, &h)
	return h
}
func (r *Reader) Stats() Stats { r.mu.Lock(); defer r.mu.Unlock(); return r.stats }

func checksum(p []byte) string { v := sha256.Sum256(p); return hex.EncodeToString(v[:]) }
func digest(s string) bool {
	if len(s) != 64 {
		return false
	}
	b, e := hex.DecodeString(s)
	return e == nil && hex.EncodeToString(b) == s
}
func describe(h statefeed.Header, origin string) directory {
	return directory{Codec: "delta-le-zlib/1", Protocol: magic, Origin: origin, View: "spectator", Clock: "game_ms", Boundary: "observations_only", Header: h}
}
func (d directory) manifest(indexBytes, size int64, root []byte) (Manifest, error) {
	h := d.Header
	a := h.Map
	if (d.Origin != originSage && d.Origin != originLegacy) || d.Codec != "delta-le-zlib/1" || d.Protocol != magic || d.Clock != "game_ms" || d.View != "spectator" || d.Boundary != "observations_only" ||
		!digest(h.Digest) || a.Width < 1 || a.Width > 4096 || a.Height < 1 || a.Height > 4096 || len(a.Terrain) != a.Width*a.Height || len(a.Elevation) != len(a.Terrain) ||
		a.Frames < 1 || a.Frames > 1000000 || len(d.Blocks) == 0 || len(d.Blocks) > maxBlocks {
		return Manifest{}, ErrInvalid
	}
	if !validTracks(h, d.Origin) {
		return Manifest{}, ErrInvalid
	}
	m := Manifest{SourceSHA256: h.Digest, Origin: d.Origin, RootSHA256: hex.EncodeToString(root), FirstMS: a.FirstMS, LastMS: a.LastMS, Size: size, IndexBytes: indexBytes, Blocks: d.Blocks}
	windows := 0
	for i, b := range d.Blocks {
		if b.ID != i || b.Offset != 8+m.PackedBytes || b.RawBytes <= 0 || b.RawBytes > maxRaw || b.PackedBytes <= 0 || b.PackedBytes > maxPacked || !digest(b.SHA256) ||
			b.FirstMS < 0 || b.LastMS > math.MaxUint32 || b.Count < 1 || b.Count > chunkWindows || b.LastMS-b.FirstMS < int64(b.Count-1) ||
			(b.Count == 1 && b.LastMS != b.FirstMS) || (i > 0 && b.FirstMS <= d.Blocks[i-1].LastMS) ||
			(b.Tail && (i == 0 || i != len(d.Blocks)-1 || b.Count != 1 || b.Window != -1 || d.Origin != originSage)) ||
			(!b.Tail && b.Window != windows) {
			return Manifest{}, ErrInvalid
		}
		m.PackedBytes += b.PackedBytes
		m.RawBytes += b.RawBytes
		if b.Tail {
			m.LastMS = b.LastMS
		} else {
			windows += b.Count
			if windows == a.Frames && b.LastMS != a.LastMS {
				return Manifest{}, ErrInvalid
			}
		}
	}
	if a.FirstMS != d.Blocks[0].FirstMS || windows != a.Frames || size != m.PackedBytes+indexBytes+48 || size > maxFile {
		return Manifest{}, ErrInvalid
	}
	return m, nil
}

func rootSum(index, length []byte) []byte {
	s := sha256.New()
	s.Write([]byte(magic))
	s.Write(index)
	s.Write(length)
	return s.Sum(nil)
}

// Open checks the complete directory and its exact extent. The root binds
// every block digest; trust in that root must come from outside the file.
func Open(ctx context.Context, r io.ReaderAt, size int64) (*Reader, error) {
	if err := ctx.Err(); err != nil {
		return nil, err
	}
	if r == nil || size < 49 || size > maxFile {
		return nil, ErrInvalid
	}
	var magicBytes [8]byte
	var tail [40]byte
	if _, e := r.ReadAt(magicBytes[:], 0); e != nil || string(magicBytes[:]) != magic {
		return nil, ErrInvalid
	}
	if _, e := r.ReadAt(tail[:], size-40); e != nil {
		return nil, ErrInvalid
	}
	n := int64(binary.LittleEndian.Uint64(tail[:]))
	if n <= 0 || n > maxIndex || n >= size-48 {
		return nil, ErrInvalid
	}
	p := make([]byte, n)
	if _, e := r.ReadAt(p, size-40-n); e != nil || !bytes.Equal(rootSum(p, tail[:8]), tail[8:]) {
		return nil, ErrInvalid
	}
	var d directory
	if json.Unmarshal(p, &d) != nil {
		return nil, ErrInvalid
	}
	canonical, err := json.Marshal(d)
	if err != nil || !bytes.Equal(canonical, p) {
		return nil, ErrInvalid
	}
	m, err := d.manifest(n, size, tail[8:])
	if err != nil {
		return nil, err
	}
	if err = ctx.Err(); err != nil {
		return nil, err
	}
	return &Reader{r: r, m: m, header: d.Header}, nil
}

type stream func(func(statefeed.Header) error, func(statefeed.Frame) error) error

// Build streams a private source. A partial write is never a valid package.
func Build(ctx context.Context, src *sage.Source, w io.Writer) (Manifest, error) {
	if src == nil || !digest(src.Digest) {
		return Manifest{}, ErrIdentity
	}
	return writePackage(ctx, originSage, w, func(begin func(statefeed.Header) error, emit func(statefeed.Frame) error) error {
		return statefeed.Stream(ctx, src, begin, emit)
	})
}
func writePackage(ctx context.Context, origin string, w io.Writer, source stream) (Manifest, error) {
	if err := ctx.Err(); err != nil {
		return Manifest{}, err
	}
	if w == nil {
		return Manifest{}, ErrInvalid
	}
	write := func(p []byte) error {
		if err := ctx.Err(); err != nil {
			return err
		}
		n, e := w.Write(p)
		if e == nil && n != len(p) {
			return io.ErrShortWrite
		}
		return e
	}
	if err := write([]byte(magic)); err != nil {
		return Manifest{}, err
	}
	var d directory
	var raw, packed bytes.Buffer
	z, _ := zlib.NewWriterLevel(&packed, zlib.BestSpeed)
	var block Block
	var prev map[int]reference
	offset := int64(8)
	flush := func() error {
		if block.Count == 0 {
			return nil
		}
		if raw.Len() > maxRaw || len(d.Blocks) >= maxBlocks {
			return ErrInvalid
		}
		packed.Reset()
		z.Reset(&packed)
		if _, err := z.Write(raw.Bytes()); err != nil {
			return err
		}
		if err := z.Close(); err != nil {
			return err
		}
		if packed.Len() > maxPacked || offset+int64(packed.Len()) > maxFile {
			return ErrInvalid
		}
		block.RawBytes = int64(raw.Len())
		block.PackedBytes = int64(packed.Len())
		block.SHA256 = checksum(packed.Bytes())
		if err := write(packed.Bytes()); err != nil {
			return err
		}
		d.Blocks = append(d.Blocks, block)
		offset += block.PackedBytes
		block = Block{}
		raw.Reset()
		prev = nil
		return nil
	}
	begin := func(h statefeed.Header) error {
		if d.Protocol != "" || !digest(h.Digest) {
			return ErrInvalid
		}
		d = describe(h, origin)
		return ctx.Err()
	}
	emit := func(f statefeed.Frame) error {
		if err := ctx.Err(); err != nil {
			return err
		}
		if block.Count == chunkWindows || f.Window == -1 || raw.Len() >= maxRaw/2 {
			if err := flush(); err != nil {
				return err
			}
		}
		if block.Count == 0 {
			block = Block{ID: len(d.Blocks), Offset: offset, Window: f.Window, Tail: f.Window == -1, FirstMS: f.AtMS}
		}
		var err error
		prev, err = encodeFrame(&raw, f, prev)
		if err != nil {
			return err
		}
		block.Count++
		block.LastMS = f.AtMS
		return nil
	}
	if err := source(begin, emit); err != nil {
		return Manifest{}, err
	}
	if err := flush(); err != nil {
		return Manifest{}, err
	}
	p, err := json.Marshal(d)
	if err != nil || len(p) > maxIndex {
		return Manifest{}, ErrInvalid
	}
	length := binary.LittleEndian.AppendUint64(nil, uint64(len(p)))
	root := rootSum(p, length)
	m, err := d.manifest(int64(len(p)), offset+int64(len(p))+40, root)
	if err != nil {
		return Manifest{}, err
	}
	for _, part := range [][]byte{p, length, root} {
		if err := write(part); err != nil {
			return Manifest{}, err
		}
	}
	return m, nil
}
