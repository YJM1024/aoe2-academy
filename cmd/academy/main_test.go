package main

import (
	"bytes"
	"encoding/json"
	"os"
	"path/filepath"
	"reflect"
	"testing"

	"github.com/parquet-go/parquet-go"

	"github.com/YJM1024/aoe2-academy/internal/academy"
	"github.com/YJM1024/aoe2-academy/internal/engine"
)

func example(t *testing.T) string {
	t.Helper()
	dir := t.TempDir()
	type clock struct {
		Window uint32 `parquet:"sage:windowId"`
		Time   uint32 `parquet:"time"`
	}
	type player struct {
		Window    uint32  `parquet:"sage:windowId"`
		ID        int32   `parquet:"id"`
		Age       float32 `parquet:"currentAge"`
		Pop       float32 `parquet:"population"`
		Raw       float32 `parquet:"maxPop"`
		Villagers float32 `parquet:"civilianPop"`
		Army      float32 `parquet:"militaryPop"`
		Food      float32 `parquet:"food"`
		Wood      float32 `parquet:"wood"`
		Gold      float32 `parquet:"gold"`
		Stone     float32 `parquet:"stone"`
	}
	var times []clock
	var people []player
	for i := uint32(0); i < 120; i++ {
		times = append(times, clock{i, i * 100})
		for side := int32(1); side <= 2; side++ {
			wood := float32(50)
			if i == 6 || i == 90 {
				wood = 1
			}
			people = append(people, player{i, side, 1, 12, 3, 11, 1, 220, wood, 10, 5})
		}
	}
	if e := parquet.WriteFile(filepath.Join(dir, "world.parquet"), times); e != nil {
		t.Fatal(e)
	}
	if e := parquet.WriteFile(filepath.Join(dir, "players.parquet"), people); e != nil {
		t.Fatal(e)
	}
	return dir
}
func TestOfflineWorkflow(t *testing.T) {
	src, root := example(t), t.TempDir()
	command := func(target any, args ...string) {
		t.Helper()
		var buf bytes.Buffer
		e := run(append(args, "-store", root), &buf)
		if e != nil {
			t.Fatalf("%v: %v", args, e)
		}
		if e = json.Unmarshal(buf.Bytes(), target); e != nil {
			t.Fatal(e)
		}
	}
	reject := func(args ...string) {
		t.Helper()
		if run(append(args, "-store", root), &bytes.Buffer{}) == nil {
			t.Fatalf("expected error: %v", args)
		}
	}
	var in struct {
		ID                        string
		ReusedFacts, ReusedReport bool
		Summary                   engine.Summary
	}
	command(&in, "import", "-source", src)
	if in.ReusedFacts || in.ReusedReport || len(in.ID) != 64 || in.Summary.Audit.Observations != 240 || len(in.Summary.Limits) < 3 {
		t.Fatal(in)
	}
	id := in.ID
	var study academy.Study
	command(&study, "study", "-match", id, "-section", "all")
	if !study.Tactics.Mock || study.Tactics.Counts["L7"] != 2 || study.BlockMS != 10000 {
		t.Fatal("missing study")
	}
	var domains []engine.MetricDomain
	command(&domains, "metrics", "-match", id)
	if len(domains) != 16 {
		t.Fatal("metrics", len(domains))
	}
	reject("study", "-match", id, "-section", "bad")
	reject("cohort", "-bin-ms", "0")
	command(&in, "import", "-source", src)
	if !in.ReusedFacts || !in.ReusedReport || id != in.ID {
		t.Fatal("not idempotent")
	}
	// The remaining steps run after the input becomes unavailable.
	if e := os.Rename(src, src+"-moved"); e != nil {
		t.Fatal(e)
	}
	defer os.Rename(src+"-moved", src)
	var points []engine.Candidate
	command(&points, "points", "-match", id, "-kind", "wood_low", "-side", "1")
	if len(points) != 2 || points[0].Start != 600 || points[1].Start != 9000 {
		t.Fatal(points)
	}
	var clip engine.Clip
	command(&clip, "clip", "-match", id, "-point", points[0].ID, "-pad", "100")
	if len(clip.Frames) != 6 || len(clip.Evidence) != 1 || clip.Evidence[0].Frame.Side != 1 {
		t.Fatal(clip)
	}
	var out academy.Answer
	ask := func(index int, question string) {
		command(&out, "explain", "-match", id, "-point", points[index].ID, "-question", question)
		if !out.Result.Mock || len(out.Result.Claims) != 1 || out.Result.Claims[0].ID != points[index].ID {
			t.Fatal(out)
		}
	}
	reject("explain", "-match", id, "-point", points[0].ID, "-budget", "1")
	ask(0, "a")
	if out.Cached {
		t.Fatal("unexpected hit")
	}
	var plan academy.Plan
	command(&plan, "plan", "-match", id, "-question", "a", "-budget", "0")
	if plan.Selected != 0 || plan.Cached != 1 || plan.Deferred != 3 || plan.PlannedBytes != 0 || len(plan.Items) != 4 {
		t.Fatal(plan)
	}
	command(&plan, "plan", "-match", id, "-question", "a", "-budget", "500")
	if plan.Selected != 1 || plan.PlannedBytes != plan.Items[1].InputBytes || plan.Items[1].Side != 2 || plan.Items[1].At != 600 {
		t.Fatal(plan)
	}
	command(&plan, "plan", "-match", id, "-question", "new", "-min", "50")
	if plan.Cached != 0 || plan.Deferred != 4 || plan.Items[0].Status != "below_priority" {
		t.Fatal(plan)
	}
	reject("plan", "-match", id, "-budget", "-1")
	var verification engine.Verification
	command(&verification, "audit", "-match", id)
	if verification.Candidates != 4 || verification.References != 4 {
		t.Fatal(verification)
	}
	key := out.Key
	ask(1, "a")
	if out.Cached || out.Key == key {
		t.Fatal("cross-point alias")
	}
	ask(0, "a")
	if !out.Cached || out.Key != key {
		t.Fatal("wrong cache")
	}
	ask(0, "changed")
	if out.Key == key || out.Cached {
		t.Fatal("question ignored")
	}
	var matches []academy.Match
	command(&matches, "list")
	if len(matches) != 1 || matches[0].Explanations != 3 {
		t.Fatal(matches)
	}
	var rebuilt engine.Report
	command(&rebuilt, "rebuild", "-match", id)
	var profile []engine.Profile
	command(&profile, "profile", "-match", id)
	if len(profile) != 2 || profile[0].Observations != 120 {
		t.Fatal("unexpected observation profile")
	}
	var buf bytes.Buffer
	if err := run([]string{"export", "-match", id, "-store", root, "-gzip"}, &buf); err != nil {
		t.Fatal(err)
	}
	path := filepath.Join(t.TempDir(), "facts.ndjson.gz")
	if err := os.WriteFile(path, buf.Bytes(), 0600); err != nil {
		t.Fatal(err)
	}
	// Read a point in a fresh location without loading any database.
	isolated := filepath.Join(t.TempDir(), "unused")
	buf.Reset()
	if err := run([]string{"analyze", "-source", path, "-store", isolated, "-point", points[0].ID, "-pad", "100"}, &buf); err != nil {
		t.Fatal(err)
	}
	var portable engine.Clip
	if err := json.Unmarshal(buf.Bytes(), &portable); err != nil || !reflect.DeepEqual(portable, clip) {
		t.Fatal("portable clip differs", err)
	}
	if _, err := os.Stat(isolated); !os.IsNotExist(err) {
		t.Fatal("standalone read created store")
	}
	var revision academy.Revision
	command(&revision, "revise", "-source", path)
	if !reflect.DeepEqual(*revision.Report, rebuilt) || len(revision.Dependencies) != 3 {
		t.Fatal("unexpected revision")
	}
	for _, d := range revision.Dependencies {
		if !d.Reused {
			t.Error("lost matching dependency", d)
		}
	}
	if err := os.WriteFile(path, []byte{31, 139, 0}, 0600); err != nil {
		t.Fatal(err)
	}
	reject("analyze", "-source", path)
	ask(0, "a")
	if !out.Cached || out.Key != key {
		t.Fatal("unrelated invalidation")
	}
	for _, mode := range []string{"preview", "overview"} {
		command(&out, "explain", "-match", id, "-mode", mode)
		if len(out.Result.Claims) < 2 {
			t.Fatal(mode)
		}
	}
	var samples []engine.Sample
	command(&samples, "samples", "-match", id)
	if len(samples) != in.Summary.Audit.Retained {
		t.Fatal("sampling count")
	}
	var x engine.Facts
	command(&x, "facts", "-match", id)
	if len(x.Frames) != 240 {
		t.Fatal("raw frames lost")
	}
	reject("clip", "-match", id, "-point", "bogus")
	reject("clip", "-match", id, "-point", points[0].ID, "-pad", "-1")
	reject("recording", "-match", id)
	reject("import", "-source", src)
	reject("points", "-match", "nonexistent")
	reject("report")
}
