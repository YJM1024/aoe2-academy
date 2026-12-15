package academy

import (
	"bytes"
	"crypto/sha256"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"strings"

	"github.com/YJM1024/aoe2-academy/internal/engine"
	"github.com/YJM1024/aoe2-academy/internal/ingest"
)

var (
	errBatchWrite = errors.New("无法保存本地批次进度，请检查存储空间及权限")
	errBatchStale = errors.New("批次清单缺失、损坏或版本不匹配，请核对本地库和路径顺序，或去掉 -retry 和 -resume 重新导入")
)

type batchJournal struct {
	path     string
	Items    []BatchProgress `json:"items"`
	Checksum string          `json:"sha256"`
}

// The checkpoint is bound to the store, the ordered list of source locations,
// the schema and the importer versions. Only the caller supplies actual paths.
func openBatch(root string, paths []string, mode BatchMode) (*batchJournal, *os.File, error) {
	dir, err := filepath.Abs(filepath.Join(root, "batches"))
	if err != nil || os.MkdirAll(dir, 0700) != nil {
		return nil, nil, errBatchWrite
	}
	h := sha256.New()
	fmt.Fprintf(h, "batch/1\x00%s\x00%s\x00%s\x00", dir, ingest.Version, engine.Rules)
	for i, path := range paths {
		abs, err := filepath.Abs(path)
		if err != nil || path == "" || strings.ContainsRune(path, 0) {
			return nil, nil, fmt.Errorf("第 %d 项路径无效", i+1)
		}
		fmt.Fprintf(h, "%s\x00", abs)
	}
	j := &batchJournal{path: filepath.Join(dir, fmt.Sprintf("%x.json", h.Sum(nil)))}
	lock, err := lockBatch(filepath.Join(dir, ".lock"))
	if err != nil {
		return nil, nil, errors.New("无法独占本地批次目录，请检查权限或等待其他批次结束")
	}
	if mode == BatchStart {
		j.Items = make([]BatchProgress, len(paths))
		for i := range paths {
			j.Items[i] = BatchProgress{Index: i + 1, Total: len(paths), State: "pending"}
		}
		err = j.write()
	} else {
		err = j.read(len(paths))
	}
	if err != nil {
		lock.Close()
		return nil, nil, err
	}
	return j, lock, nil
}

func (j *batchJournal) encode() []byte {
	// No user strings, floats or recursive fields. The hash detects accidental
	// corruption and transplanted files. It is not a signature.
	rows, _ := json.Marshal(j.Items)
	j.Checksum = fmt.Sprintf("%x", sha256.Sum256(append(rows, filepath.Base(j.path)...)))
	data, _ := json.Marshal(j)
	return data
}

func (j *batchJournal) read(count int) error {
	info, err := os.Lstat(j.path)
	if err != nil || !info.Mode().IsRegular() {
		return errBatchStale
	}
	f, err := os.Open(j.path)
	if err != nil {
		return errBatchStale
	}
	defer f.Close()
	limit := int64(count)*512 + 256
	data, err := io.ReadAll(io.LimitReader(f, limit+1))
	if err != nil || int64(len(data)) > limit || json.Unmarshal(data, j) != nil || len(j.Items) != count || !bytes.Equal(j.encode(), data) {
		return errBatchStale
	}
	for i, item := range j.Items {
		if item.Index != i+1 || item.Total != count || item.Skipped || (item.Match != "" && len(item.Match) != 64) {
			return errBatchStale
		}
		switch item.State {
		case "pending", "canceled", "failed":
		case "parsing", "succeeded":
			if item.Match == "" {
				return errBatchStale
			}
		default:
			return errBatchStale
		}
	}
	return nil
}

func (j *batchJournal) save(i int, next BatchProgress) error {
	prev := j.Items[i]
	j.Items[i] = next
	if err := j.write(); err != nil {
		j.Items[i] = prev
		return err
	}
	return nil
}

func (j *batchJournal) write() error {
	f, err := os.CreateTemp(filepath.Dir(j.path), ".batch-*")
	if err != nil {
		return errBatchWrite
	}
	defer os.Remove(f.Name())
	_, err = f.Write(j.encode())
	if err == nil {
		err = f.Sync()
	}
	if closeErr := f.Close(); err != nil || closeErr != nil || os.Rename(f.Name(), j.path) != nil {
		return errBatchWrite
	}
	return nil
}
