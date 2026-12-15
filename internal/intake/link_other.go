//go:build !darwin && !linux

package intake

import "os"

// This local intake release supports macOS and Linux. Fail closed when
// descriptor-relative publication or cross-process locking is unavailable.
func lockExport(*os.File) (bool, error)                   { return false, errDestination }
func linkExport(*os.File, string, *os.File, string) error { return errDestination }
