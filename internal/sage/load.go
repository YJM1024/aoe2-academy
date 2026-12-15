package sage

import (
	"context"
	"fmt"
	"math"
	"slices"

	"github.com/parquet-go/parquet-go"

	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/observation"
)

func number(v parquet.Value) int {
	if v.IsNull() {
		return -1
	}
	return int(v.Int32())
}
func ms(v parquet.Value) int64 {
	if v.IsNull() {
		return -1
	}
	return int64(v.Uint32())
}
func finite(v parquet.Value) bool {
	return !v.IsNull() && v.Float() >= -math.MaxFloat32 && v.Float() <= math.MaxFloat32
}
func decimal(v parquet.Value) *float32 {
	if !finite(v) {
		return nil
	}
	x := v.Float()
	return &x
}

func (s *Source) Load() (*engine.Facts, error) {
	return s.LoadContext(context.Background(), nil)
}

func (s *Source) LoadContext(ctx context.Context, progress func(done, total int64)) (*engine.Facts, error) {
	r, err := s.Observe(ctx, progress)
	if err != nil {
		return nil, err
	}
	return r.Facts, nil
}

type decoder struct {
	src                               *Source
	facts                             *engine.Facts
	report                            *observation.Report
	frames                            map[[2]int]int
	lastPlayerWindow                  map[int]int
	series                            map[string]*series
	history                           map[int][]lifetime
	unknownIssuers, unknownCommands   int
	generations, pointCount, retained int
	progress                          func(int64, int64)
	index                             int

	table           string
	names           []string
	missing         []int
	pad             []int
	scalars         int
	lists           map[int]listColumn
	identityOnly    bool
	signedTimes     []int
	rows            int64
	row, win, order int
	at, previous    int64
	wantTable       string
	wantRow         int
	found           observation.Record
}

func (s *Source) decoder() *decoder {
	x := &engine.Facts{ID: s.Digest, Source: "sage", Tracks: map[string]int64{}, Gaps: []string{
		"无可靠玩家视野，仅供赛后全图复盘。", "保留 maxPop 原值，字段口径未核实，不判定卡人口或失误。",
	}}
	d := &decoder{src: s, facts: x, frames: map[[2]int]int{}, history: map[int][]lifetime{},
		report:           &observation.Report{Facts: x, Format: "sage", Tracks: map[string]observation.Track{}, PlayerRows: map[[2]int]int{}},
		lastPlayerWindow: map[int]int{}, series: map[string]*series{}}
	for _, spec := range tracks {
		d.series[spec.name] = new(series)
	}
	return d
}

// Observe validates source order before the analysis projection sorts any
// events. Progress uses fixed table shares. Cancellation never returns a
// partially usable projection.
func (s *Source) Observe(ctx context.Context, progress func(done, total int64)) (*observation.Report, error) {
	d := s.decoder()
	d.progress = progress
	for i, p := range tables {
		d.index = i
		if err := ctx.Err(); err != nil {
			return nil, err
		}
		if progress != nil {
			progress(int64(i)*1000, int64(len(tables))*1000)
		}
		if p.name != "world" && s.Files[p.name+".parquet"] == "" {
			d.facts.Gaps = append(d.facts.Gaps, "缺少 "+p.name+" 轨道")
			continue
		}
		if err := d.scan(ctx, p); err != nil {
			return nil, err
		}
		if p.name == "world" && d.rows == 0 {
			return nil, d.issue("time", "empty world clock")
		}
		d.facts.Tracks[p.name] = d.rows
		if d.rows == 0 {
			d.facts.Gaps = append(d.facts.Gaps, p.name+" 表无记录")
		}
		d.columnGaps()
	}
	if d.unknownIssuers > 0 {
		note := fmt.Sprintf("%d/%d 条指令无法确认下令者，保留为未知。", d.unknownIssuers, d.facts.Tracks["commands"])
		d.facts.Gaps = append(d.facts.Gaps, note)
		d.fullGap("commands", note)
	}
	if d.unknownCommands > 0 {
		note := fmt.Sprintf("%d/%d 条指令在原表标为 unknowncommand，类型未知。", d.unknownCommands, d.facts.Tracks["commands"])
		d.facts.Gaps = append(d.facts.Gaps, note)
		d.fullGap("commands", note)
	}
	if err := d.summarize(); err != nil {
		return nil, err
	}
	if err := d.facts.Validate(); err != nil {
		return nil, err
	}
	if progress != nil {
		progress(int64(len(tables))*1000, int64(len(tables))*1000)
	}
	if err := ctx.Err(); err != nil {
		return nil, err
	}
	return d.report, nil
}

func (d *decoder) read(r parquet.Row) error {
	d.win, d.at = -1, -1
	switch d.table {
	case "world":
		d.win, d.at = number(r[0]), ms(r[1])
		if d.win != len(d.facts.Clock) {
			return d.issue("sage:windowId", "nonconsecutive world window")
		}
		if d.at < 0 || d.win > 0 && d.at <= d.previous {
			return d.issue("time", "missing or non-increasing clock")
		}
		d.facts.Clock = append(d.facts.Clock, d.at)
	case "players", "entities":
		d.win = number(r[0])
		if d.win < 0 || d.win >= len(d.facts.Clock) {
			return d.issue("sage:windowId", "unknown window")
		}
		d.at = d.facts.Clock[d.win]
		if d.row > 1 && d.at < d.previous {
			return d.issue("sage:windowId", "window out of order")
		}
	case "events", "commands", "fow":
		d.at = ms(r[0])
		if d.table != "fow" && d.at >= 0 {
			// The enclosing world window is a diagnostic locator only.
			w, _ := slices.BinarySearch(d.facts.Clock, d.at)
			if w < len(d.facts.Clock) {
				d.win = w
			}
		}
		if d.at < 0 || d.row > 1 && d.at < d.previous {
			return d.issue(d.names[0], "missing or decreasing time")
		}
	}
	d.order++
	if d.row == 1 || d.at != d.previous {
		d.order = 1
	}
	d.previous = d.at
	for _, idx := range d.signedTimes {
		if !r[idx].IsNull() && r[idx].Int32() < 0 {
			if d.table != "entities" {
				d.at = -1
			}
			return d.issue(d.names[idx], "negative game time")
		}
	}
	var gen int
	switch d.table {
	case "players":
		if err := d.player(r); err != nil {
			return err
		}
	case "events", "commands":
		if err := d.event(r); err != nil {
			return err
		}
	case "entities":
		if d.identityOnly {
			_, err := d.identity(r)
			return err
		}
		var err error
		gen, err = d.entity(r)
		if err != nil {
			return err
		}
	case "map", "fow":
		for j, v := range r {
			if v.IsNull() {
				return d.issue(d.names[j], "missing tile field")
			}
		}
		offset := 0
		if d.table == "fow" {
			offset = 1
		}
		for j := offset; j < offset+2; j++ {
			if r[j].Int32() < 0 || r[j].Int32() >= 4096 {
				return d.issue(d.names[j], "invalid tile coordinate")
			}
		}
	}
	if d.wantRow == d.row && d.wantTable == d.table {
		d.found = d.record(r, gen)
		return errFound
	}
	key := d.table
	switch key {
	case "map":
		key = "terrain"
	case "fow":
		key = "fow_mask"
	}
	d.hit(key)
	if d.pointCount > 2_000_000 || d.retained > 4_000_000 {
		return d.issue("", "observation index limit exceeded")
	}
	if len(d.report.Gaps) > maxGaps {
		return d.issue("", "too many gaps")
	}
	return nil
}

func (d *decoder) frame(side int) *engine.Frame {
	key := [2]int{d.win, side}
	if i, ok := d.frames[key]; ok {
		return &d.facts.Frames[i]
	}
	d.frames[key] = len(d.facts.Frames)
	d.retained++
	d.facts.Frames = append(d.facts.Frames, engine.Frame{Side: side, Window: d.win, At: d.at})
	return &d.facts.Frames[len(d.facts.Frames)-1]
}

func (d *decoder) player(r parquet.Row) error {
	side := number(r[1])
	if side < 0 {
		return d.issue("id", "missing or invalid player")
	}
	key := [2]int{d.win, side}
	if _, dup := d.report.PlayerRows[key]; dup {
		return d.issue("id", "duplicate player")
	}
	d.report.PlayerRows[key] = d.row
	first := 0
	if previous, ok := d.lastPlayerWindow[side]; ok {
		first = previous + 1
	}
	d.playerGap(side, first, d.win-1)
	d.lastPlayerWindow[side] = d.win
	if side == 0 {
		return nil
	}
	f := d.frame(side)
	fields := []**float32{&f.Age, &f.Population, &f.MaxPopRaw, &f.Civilian, &f.Military, &f.Food, &f.Wood, &f.Gold, &f.Stone}
	for j, v := range fields {
		*v = decimal(r[j+2])
		if *v == nil {
			d.gap("players", d.names[j+2]+" 缺测")
		}
	}
	return nil
}

func (d *decoder) event(r parquet.Row) error {
	if r[1].IsNull() || len(r[1].ByteArray()) > 128 {
		return d.issue("sage:modelType", "missing or invalid model")
	}
	ev := engine.Event{At: d.at, Source: d.table, Row: d.row, Kind: r[1].String()}
	if d.table == "events" {
		ev.Side, ev.Entity, ev.Object, ev.Tech = number(r[3]), number(r[4]), number(r[5]), number(r[6])
		ev.X, ev.Y = decimal(r[7]), decimal(r[8])
		if !r[2].IsNull() && (ev.Kind == "lifeCycle" || ev.Kind == "techStatus" || ev.Kind == "garrison") {
			if len(r[2].ByteArray()) > 128 {
				return d.issue("tag", "invalid event tag")
			}
			ev.Tag = r[2].String()
		}
	} else {
		if ev.Kind == "unknowncommand" {
			d.unknownCommands++
		}
		ev.Side = number(r[2])
		if ev.Side <= 0 || ev.Side > 8 {
			d.unknownIssuers++
			ev.Side = -1
		}
		ev.X, ev.Y = decimal(r[3]), decimal(r[4])
		if ev.X != nil && ev.Y != nil && *ev.X >= 0 && *ev.Y >= 0 {
			d.hit("command_target")
		}
		for _, v := range r[d.scalars:] {
			list := d.lists[v.Column()]
			if list.name != "unitIds.list.element" {
				continue
			}
			if !v.IsNull() {
				ev.Units = append(ev.Units, number(v))
			} else if v.DefinitionLevel() == list.emptyLevel {
				ev.Units = []int{}
			}
		}
	}
	d.retained += 1 + len(ev.Units)
	d.facts.Events = append(d.facts.Events, ev)
	return nil
}
