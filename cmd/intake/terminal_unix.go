//go:build darwin || linux

package main

import (
	"context"
	"errors"
	"os"

	"golang.org/x/sys/unix"
)

func hideInput(in *os.File) (func(), error) {
	fd := int(in.Fd())
	old, err := unix.IoctlGetTermios(fd, getTerm)
	if errors.Is(err, unix.ENOTTY) {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	mode := *old
	mode.Lflag &^= unix.ECHO | unix.ECHONL
	if err = unix.IoctlSetTermios(fd, setTerm, &mode); err != nil {
		return nil, err
	}
	return func() { unix.IoctlSetTermios(fd, setTerm, old) }, nil
}

func ready(ctx context.Context, out *os.File) error {
	st, err := out.Stat()
	if err != nil || st.Mode().IsRegular() {
		return err
	}
	poll := []unix.PollFd{{Fd: int32(out.Fd()), Events: unix.POLLOUT}}
	for ctx.Err() == nil {
		n, e := unix.Poll(poll, 100)
		if errors.Is(e, unix.EINTR) {
			continue
		}
		if e != nil {
			return e
		}
		if n > 0 {
			return nil
		}
	}
	return ctx.Err()
}
