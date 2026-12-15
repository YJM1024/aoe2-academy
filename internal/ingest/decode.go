package ingest

import (
	"context"
	"fmt"
	"sort"

	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/recording"
	"github.com/YJM1024/aoe2-academy/internal/sage"
)

const Version = "sage-de-4"
const LegacyVersion = "sage-de-3"

func (s *Source) Decode() (*engine.Facts, *recording.Report, error) {
	return s.DecodeContext(context.Background(), nil)
}

func (s *Source) Load() (*engine.Facts, error) {
	return s.load(context.Background(), nil)
}

func (s *Source) load(ctx context.Context, progress func(int64, int64)) (*engine.Facts, error) {
	if s.Format != "sage" {
		return nil, ErrFormat
	}
	if err := s.VerifyContext(ctx); err != nil {
		return nil, err
	}
	return (&sage.Source{Digest: s.Digest, Files: s.Files}).LoadContext(ctx, progress)
}

func (s *Source) DecodeContext(ctx context.Context, progress func(done, total int64)) (*engine.Facts, *recording.Report, error) {
	if s.Format == "sage" {
		x, err := s.load(ctx, progress)
		return x, nil, err
	}
	if err := s.VerifyContext(ctx); err != nil {
		return nil, nil, err
	}
	src, err := openDirectory(s.Root)
	if err != nil {
		return nil, nil, err
	}
	defer src.Close()
	info, err := src.Lstat(matchFile)
	if err != nil {
		return nil, nil, err
	}
	f, e := openRegular(src.OpenFile, matchFile, info)
	if e != nil {
		return nil, nil, e
	}
	defer f.Close()
	size := info.Size()
	reader := &countedReader{ctx: ctx, r: f, total: 2 * size, progress: progress}
	rec, e := recording.ParseContext(ctx, reader)
	if e != nil {
		if ctx.Err() != nil {
			return nil, nil, ctx.Err()
		}
		return nil, nil, fmt.Errorf("%w: %w", ErrFormat, e)
	}
	if rec.SourceSHA256 != s.RecordingSHA256 {
		return nil, nil, ErrIntegrity
	}
	x := &engine.Facts{ID: s.Digest, Source: s.Format, Tracks: map[string]int64{"commands": int64(len(rec.Timeline))},
		Gaps: []string{"仅解析指令与时钟前缀。无重演、队列状态、经济、行动结果和玩家视野。"}}
	if !recording.SupportsStream(rec.Build, rec.SaveCode) {
		delete(x.Tracks, "commands")
		x.Gaps[0] = "仅核验头部，构建或存档码未验证。指令、时钟与状态未知。"
	}
	counts := map[string]int{}
	for _, g := range rec.Gaps {
		counts[g.Reason]++
	}
	var labels []string
	for reason, n := range counts {
		labels = append(labels, fmt.Sprintf("%s (%d)", reason, n))
	}
	sort.Strings(labels)
	x.Gaps = append(x.Gaps, labels...)
	for i, v := range rec.Timeline {
		if i%512 == 0 {
			if progress != nil {
				progress(size+size*int64(i)/int64(len(rec.Timeline)), 2*size)
			}
			if err := ctx.Err(); err != nil {
				return nil, nil, err
			}
		}
		ev := engine.Event{Source: "commands", Kind: v.Kind, Row: i + 1, Side: int(v.Slot), At: int64(v.TimeMS)}
		ev.ByteOffset, ev.ByteLength, ev.BuildingID = v.Offset, v.Length, v.BuildingID
		if v.TechID != nil {
			ev.Tech = int(*v.TechID)
		}
		if ev.Side <= 0 || ev.Side > 8 {
			ev.Side = -1
		}
		if v.Position != nil {
			ev.X = &v.Position[0]
			ev.Y = &v.Position[1]
		}
		x.Events = append(x.Events, ev)
	}
	x.CommandEnd = int64(rec.ClockMS)
	if progress != nil {
		progress(2*size, 2*size)
	}
	if err := ctx.Err(); err != nil {
		return nil, nil, err
	}
	return x, &rec, nil
}
