package ingest

import (
	"archive/zip"
	"bytes"
	"cmp"
	"context"
	"encoding/binary"
	"errors"
	"fmt"
	"hash/crc32"
	"io"
	"os"
	"path/filepath"
	"slices"
	"strings"
)

const maxEntries = 128

// Preserve the existing diagnostic while allowing callers to classify it.
type oversizedEntry struct{}

func (oversizedEntry) Error() string { return "oversized ZIP entry" }
func (oversizedEntry) Unwrap() error { return ErrLimit }

func (s *Source) unpack(ctx context.Context, dst *os.Root, f *os.File, size int64, progress func(int64, int64)) error {
	// Bind the transport receipt to the bytes we actually unpack. The private
	// ZIP is temporary and never becomes a second archived copy of the data.
	const tmp = ".transport"
	sum, err := writeSnapshot(ctx, dst, tmp, f, size, func(n, total int64) {
		if progress != nil {
			progress(n, 2*total)
		}
	})
	if err != nil {
		return err
	}
	s.TransportSHA256 = sum
	input, err := dst.Open(tmp)
	if err != nil {
		return err
	}
	err = s.readZIP(ctx, dst, input, size, progress)
	closeErr := input.Close()
	if err != nil {
		return err
	}
	if closeErr != nil {
		return closeErr
	}
	return dst.Remove(tmp)
}

func (s *Source) readZIP(ctx context.Context, dst *os.Root, input *os.File, size int64, progress func(int64, int64)) error {
	z, err := boundedZIP(input, size)
	if err != nil {
		return err
	}
	var done, total int64
	seen := map[string]bool{}
	for _, e := range z.File {
		key := strings.ToLower(e.Name)
		if !filepath.IsLocal(e.Name) || strings.ContainsAny(e.Name, "\x00\\/:") ||
			e.Name == "." || !e.Mode().IsRegular() || seen[key] || e.Flags&1 != 0 ||
			(e.Method != zip.Store && e.Method != zip.Deflate) {
			return ErrFormat
		}
		seen[key] = true
		if strings.EqualFold(filepath.Ext(e.Name), ".aoe2record") {
			if len(z.File) != 1 {
				return fmt.Errorf("%w: recording ZIP must contain exactly one file", ErrFormat)
			}
			s.Format = "recording"
			if e.UncompressedSize64 > maxRecording {
				return oversizedEntry{}
			}
		}
		if e.UncompressedSize64 > uint64(maxBytes-total) {
			return oversizedEntry{}
		}
		total += int64(e.UncompressedSize64)
	}
	for _, e := range z.File {
		if err := ctx.Err(); err != nil {
			return err
		}
		name := e.Name
		if s.Format == "recording" {
			name = matchFile
		}
		r, err := e.Open()
		if err != nil {
			return fmt.Errorf("%w: %w", ErrFormat, err)
		}
		// archive/zip allows a zero central CRC to mean "absent". For
		// material identity we always compare it, including a real zero CRC.
		crc := crc32.NewIEEE()
		data := io.TeeReader(r, crc)
		report := func(n, _ int64) {
			if progress != nil && total > 0 {
				progress(size+(done+n)*size/total, 2*size)
			}
		}
		if name == matchFile || slices.Contains(tableNames, name) {
			err = s.save(ctx, dst, name, data, int64(e.UncompressedSize64), report)
		} else {
			// Auxiliary files in a state ZIP are never extracted or trusted.
			_, err = transfer(ctx, io.Discard, data, int64(e.UncompressedSize64), report)
		}
		r.Close()
		if ctx.Err() != nil {
			return ctx.Err()
		}
		if err != nil {
			return fmt.Errorf("%w: %w", ErrIntegrity, err)
		}
		if e.CRC32 != crc.Sum32() {
			return ErrIntegrity
		}
		done += int64(e.UncompressedSize64)
	}
	return nil
}

// Reject split or oversized central directories before archive/zip allocates
// entries. This profile fits entirely in a single classic ZIP directory.
// An entry's local path and method must agree with the central directory,
// even though only canonical names can ever be written to disk.
func boundedZIP(r io.ReaderAt, size int64) (*zip.Reader, error) {
	const endSize = 22
	tail := make([]byte, min(size, 65535+endSize))
	if _, err := r.ReadAt(tail, size-int64(len(tail))); err != nil {
		return nil, err
	}
	i := bytes.LastIndex(tail, []byte("PK\x05\x06"))
	if i < 0 || len(tail)-i < endSize {
		return nil, ErrFormat
	}
	end := tail[i:]
	le := binary.LittleEndian
	count := le.Uint16(end[10:])
	length := int64(le.Uint32(end[12:]))
	offset := int64(le.Uint32(end[16:]))
	if count > maxEntries {
		return nil, ErrLimit
	}
	if count == 0 || le.Uint32(end[4:]) != 0 || le.Uint16(end[8:]) != count ||
		int(le.Uint16(end[20:])) != len(end)-endSize || offset+length != size-int64(len(end)) {
		return nil, ErrFormat
	}
	// The declared count alone is insufficient. archive/zip can continue
	// past that count, so first traverse the bounded directory ourselves.
	type member struct {
		start int64
		index int
	}
	members := make([]member, count)
	pos := offset
	for i := range members {
		var central [46]byte
		if _, err := r.ReadAt(central[:], pos); err != nil || string(central[:4]) != "PK\x01\x02" ||
			le.Uint16(central[34:]) != 0 {
			return nil, ErrFormat
		}
		members[i] = member{int64(le.Uint32(central[42:])), i}
		pos += 46 + int64(le.Uint16(central[28:])) + int64(le.Uint16(central[30:])) + int64(le.Uint16(central[32:]))
	}
	if pos != offset+length {
		return nil, ErrFormat
	}
	z, err := zip.NewReader(r, size)
	if err != nil {
		return nil, errors.Join(ErrFormat, err)
	}
	if len(z.File) != int(count) {
		return nil, ErrFormat
	}
	// A hidden extra local entry, a prefixed executable or overlapping
	// entries must not pass for a single recording, even with a valid CRC.
	slices.SortFunc(members, func(a, b member) int { return cmp.Compare(a.start, b.start) })
	if members[0].start != 0 {
		return nil, ErrFormat
	}
	for i, m := range members {
		at, e := m.start, z.File[m.index]
		next := offset
		if i+1 < len(members) {
			next = members[i+1].start
		}
		local := make([]byte, 30+len(e.Name))
		if _, err := r.ReadAt(local, at); err != nil || string(local[:4]) != "PK\x03\x04" ||
			le.Uint16(local[6:]) != e.Flags || le.Uint16(local[8:]) != e.Method ||
			int(le.Uint16(local[26:])) != len(e.Name) || string(local[30:]) != e.Name {
			return nil, ErrFormat
		}
		data := at + int64(len(local)) + int64(le.Uint16(local[28:]))
		if data > next || e.CompressedSize64 > uint64(next-data) {
			return nil, ErrFormat
		}
		end := data + int64(e.CompressedSize64)
		check := local[14:26]
		if e.Flags&8 != 0 {
			// A streaming writer can use a data descriptor with or without
			// a four-byte signature in place of the local sizes and CRC.
			if next-end != 12 && next-end != 16 {
				return nil, ErrFormat
			}
			check = make([]byte, next-end)
			if _, err := r.ReadAt(check, end); err != nil {
				return nil, ErrFormat
			}
			if len(check) == 16 {
				if string(check[:4]) != "PK\x07\x08" {
					return nil, ErrFormat
				}
				check = check[4:]
			}
		} else if next != end {
			return nil, ErrFormat
		}
		if le.Uint32(check) != e.CRC32 || le.Uint32(check[4:]) != e.CompressedSize || le.Uint32(check[8:]) != e.UncompressedSize {
			return nil, ErrIntegrity
		}
	}
	return z, nil
}
