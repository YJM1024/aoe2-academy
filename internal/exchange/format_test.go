package exchange

import (
	"bytes"
	"crypto/sha256"
	"fmt"
	"os"
	"reflect"
	"strings"
	"testing"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

func fixture() *engine.Facts {
	zero := float32(0)
	return &engine.Facts{ID: strings.Repeat("a", 64), Source: "sage", Clock: []int64{0, 100}, Tracks: map[string]int64{"world": 2, "players": 1, "commands": 1, "entities": 2},
		Frames:     []engine.Frame{{Window: 1, At: 100, Side: 1, Wood: &zero, Sites: []engine.Site{{ID: 77, Master: 87, Task: 4, Work: &zero, Row: 2}}, CombatEntities: map[int]int{4: 2}}},
		Events:     []engine.Event{{At: 35, Source: "commands", Row: 1, Side: 1, Kind: "move", Units: []int{4, 7}}},
		Transients: []engine.Life{{ID: 55, Side: 1, Row: 1, Created: 10, Deleted: 50}}}
}
func TestRoundTrip(t *testing.T) {
	var b bytes.Buffer
	f := fixture()
	if err := Write(&b, f, "test"); err != nil {
		t.Fatal(err)
	}
	x, err := Read(&b)
	if err != nil || !reflect.DeepEqual(x, f) {
		t.Fatal(err, x)
	}
}
func TestRejectCorruption(t *testing.T) {
	var b bytes.Buffer
	if err := Write(&b, fixture(), "test"); err != nil {
		t.Fatal(err)
	}
	s := b.String()
	for _, bad := range []string{"", s + s, s[:len(s)-15], strings.Replace(s, Version, "v2", 1), strings.Replace(s, "move", "test", 1), strings.Replace(s, "window\":1", "window\":8", 1)} {
		if _, err := Read(strings.NewReader(bad)); err == nil {
			t.Fatal("accepted corrupt file")
		}
	}
	// A fresh checksum cannot make broken row locators valid.
	body := strings.Split(s, "{\"sha256\"")[0]
	body = strings.Replace(body, "\"row\":1,\"kind\"", "\"row\":2,\"kind\"", 1)
	if _, err := Read(strings.NewReader(body + fmt.Sprintf("{\"sha256\":\"%x\"}\n", sha256.Sum256([]byte(body))))); err == nil {
		t.Fatal("invalid command locator")
	}
}

func TestPortableExample(t *testing.T) {
	data, err := os.ReadFile("testdata/example.ndjson")
	if err != nil {
		t.Fatal(err)
	}
	x, err := Read(bytes.NewReader(data))
	if err != nil {
		t.Fatal(err)
	}
	r, err := engine.Analyze(x)
	if err != nil || r.Summary.CandidateCounts["dual_range"] != 1 || r.Summary.CandidateCounts["wood_low"] != 1 || len(r.Candidates) != 3 {
		t.Fatal("example drift", err)
	}
	body := strings.Split(string(data), "{\"sha256\"")[0]
	for _, missing := range []string{`"window":0,`, `"at_ms":51,`} {
		altered := strings.Replace(body, missing, "", 1)
		if altered == body {
			t.Fatal(missing)
		}
		if _, err := Read(strings.NewReader(altered + fmt.Sprintf("{\"sha256\":\"%x\"}\n", sha256.Sum256([]byte(altered))))); err == nil {
			t.Fatal("accepted missing time", missing)
		}
	}
}
