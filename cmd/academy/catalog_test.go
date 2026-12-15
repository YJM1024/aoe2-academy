package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/academy"
)

func TestCatalogCLI(t *testing.T) {
	var output bytes.Buffer
	if err := run([]string{"catalog", "-h"}, &output); err != nil || !strings.Contains(output.String(), "-mode peers") {
		t.Fatal(err, output.String())
	}
	root := t.TempDir()
	src := example(t)
	importOne := func() string {
		t.Helper()
		output.Reset()
		var imported struct{ ID string }
		err := run([]string{"import", "-store", root, "-source", src}, &output)
		if err != nil || json.Unmarshal(output.Bytes(), &imported) != nil || imported.ID == "" {
			t.Fatal(err, output.String())
		}
		return imported.ID
	}
	a := importOne()
	if err := os.WriteFile(filepath.Join(src, "descriptor.json"), []byte("{}"), 0600); err != nil {
		t.Fatal(err)
	}
	b := importOne()
	sheet := filepath.Join(t.TempDir(), "private-user.csv")
	data := fmt.Sprintf("match,ref,game,type,series,round,format,ruleset,map,build,side,player,band,civ\n"+
		"%s,r1,g1,tournament,cup-f,1,1v1,rm,arena,100,1,p1,b12,franks\n"+
		"%s,r2,g2,tournament,cup-f,2,1v1,rm,arena,100,2,p2,b12,celts\n", a, b)
	if err := os.WriteFile(sheet, []byte(data), 0600); err != nil {
		t.Fatal(err)
	}
	check := func(args ...string) academy.CatalogResult {
		t.Helper()
		output.Reset()
		err := run(append([]string{"catalog", "-store", root, "-metadata", sheet}, args...), &output)
		var got academy.CatalogResult
		if err != nil || json.Unmarshal(output.Bytes(), &got) != nil || strings.Contains(output.String(), "private-user") || strings.Contains(output.String(), src) {
			t.Fatal(err, output.String())
		}
		return got
	}
	search := check("-type", "tournament", "-series", "cup-f", "-player", "p1", "-civ", "franks", "-band", "b12", "-build", "100", "-map", "arena")
	if len(search.Matches) != 1 || search.Matches[0].Match != a {
		t.Fatal(search)
	}
	series := check("-mode", "series", "-series", "cup-f")
	if len(series.Matches) != 2 || series.Matches[1].Match != b || series.Matches[1].Seats[0].PreviousSide != 0 {
		t.Fatal(series)
	}
	ref := check("-mode", "peers", "-match", a, "-side", "1", "-metric", "food_sample_mean").Reference
	if ref == nil || ref.N != 1 || *ref.Median != 220 || ref.Samples[0].Match != b || ref.Target.Metric.Denominator != 120 {
		t.Fatal(ref)
	}
	for _, args := range [][]string{
		{"-metadata="}, {"-metadata", sheet + "-missing"}, {"-metadata", root},
		{"-series", "cup-f"}, {"-mode", "series", "-metadata", sheet},
		{"-mode", "series", "-metadata", sheet, "-series", "cup-f", "-band", "b12"},
		{"-mode", "peers", "-metadata", sheet, "-match", a, "-side", "1", "-metric", "unknown"},
		{"-mode", "peers", "-metadata", sheet, "-match", a, "-side", "2", "-metric", "command_rows"},
		{"-type", "ladder"}, {"-build", "0"}, {"-side", "0"}, {"-mode", "bogus"},
		{"-side", "private-user"}, {"-private-user"}, {"private-user"},
	} {
		output.Reset()
		err := run(append([]string{"catalog", "-store", root}, args...), &output)
		if err == nil || output.Len() > 0 || strings.Contains(err.Error(), "private-user") || strings.Contains(err.Error(), root) {
			t.Fatal("bad query accepted or private data exposed", args, err, output.String())
		}
	}
}
