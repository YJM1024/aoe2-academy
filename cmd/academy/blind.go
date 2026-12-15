package main

import (
	"encoding/csv"
	"encoding/json"
	"errors"
	"flag"
	"io"
	"os"
	"slices"
	"strconv"
	"unicode/utf8"

	"github.com/YJM1024/aoe2-academy/internal/academy"
	"github.com/YJM1024/aoe2-academy/internal/engine"
)

func readAnswers(input io.Reader) ([]engine.BlindAnswer, error) {
	src := &io.LimitedReader{R: input, N: (1 << 20) + 1}
	r := csv.NewReader(src)
	header, err := r.Read()
	if err != nil || !slices.Equal(header, []string{"packet", "start_ms", "verdict", "reason"}) {
		return nil, errors.New("标注表需要 packet,start_ms,verdict,reason 四列")
	}
	var labels []engine.BlindAnswer
	for {
		row, err := r.Read()
		if src.N == 0 {
			return nil, errors.New("标注表超过 1 MiB")
		}
		if err == io.EOF {
			return labels, nil
		}
		if err != nil || len(labels) >= 256 || !utf8.ValidString(row[3]) {
			return nil, errors.New("标注表行数或格式错误")
		}
		start, err := strconv.ParseInt(row[1], 10, 64)
		if err != nil || strconv.FormatInt(start, 10) != row[1] {
			return nil, errors.New("start_ms 应为整数毫秒")
		}
		labels = append(labels, engine.BlindAnswer{Packet: row[0], Start: start, Verdict: row[2], Reason: row[3]})
	}
}

func blindCommand(args []string, out io.Writer) error {
	var c engine.BlindSpec
	flags := flag.NewFlagSet("blind", flag.ContinueOnError)
	root := flags.String("store", "outputs/phase1", "本地目录")
	id := flags.String("match", "", "比赛 ID")
	file := flags.String("labels", "", "独立判断完成后才提供的 CSV")
	flags.StringVar(&c.Seed, "seed", "", "预先固定的抽窗种子")
	flags.IntVar(&c.Count, "count", 8, "抽取窗口数，1 至 256")
	flags.Int64Var(&c.Width, "window-ms", 30000, "核心窗口毫秒数")
	flags.Int64Var(&c.Pad, "pad", 5000, "窗口两侧的上下文毫秒数")
	flags.StringVar(&c.Kind, "kind", "", "预先指定的观测问题")
	flags.IntVar(&c.Side, "side", 0, "玩家编号")
	if err := flags.Parse(args[1:]); err != nil {
		return err
	}
	if flags.NArg() != 0 || *id == "" || c.Seed == "" || c.Kind == "" || c.Side == 0 {
		return errors.New("需要 -match、-seed、-kind 和 -side")
	}
	db, err := academy.Open(*root)
	if err != nil {
		return err
	}
	defer db.Close()
	x, err := db.Facts(*id)
	if err != nil {
		return err
	}
	enc := json.NewEncoder(out)
	if *file == "" {
		packet, err := engine.BlindWindows(x, c)
		if err != nil {
			return err
		}
		return enc.Encode(packet)
	}
	f, err := os.Open(*file)
	if err != nil {
		return err
	}
	defer f.Close()
	answers, err := readAnswers(f)
	if err != nil {
		return err
	}
	result, err := engine.CompareBlind(x, c, answers)
	if err != nil {
		return err
	}
	return enc.Encode(result)
}
