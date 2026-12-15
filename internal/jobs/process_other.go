//go:build !unix && !windows

package jobs

// On other targets rely on the persisted deadline.
func processAlive(int) bool { return true }
