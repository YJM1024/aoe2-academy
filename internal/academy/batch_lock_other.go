//go:build !darwin && !dragonfly && !freebsd && !illumos && !linux && !netbsd && !openbsd && !windows

package academy

import (
	"errors"
	"os"
)

// Preserve single-match imports on targets without an implemented file lock.
func lockBatch(string) (*os.File, error) { return nil, errors.ErrUnsupported }
