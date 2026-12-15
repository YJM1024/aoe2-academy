package main

import (
	"encoding/json"
	"errors"
	"flag"
	"io"
	"os"
	"path/filepath"

	"github.com/YJM1024/aoe2-academy/internal/academy"
)

const catalogHelp = `帝国学院 · 本地比赛检索与对照
academy catalog [-store outputs/phase1] [-metadata matches.csv] [选项]
  -mode search  可组合 -type tournament|ladder -series 系列ID -map 地图代号
                -build 构建号 -player 选手代号 -band 分段 -civ 文明
  -mode series  -metadata matches.csv -series 系列ID
  -mode peers   -metadata matches.csv -match 来源ID -side 席位 -metric 指标键
无清单时可按录像头构建和地图编号检索。提供清单后只查列出的比赛与席位。
清单格式、指标和限制见 docs/architecture/catalog.md。
`

func catalogCommand(args []string, out io.Writer) error {
	var q academy.CatalogQuery
	flags := flag.NewFlagSet("catalog", flag.ContinueOnError)
	flags.SetOutput(io.Discard)
	root := flags.String("store", "outputs/phase1", "本地目录")
	file := flags.String("metadata", "", "本地比赛清单")
	flags.StringVar(&q.Mode, "mode", "search", "查询模式")
	flags.StringVar(&q.Type, "type", "", "比赛类型")
	flags.StringVar(&q.Series, "series", "", "系列赛代号")
	flags.StringVar(&q.Map, "map", "", "地图代号")
	flags.StringVar(&q.Build, "build", "", "构建号")
	flags.StringVar(&q.Player, "player", "", "选手代号")
	flags.StringVar(&q.Band, "band", "", "分段")
	flags.StringVar(&q.Civ, "civ", "", "文明")
	flags.StringVar(&q.Match, "match", "", "来源 ID")
	flags.IntVar(&q.Side, "side", 0, "目标席位")
	flags.StringVar(&q.Metric, "metric", "", "指标键")
	err := flags.Parse(args[1:])
	if errors.Is(err, flag.ErrHelp) {
		_, err = io.WriteString(out, catalogHelp)
		return err
	}
	// An explicitly empty scope must never fall back to the entire store.
	invalid := err != nil || flags.NArg() != 0
	flags.Visit(func(f *flag.Flag) {
		if f.Value.String() == "" || (f.Name == "side" && q.Side == 0) {
			invalid = true
		}
	})
	if invalid {
		return errors.New("比赛查询参数无效，见 academy catalog -h")
	}
	var metadata io.Reader
	if *file != "" {
		info, err := os.Stat(*file)
		if err != nil || !info.Mode().IsRegular() {
			return errors.New("比赛清单必须是可读的普通文件")
		}
		f, err := os.Open(*file)
		if err != nil {
			return errors.New("无法读取比赛清单")
		}
		defer f.Close()
		metadata = f
	}
	if info, err := os.Stat(filepath.Join(*root, "academy.sqlite")); err != nil || !info.Mode().IsRegular() {
		return errors.New("需要已导入的比赛库")
	}
	s, err := academy.Open(*root)
	if err != nil {
		return errors.New("无法打开比赛库")
	}
	defer s.Close()
	result, err := s.Catalog(q, metadata)
	if err != nil {
		return err
	}
	return json.NewEncoder(out).Encode(result)
}
