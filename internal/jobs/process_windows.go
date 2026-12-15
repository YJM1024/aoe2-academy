package jobs

import "syscall"

func processAlive(pid int) bool {
	const queryLimitedInformation = 0x1000
	handle, err := syscall.OpenProcess(queryLimitedInformation, false, uint32(pid))
	if err != nil {
		return err == syscall.ERROR_ACCESS_DENIED
	}
	defer syscall.CloseHandle(handle)
	var status uint32
	return syscall.GetExitCodeProcess(handle, &status) != nil || status == 259 // STILL_ACTIVE
}
