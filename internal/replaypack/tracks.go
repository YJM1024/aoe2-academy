package replaypack

import (
	"reflect"

	"github.com/YJM1024/aoe2-academy/internal/statefeed"
)

// The schema is part of SAGEOBS2. Missing data is an explicit empty track,
// never an omitted directory entry or a claim of player visibility.
var trackSources = map[string]string{
	"world": "world", "players": "players", "commands": "commands", "command_target": "commands",
	"events": "events", "entities": "entities", "position": "entities", "action": "entities",
	"action_start": "entities", "action_stop": "entities", "interruption": "entities", "facing": "entities",
	"terrain": "map", "visibility": "fow", "fow_mask": "fow",
}

func validTracks(h statefeed.Header, origin string) bool {
	if origin == originLegacy {
		return reflect.DeepEqual(h.Report, legacyInfo(h.Digest, h.Map).Report)
	}
	t := h.Report.Tracks
	if h.Report.Format != "sage" || len(t) != len(trackSources) || t["world"].Samples != int64(h.Map.Frames) || t["world"].FirstMS != h.Map.FirstMS || t["world"].LastMS != h.Map.LastMS || t["terrain"].Samples != int64(len(h.Map.Terrain)) || t["visibility"].Samples != 0 {
		return false
	}
	for name, source := range trackSources {
		v := t[name]
		if v.Source != source || v.Precision == "" || v.Samples < 0 || v.Samples > 100000000 {
			return false
		}
		if name == "terrain" || v.Samples == 0 {
			if len(v.Segments) != 0 || v.FirstMS != -1 || v.LastMS != -1 {
				return false
			}
			continue
		}
		if len(v.Segments) == 0 || v.Segments[0].FirstMS != v.FirstMS || v.Segments[len(v.Segments)-1].LastMS != v.LastMS {
			return false
		}
		var samples int64
		end := int64(-1)
		for _, seg := range v.Segments {
			if seg.FirstMS <= end || seg.LastMS < seg.FirstMS || seg.Samples < 1 || seg.Samples > v.Samples {
				return false
			}
			samples += seg.Samples
			end = seg.LastMS
		}
		if samples != v.Samples {
			return false
		}
	}
	return true
}
