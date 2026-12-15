package main

import (
	"context"
	"encoding/json"
	"errors"
	"flag"
	"io"
	"os"
	"os/signal"

	"github.com/YJM1024/aoe2-academy/internal/academy"
)

func batchCommand(args []string, out io.Writer) error {
	flags := flag.NewFlagSet("batch", flag.ContinueOnError)
	root := flags.String("store", "outputs/phase1", "本地目录")
	retry := flags.Bool("retry", false, "只重试失败项")
	resume := flags.Bool("resume", false, "只恢复中断、取消或尚未开始的项")
	if err := flags.Parse(args[1:]); err != nil {
		return err
	}
	if flags.NArg() == 0 || *retry && *resume {
		return errors.New("格式为 batch [-store 目录] [-retry | -resume] 路径 ...")
	}
	mode := academy.BatchStart
	if *retry {
		mode = academy.BatchRetry
	} else if *resume {
		mode = academy.BatchResume
	}
	svc, err := academy.Open(*root)
	if err != nil {
		return errors.New("无法打开本地比赛库，请检查目录及权限")
	}
	defer svc.Close()
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt)
	defer stop()
	enc := json.NewEncoder(out)
	summary, err := svc.ImportBatch(ctx, flags.Args(), mode, func(p academy.BatchProgress) error {
		return enc.Encode(p)
	})
	if summary.Total > 0 {
		if writeErr := enc.Encode(map[string]academy.BatchSummary{"summary": summary}); writeErr != nil {
			return errors.Join(err, writeErr)
		}
	}
	if errors.Is(err, context.Canceled) {
		return errors.New("批次已取消，以原顺序提供路径并加 -resume 可继续")
	}
	if err != nil {
		return err
	}
	if summary.Succeeded != summary.Total {
		return errors.New("批次未全部完成，修复失败项后用 -retry 重试，用 -resume 继续未完成项")
	}
	return nil
}
