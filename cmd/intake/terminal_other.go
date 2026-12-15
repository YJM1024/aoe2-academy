//go:build !darwin && !linux

package main

import (
	"context"
	"errors"
	"os"
)

// Without a verified terminal driver, accept a private pipe or file only.
func hideInput(in *os.File) (func(), error) {
	st, err := in.Stat()
	if err != nil {
		return nil, err
	}
	if st.Mode()&os.ModeCharDevice != 0 {
		return nil, errors.New("use a private input pipe")
	}
	return nil, nil
}
func ready(ctx context.Context, _ *os.File) error { return ctx.Err() }
