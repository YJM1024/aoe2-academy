// Command intake provides authenticated, text-only access to a local library.
package main

import (
	"bufio"
	"context"
	"fmt"
	"io"
	"os"
	"os/signal"
	"strings"
	"syscall"

	"github.com/YJM1024/aoe2-academy/internal/intake"
)

func main() {
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	code := intake.Run(ctx, os.Args[1:], os.Getenv("INTAKE_TOKEN"), intake.Terminal{
		In:       os.Stdin,
		Out:      os.Stdout,
		Password: func() (string, error) { return password(ctx, os.Stdin, os.Stderr) },
		Ready:    func(ctx context.Context) error { return ready(ctx, os.Stdout) },
		Started: func(id string) {
			fmt.Fprintln(os.Stderr, "任务", id, "。另一个终端可用 status 或 cancel 加任务编号。")
		},
	})
	stop()
	os.Exit(code)
}

// Only one line is accepted. The byte limit also bounds an unterminated pipe.
func password(ctx context.Context, in *os.File, prompt io.Writer) (string, error) {
	restore, err := hideInput(in)
	if err != nil {
		return "", err
	}
	if restore != nil {
		defer func() { restore(); fmt.Fprintln(prompt) }()
		fmt.Fprint(prompt, "口令（输入不回显） ")
	}
	type line struct {
		text string
		err  error
	}
	done := make(chan line, 1)
	go func() {
		raw, e := bufio.NewReader(io.LimitReader(in, 1027)).ReadString('\n')
		if e == io.EOF {
			e = nil
		}
		done <- line{strings.TrimSuffix(strings.TrimSuffix(raw, "\n"), "\r"), e}
	}()
	select {
	case <-ctx.Done():
		return "", ctx.Err()
	case r := <-done:
		return r.text, r.err
	}
}
