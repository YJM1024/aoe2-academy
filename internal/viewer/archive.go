package viewer

import (
	"bytes"
	"errors"
	"fmt"
	"io"
	"os"

	"github.com/YJM1024/aoe2-academy/internal/academy"
	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/playback"
)

// Snapshot the compressed bytes once, like the static web bundle. Neither
// replacing the file nor removing the source directory can affect an open
// review. Only the requested block is expanded by playback.Archive.
func loadArchive(path string) (*review, error) {
	const limit = academy.ViewerArchiveLimit
	st, err := os.Stat(path)
	if err != nil {
		return nil, err
	}
	if !st.Mode().IsRegular() || st.Size() > limit {
		return nil, errors.New("expected a regular observation archive up to 128 MiB")
	}
	f, err := os.Open(path)
	if err != nil {
		return nil, err
	}
	defer f.Close()
	b, err := io.ReadAll(io.LimitReader(f, limit+1))
	if err != nil {
		return nil, err
	}
	if int64(len(b)) != st.Size() {
		return nil, errors.New("observation archive changed during read")
	}
	a, err := playback.ReadArchive(bytes.NewReader(b), int64(len(b)))
	if err != nil {
		return nil, err
	}
	info := a.Info()
	m := match{
		ID: a.SourceSHA256(), Source: "archive", Title: "全图观测回放",
		Subtitle: fmt.Sprintf("独立观测包 · %d 个观测时刻", info.Frames),
		FirstMS:  info.FirstMS, LastMS: info.LastMS,
		Map:     &terrain{info.Width, info.Height, info.Terrain, info.Elevation},
		Players: []player{}, Events: []event{},
		Limits: []string{"只含 SAGE 地图与旁观者实体观测。没有指令、经济读数、玩家视野或战术结论。", "时间落在两个观测之间时显示上一次观测。间隔内的移动、动作和路径未知。"},
	}
	return &review{match: m, metrics: []engine.MetricDomain{}, features: map[string]eventFeatures{},
		at: func(ms int64) (frame, error) {
			v, ok, err := a.At(ms)
			if err != nil {
				return frame{}, err
			}
			if !ok || ms > info.LastMS {
				return frame{}, errors.New("outside observation range")
			}
			return frame{AtMS: v.AtMS, Entities: v.Entities, Players: []reading{}}, nil
		}}, nil
}
