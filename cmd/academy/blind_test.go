package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

func TestBlindCLI(t *testing.T) {
	root := t.TempDir()
	command := func(v any, args ...string) {
		t.Helper()
		var buf bytes.Buffer
		if err := run(append(args, "-store", root), &buf); err != nil {
			t.Fatal(err)
		}
		if err := json.Unmarshal(buf.Bytes(), v); err != nil {
			t.Fatal(err)
		}
	}
	var match struct{ ID string }
	command(&match, "import", "-source", example(t))
	args := []string{"blind", "-match", match.ID, "-side", "1", "-kind", "wood_low", "-seed", "qa", "-count", "2", "-window-ms", "6000"}
	var p engine.BlindPacket
	command(&p, args...)
	if len(p.Windows) != 2 || p.Population != 2 || p.Packet == "" {
		t.Fatal("unexpected sample")
	}
	labels := filepath.Join(root, "blind.csv")
	body := fmt.Sprintf("packet,start_ms,verdict,reason\n%s,0,yes,\"window 6, low\"\n%s,6000,unknown,no judgement\n", p.Packet, p.Packet)
	if err := os.WriteFile(labels, []byte(body), 0600); err != nil {
		t.Fatal(err)
	}
	var got engine.BlindComparison
	command(&got, append(args, "-labels", labels)...)
	if got.AgreedYes != 1 || got.Unknown != 1 || got.Packet != p.Packet || len(got.Rows[1].Candidates) == 0 {
		t.Fatal(got)
	}
	for _, extra := range [][]string{{"-kind", "build_order"}, {"-count", "0"}, {"-labels", labels, "-seed", "changed"}, {"-match", "missing"}} {
		var buf bytes.Buffer
		if err := run(append(append([]string{"blind", "-store", root}, args[1:]...), extra...), &buf); err == nil || buf.Len() > 0 {
			t.Fatal("invalid request emitted data", extra)
		}
	}
}
func TestBlindAnswersCSV(t *testing.T) {
	for _, s := range []string{"", "packet,start_ms,verdict,reason\na,b,c\n", "packet,start_ms,verdict,reason\na,0,yes,x,extra\n", "packet,start_ms,verdict,reason\na,00,unknown,y", "packet,start_ms,verdict,reason\na,0,no," + strings.Repeat("a", 1<<20)} {
		if _, err := readAnswers(strings.NewReader(s)); err == nil {
			t.Fatal("invalid csv accepted")
		}
	}
}
func TestBlindLocalRecording(t *testing.T) {
	src := os.Getenv("AOE2_NEW_RECORDING")
	if src == "" {
		t.Skip("set AOE2_NEW_RECORDING for local checks")
	}
	root := t.TempDir()
	var buf bytes.Buffer
	if e := run([]string{"import", "-store", root, "-source", src}, &buf); e != nil {
		t.Fatal(e)
	}
	var in struct{ ID string }
	if e := json.Unmarshal(buf.Bytes(), &in); e != nil {
		t.Fatal(e)
	}
	if err := os.Rename(filepath.Join(root, "sources"), filepath.Join(root, "detached")); err != nil {
		t.Fatal(err)
	}
	args := []string{"blind", "-store", root, "-match", in.ID, "-side", "1", "-kind", "build_order", "-seed", "round-1", "-count", "256"}
	buf.Reset()
	if e := run(args, &buf); e != nil {
		t.Fatal(e)
	}
	var p engine.BlindPacket
	if e := json.Unmarshal(buf.Bytes(), &p); e != nil {
		t.Fatal(e)
	}
	if p.Population > 256 || len(p.Windows) != int(p.Population) {
		t.Skip("recording longer than all-window check")
	}
	var rows []int
	for _, w := range p.Windows {
		for _, e := range w.Events {
			if e.At >= w.Start && e.At <= w.End {
				rows = append(rows, e.Row)
			}
		}
	}
	if len(rows) == 0 {
		t.Fatal("no commands")
	}
	for i, v := range rows {
		if v != i+1 {
			t.Fatal("missing or duplicated command row", i, v)
		}
	}
	var facts engine.Facts
	buf.Reset()
	if err := run([]string{"facts", "-store", root, "-match", in.ID}, &buf); err != nil {
		t.Fatal(err)
	}
	if err := json.Unmarshal(buf.Bytes(), &facts); err != nil {
		t.Fatal(err)
	}
	if len(rows) != len(facts.Events) {
		t.Fatal(len(rows), len(facts.Events))
	}
	t.Logf("checked %d core windows and %d commands", p.Population, len(rows))
}
