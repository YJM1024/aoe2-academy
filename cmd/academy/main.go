// Command academy emits JSON reports or portable NDJSON facts.
package main

import (
	"compress/gzip"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"os"
	"strconv"

	"github.com/YJM1024/aoe2-academy/internal/academy"
	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/exchange"
)

const help = `帝国学院 · 单局分析
academy <操作> [-store outputs/phase1] [选项]
  inspect    -source <普通录像、SAGE 目录或 ZIP>
  pack       -source <SAGE 目录或 ZIP> -out <新文件.aoeobs>
  catalog    -h 查看赛事、天梯、系列赛和同水平对照用法
  batch      [-store 目录] [-retry | -resume] <路径>...
  import     -source <SAGE目录、ZIP 或 .aoe2record>
  list
  report     -match <ID>
  study      -match <ID> [-block-ms 10000] [-fresh] [-section summary|all|blocks|behaviors|features|tactics]
  cohort     [-bin-ms 5000]
  review-queue -match <ID> [-section summary|all] [-point <待查 ID> -pad 毫秒] [-fresh]
  blind      -match <ID> -seed <预定种子> -kind <问题> -side <玩家> [-count 8] [-window-ms 30000] [-pad 5000] [-labels answers.csv]
  metrics    -match <ID>
  audit      -match <ID>
  profile    -match <ID>
  revise     -source match.ndjson
  export     -match <ID> [-gzip] > match.ndjson
  analyze    -source match.ndjson [-point <ID>]
  points     -match <ID> [-kind dual_range] [-side 2] [-min 0]
  samples    -match <ID>
  site       -match <ID> -side 2 -entity 2737
  clip       -match <ID> -point <ID> [-pad 5000]
  plan       -match <ID> [-budget 字节] [-min 0] [-question 问题]
  explain    -match <ID> [-mode point|overview|preview] [-point <ID>] [-question 问题] [-budget 字节]
  rebuild    -match <ID>
  recording  -match <ID>
  facts      -match <ID>
所有时刻使用游戏毫秒。解释为离线模拟，仅支持赛后观战视角。`

func main() {
	if e := run(os.Args[1:], os.Stdout); e != nil {
		if errors.Is(e, academy.ErrMissing) {
			e = errors.New("没有匹配的比赛版本或轨道")
		}
		fmt.Fprintln(os.Stderr, e)
		os.Exit(1)
	}
}
func run(args []string, out io.Writer) error {
	if len(args) == 0 || args[0] == "help" || args[0] == "--help" || args[0] == "-h" {
		_, e := fmt.Fprintln(out, help)
		return e
	}
	if args[0] == "catalog" {
		return catalogCommand(args, out)
	}
	if args[0] == "batch" {
		return batchCommand(args, out)
	}
	if args[0] == "blind" {
		return blindCommand(args, out)
	}
	if args[0] == "inspect" || args[0] == "pack" {
		return observationCommand(args, out)
	}
	flags := flag.NewFlagSet(args[0], flag.ContinueOnError)
	width := flags.Int64("block-ms", 10000, "逻辑块宽度，游戏毫秒")
	bin := flags.Int64("bin-ms", 5000, "聚类的持续时间桶宽")
	fresh := flags.Bool("fresh", false, "不读取或写入战术投影缓存")
	section := flags.String("section", "summary", "投影范围")
	root := flags.String("store", "outputs/phase1", "本地目录")
	source := flags.String("source", "", "输入路径")
	compress := flags.Bool("gzip", false, "压缩导出的事实文件")
	match := flags.String("match", "", "比赛 ID")
	point := flags.String("point", "", "候选 ID")
	mode := flags.String("mode", "point", "模拟任务种类")
	question := flags.String("question", "", "问题标签")
	budget := flags.Int("budget", 2<<20, "允许的最大事实卡字节数")
	side := flags.String("side", "", "玩家编号，-1 表示未知")
	entity := flags.Int("entity", 0, "建筑编号")
	kind := flags.String("kind", "", "候选类型")
	priority := flags.Int("min", 0, "最低优先级")
	pad := flags.Int64("pad", 5000, "前后文毫秒数")
	if e := flags.Parse(args[1:]); e != nil {
		return e
	}
	if flags.NArg() != 0 {
		return fmt.Errorf("unexpected argument: %s", flags.Arg(0))
	}
	op := args[0]
	if *compress && op != "export" {
		return errors.New("-gzip 仅适用于 export")
	}
	if op != "cohort" && op != "import" && op != "list" && op != "analyze" && op != "revise" && *match == "" {
		return errors.New("需要 -match，见 academy help")
	}
	if (op == "import" || op == "analyze" || op == "revise") && *source == "" {
		return errors.New("需要 -source")
	}
	emit := func(value any, err error) error {
		if err != nil {
			return err
		}
		enc := json.NewEncoder(out)
		enc.SetEscapeHTML(false)
		return enc.Encode(value)
	}
	if op == "analyze" || op == "revise" {
		f, err := os.Open(*source)
		if err != nil {
			return err
		}
		defer f.Close()
		x, err := exchange.Read(f)
		if err != nil {
			return err
		}
		if op == "revise" {
			svc, err := academy.Open(*root)
			if err != nil {
				return err
			}
			defer svc.Close()
			return emit(svc.Evaluate(x))
		}
		r, err := engine.Analyze(x)
		if err != nil {
			return err
		}
		if *point == "" {
			return emit(r, nil)
		}
		c, err := r.Find(*point)
		if err != nil {
			return err
		}
		return emit(x.Clip(c, *pad))
	}
	db, e := academy.Open(*root)
	if e != nil {
		return e
	}
	defer db.Close()
	switch op {
	case "review-queue":
		if *section != "summary" && *section != "all" || *section == "all" && *point != "" {
			return errors.New("review-queue 只接受 summary、all 或单个 -point")
		}
		if *pad < 0 || *pad > 120000 {
			return errors.New("补查范围必须在 0 到 120000 游戏毫秒之间")
		}
		queue, err := db.ReviewQueue(*match, *width, !*fresh)
		if err != nil {
			return err
		}
		if *point != "" {
			return emit(queue.Clip(*point, *pad))
		}
		if *section == "all" {
			return emit(queue.Queue, nil)
		}
		return emit(map[string]any{"Match": queue.Queue.Match, "Version": queue.Queue.Version, "View": queue.Queue.View, "Provider": queue.Queue.Provider, "Mock": queue.Queue.Mock, "Counts": queue.Queue.Counts, "Limits": queue.Queue.Limits}, nil)
	case "cohort":
		groups, err := db.Cohort(*bin)
		return emit(struct {
			BinMS  int64
			Groups []academy.Group
		}{*bin, groups}, err)
	case "study":
		result, err := db.Study(*match, *width, !*fresh)
		if err != nil {
			return err
		}
		switch *section {
		case "all":
			return emit(result, nil)
		case "blocks":
			return emit(result.Blocks, nil)
		case "behaviors":
			return emit(result.Behaviors, nil)
		case "features":
			return emit(result.Features, nil)
		case "tactics":
			return emit(result.Tactics, nil)
		case "summary":
			return emit(map[string]any{"Match": result.Match, "Version": result.Version, "BlockMS": result.BlockMS, "Blocks": len(result.Blocks), "Features": len(result.Features.Definitions), "Points": len(result.Features.Points), "Counts": result.Tactics.Counts, "Mock": result.Tactics.Mock, "Limits": result.Tactics.Limits, "ReviewedPatterns": result.Tactics.ReviewedPatterns, "UnlinkedActions": result.Tactics.UnlinkedActions}, nil)
		default:
			return errors.New("unknown study section")
		}
	case "audit", "metrics":
		x, err := db.Facts(*match)
		if err != nil {
			return err
		}
		r, err := db.Report(*match)
		if err != nil {
			return err
		}
		if op == "metrics" {
			return emit(engine.Metrics(x, r), nil)
		}
		return emit(engine.Verify(x, r))
	case "profile":
		x, e := db.Facts(*match)
		if e != nil {
			return e
		}
		return emit(engine.Profiles(x), nil)
	case "export":
		if *compress {
			w := gzip.NewWriter(out)
			err := db.Export(*match, w)
			return errors.Join(err, w.Close())
		}
		return db.Export(*match, out)
	case "clip":
		return emit(db.Clip(*match, *point, *pad))
	case "list":
		return emit(db.List())
	case "import":
		m, e := db.Import(*source)
		if e != nil {
			return e
		}
		return emit(struct {
			ID                        string
			ReusedFacts, ReusedReport bool
			Summary                   engine.Summary
		}{m.ID, m.ReusedFacts, m.ReusedReport, m.Report.Summary}, nil)
	case "facts":
		return emit(db.Facts(*match))
	case "site":
		player, err := strconv.Atoi(*side)
		if err != nil || player <= 0 || *entity <= 0 {
			return errors.New("需要正整数 -side 和 -entity")
		}
		facts, err := db.Facts(*match)
		if err != nil {
			return err
		}
		track := facts.SiteTrack(player, *entity)
		if len(track) == 0 {
			return errors.New("没有该玩家建筑的状态观测")
		}
		return emit(track, nil)
	case "recording":
		return emit(db.Recording(*match))
	case "rebuild":
		return emit(db.Rebuild(*match))
	case "plan":
		return emit(db.Plan(*match, *question, *priority, *budget))
	case "explain":
		return emit(db.Explain(*match, *mode, *point, *question, *budget))
	case "points", "report", "samples":
		r, e := db.Report(*match)
		if e != nil {
			return e
		}
		if op == "report" {
			return emit(r.Summary, nil)
		}
		if op == "samples" {
			return emit(r.Samples, nil)
		}
		var player int
		if *side != "" {
			player, e = strconv.Atoi(*side)
			if e != nil {
				return e
			}
		}
		points := []engine.Candidate{}
		for _, p := range r.Candidates {
			if (*side == "" || player == p.Side) && (*kind == "" || p.Kind == *kind) && p.Priority >= *priority {
				points = append(points, p)
			}
		}
		return emit(points, nil)
	default:
		return fmt.Errorf("未知操作 %q，见 academy help", op)
	}
}
