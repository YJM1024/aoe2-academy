//go:build unix

package ingest

import (
	"os"
	"syscall"
)

// Do not follow a replaced input or block on a FIFO between Lstat and open.
const readFlags = os.O_RDONLY | syscall.O_NOFOLLOW | syscall.O_NONBLOCK

func isRegular(fi os.FileInfo) bool {
	st, ok := fi.Sys().(*syscall.Stat_t)
	return ok && fi.Mode().IsRegular() && st.Nlink == 1
}
