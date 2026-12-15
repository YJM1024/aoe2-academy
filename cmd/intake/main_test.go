package main

import (
	"bytes"
	"io"
	"os"
	"strings"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/intake"
)

func TestTerminal(t *testing.T) {
	r, w, err := os.Pipe()
	if err != nil {
		t.Fatal(err)
	}
	defer r.Close()
	defer w.Close()
	line := "仅供本次验证的口令-123"
	if _, err = io.WriteString(w, line+"\r\n"); err != nil {
		t.Fatal(err)
	}
	var out bytes.Buffer
	got, err := password(t.Context(), r, &out)
	if err != nil || got != line || out.Len() != 0 {
		t.Fatal("unexpected password read or echo")
	}
	if code := intake.Run(t.Context(), []string{"help"}, "", intake.Terminal{Out: &out}); code != 0 {
		t.Fatal(code)
	}
	for _, name := range []string{"register", "login", "import", "status", "run", "cancel", "retry", "inspect", "row", "support", "share", "revoke", "delete", "replay", "align", "logout"} {
		if !strings.Contains(out.String(), name) {
			t.Errorf("help missing %s", name)
		}
	}
	if strings.ContainsAny(out.String(), "\x1b\r") {
		t.Error("terminal control codes in plain text")
	}
}
