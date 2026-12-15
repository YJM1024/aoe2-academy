//go:build darwin || dragonfly || freebsd || illumos || linux || netbsd || openbsd

package academy

import (
	"os"
	"syscall"
)

// The OS releases the lock even when the importer is killed.
func lockBatch(path string) (*os.File, error) {
	f, err := os.OpenFile(path, os.O_CREATE|os.O_RDWR, 0600)
	if err != nil {
		return nil, err
	}
	if err = syscall.Flock(int(f.Fd()), syscall.LOCK_EX|syscall.LOCK_NB); err != nil {
		f.Close()
		return nil, err
	}
	return f, nil
}
