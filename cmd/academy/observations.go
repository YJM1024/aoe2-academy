package main

import (
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"strings"

	"github.com/YJM1024/aoe2-academy/internal/academy"
)

// Publish only a complete private file, and never replace an existing path.
// A same-directory hard link makes the no-overwrite check atomic.
func exportObservations(source, dest string) (academy.SourceReport, error) {
	var empty academy.SourceReport
	if !strings.EqualFold(filepath.Ext(dest), ".aoeobs") {
		return empty, errors.New("输出需指定 .aoeobs 文件")
	}
	f, err := os.CreateTemp(filepath.Dir(dest), ".observations-*")
	if err != nil {
		return empty, err
	}
	defer os.Remove(f.Name())
	report, err := academy.Observations(source, f)
	if err == nil {
		var st os.FileInfo
		st, err = f.Stat()
		if err == nil && st.Size() > academy.ViewerArchiveLimit {
			err = errors.New("观测包超出本地播放器的 128 MiB 限制")
		}
		if err == nil {
			err = f.Sync()
		}
	}
	closeErr := f.Close()
	if err != nil {
		return empty, err
	}
	if closeErr != nil {
		return empty, closeErr
	}
	if err := os.Link(f.Name(), dest); err != nil {
		return empty, fmt.Errorf("未发布观测包（不覆盖已有文件）: %w", err)
	}
	return report, nil
}

func observationCommand(args []string, out io.Writer) error {
	flags := flag.NewFlagSet(args[0], flag.ContinueOnError)
	source := flags.String("source", "", "输入路径")
	var dest string
	if args[0] == "pack" {
		flags.StringVar(&dest, "out", "", "新的 .aoeobs 文件")
	}
	if err := flags.Parse(args[1:]); err != nil {
		return err
	}
	if flags.NArg() != 0 || *source == "" || args[0] == "pack" && dest == "" {
		return errors.New("请指定 -source，打包还需要 -out，见 academy help")
	}
	var report academy.SourceReport
	var err error
	if dest != "" {
		report, err = exportObservations(*source, dest)
	} else {
		report, err = academy.Observations(*source, nil)
	}
	if err != nil {
		return err
	}
	return json.NewEncoder(out).Encode(report)
}
