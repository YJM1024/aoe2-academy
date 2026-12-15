package academy

import (
	"context"
	"errors"
	"fmt"
	"os"

	"github.com/YJM1024/aoe2-academy/internal/ingest"
)

type BatchMode int

const (
	BatchStart BatchMode = iota
	BatchRetry
	BatchResume
)

// BatchProgress uses a one-based argument index. Neither filenames nor raw
// decoder errors belong in a progress stream or in the recovery checkpoint.
type BatchProgress struct {
	Index        int    `json:"index"`
	Total        int    `json:"total"`
	State        string `json:"state"`
	Match        string `json:"match,omitempty"`
	Track        string `json:"track,omitempty"`
	Error        string `json:"error,omitempty"`
	ReusedFacts  bool   `json:"reused_facts,omitempty"`
	ReusedReport bool   `json:"reused_report,omitempty"`
	Skipped      bool   `json:"skipped,omitempty"`
}

type BatchSummary struct {
	Total     int `json:"total"`
	Succeeded int `json:"succeeded"`
	Failed    int `json:"failed"`
	Canceled  int `json:"canceled"`
	Pending   int `json:"pending"`
	Skipped   int `json:"skipped"`
}

func (mode BatchMode) includes(state string) bool {
	if mode == BatchRetry {
		return state == "failed"
	}
	return state == "pending" || state == "parsing" || state == "canceled"
}

func (b *batchJournal) summary(skipped int) BatchSummary {
	sum := BatchSummary{Total: len(b.Items), Skipped: skipped}
	for _, item := range b.Items {
		switch item.State {
		case "succeeded":
			sum.Succeeded++
		case "failed":
			sum.Failed++
		case "canceled":
			sum.Canceled++
		default:
			sum.Pending++
		}
	}
	return sum
}

// ImportBatch runs sequentially. notify is synchronous and must not reenter
// Import. A failed item does not stop its siblings. A broken checkpoint or
// progress sink stops execution so the last durable state remains recoverable.
func (s *Service) ImportBatch(ctx context.Context, paths []string, mode BatchMode, notify func(BatchProgress) error) (BatchSummary, error) {
	if len(paths) == 0 || mode < BatchStart || mode > BatchResume {
		return BatchSummary{}, errors.New("需要输入路径和有效的批量导入模式")
	}
	if err := ctx.Err(); err != nil {
		return BatchSummary{}, err
	}
	if notify == nil {
		notify = func(BatchProgress) error { return nil }
	}
	j, lock, err := openBatch(s.root, paths, mode)
	if err != nil {
		return BatchSummary{}, err
	}
	defer lock.Close()
	// A non-empty Match pins this slot to its original snapshot, including
	// when a later recovery attempt was interrupted, canceled or failed.
	for i, item := range j.Items {
		if err := ctx.Err(); err != nil {
			return BatchSummary{}, err
		}
		if item.Match == "" {
			continue
		}
		src, err := ingest.Open(paths[i])
		if err != nil {
			return BatchSummary{}, staleBatchItem(i)
		}
		src.Close()
		if src.Digest != item.Match {
			return BatchSummary{}, staleBatchItem(i)
		}
		if item.State == "succeeded" {
			if _, err := s.Report(item.Match); err != nil {
				return BatchSummary{}, staleBatchItem(i)
			}
		}
	}

	skipped := 0
	for i, item := range j.Items {
		if err := ctx.Err(); err != nil {
			return j.summary(skipped), err
		}
		if !mode.includes(item.State) {
			item.Skipped = true
			skipped++
		} else {
			item, err = s.batchItem(ctx, j, i, paths[i], notify)
			if err != nil {
				return j.summary(skipped), err
			}
			if err := j.save(i, item); err != nil {
				return j.summary(skipped), err
			}
		}
		if err := notify(item); err != nil {
			return j.summary(skipped), err
		}
		if item.State == "canceled" && !item.Skipped {
			return j.summary(skipped), ctx.Err()
		}
	}
	return j.summary(skipped), nil
}

func staleBatchItem(i int) error {
	return fmt.Errorf("第 %d 项的内容已改变、不可读取或库中结果失效，请恢复原件或去掉 -retry 和 -resume 重新导入", i+1)
}

func (s *Service) batchItem(ctx context.Context, j *batchJournal, i int, path string, notify func(BatchProgress) error) (BatchProgress, error) {
	expected := j.Items[i].Match
	item := BatchProgress{Index: i + 1, Total: len(j.Items), State: "pending", Match: expected}
	// A retry interrupted even before opening its input is resumable. Later
	// failures which this invocation never reached still require -retry.
	if j.Items[i].State == "failed" {
		if err := j.save(i, item); err != nil {
			return item, err
		}
	}
	item.State = "parsing"
	if err := notify(item); err != nil {
		return item, err
	}
	if ctx.Err() != nil {
		item.State = "canceled"
		return item, nil
	}
	src, err := ingest.Open(path)
	if err != nil {
		if expected != "" {
			return item, staleBatchItem(i)
		}
		item.State, item.Error = "failed", "source_unreadable"
		switch {
		case ctx.Err() != nil:
			item.State, item.Error = "canceled", ""
		case errors.Is(err, os.ErrNotExist):
			item.Error = "source_missing"
		case errors.Is(err, os.ErrPermission):
			item.Error = "permission_denied"
		}
		return item, nil
	}
	defer src.Close()
	item.Match = src.Digest
	// A crash here or after Commit may leave an in-flight digest. Never
	// silently attach that attempt to a different source on resume.
	if expected != "" && expected != item.Match {
		return item, staleBatchItem(i)
	}
	if err := j.save(i, item); err != nil {
		return item, err
	}
	var outputErr error
	result, err := s.importSource(ctx, src, func() error {
		item.State = "waiting_analysis"
		outputErr = notify(item)
		return outputErr
	})
	if outputErr != nil {
		return item, outputErr
	}
	if err != nil {
		if ctx.Err() != nil {
			item.State = "canceled"
		} else {
			// A known first failure can be repaired in place. Never drop a
			// prior binding: a previous process may have already committed.
			item.State, item.Error, item.Match = "failed", "import_failed", expected
		}
		return item, nil
	}
	item.State = "succeeded"
	item.ReusedFacts, item.ReusedReport = result.ReusedFacts, result.ReusedReport
	summary := result.Report.Summary
	switch {
	case summary.Audit.Observations > 0:
		item.Track = "observations"
	case summary.Tracks["commands"] > 0:
		item.Track = "commands"
	case summary.Audit.Events > 0:
		item.Track = "events"
	default:
		item.Track = "metadata_only"
	}
	return item, nil
}
