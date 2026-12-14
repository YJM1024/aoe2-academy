package main

import (
	"strings"
	"testing"
)

func TestLoopbackOnly(t *testing.T) {
	for _, addr := range []string{":8787", "0.0.0.0:8787", "localhost:8787", "[::]:8787", "127.0.0.1:65536", "127.0.0.1:http"} {
		if err := run(addr, t.TempDir(), "", ""); err == nil || !strings.Contains(err.Error(), "expected -addr") {
			t.Fatalf("accepted %q: %v", addr, err)
		}
	}
}
