//go:build darwin || linux

package intake

import (
	"errors"
	"os"

	"golang.org/x/sys/unix"
)

// A process crash releases the lock. A concurrent open must not sweep the
// staging name while a different process is still exporting it.
func lockExport(f *os.File) (bool, error) {
	err := unix.Flock(int(f.Fd()), unix.LOCK_EX|unix.LOCK_NB)
	if errors.Is(err, unix.EWOULDBLOCK) {
		return false, nil
	}
	return err == nil, err
}

// Both directory handles are pinned before the copy, and newName may not
// exist. An EXDEV error is final: a second, unguarded external copy would
// expose the staged contents before authorization.
func linkExport(src *os.File, name string, dst *os.File, newName string) error {
	if err := unix.Linkat(int(src.Fd()), name, int(dst.Fd()), newName, 0); err != nil {
		return errDestination
	}
	return nil
}
