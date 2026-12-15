package main

import (
	"bytes"
	"crypto/rand"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"os"
	"os/exec"
	"path/filepath"
	"reflect"
	"runtime"
	"strconv"
	"strings"
	"syscall"
	"time"

	"github.com/YJM1024/aoe2-academy/internal/replaypack"
	"github.com/YJM1024/aoe2-academy/internal/statefeed"
)

var (
	corpus    = flag.String("corpus", "", "authorized input map")
	bin       = flag.String("bin", "", "intake executable")
	packs     = flag.String("packs", "", "private output directory for exported packs")
	out       = flag.String("out", "", "new private result file")
	candidate = flag.String("candidate", "", "candidate SHA-256")
	check     = flag.String("check", "", "verify private result")
	mode      = flag.String("worker", "", "internal fresh process")
)

func must(err error) {
	if err != nil {
		panic(err)
	}
}
func emit(v any) { must(json.NewEncoder(os.Stdout).Encode(v)) }
func hashJSON(v any) string {
	b, err := json.Marshal(v)
	must(err)
	return fmt.Sprintf("%x", sha256.Sum256(b))
}
func read(path string, v any) { b, err := os.ReadFile(path); must(err); must(json.Unmarshal(b, v)) }
func fingerprint(path string) (string, int64) {
	h := sha256.New()
	var size int64
	must(filepath.WalkDir(path, func(p string, d os.DirEntry, err error) error {
		if err != nil {
			return err
		}
		if d.IsDir() {
			return nil
		}
		st, err := d.Info()
		if err != nil {
			return err
		}
		require(st.Mode().IsRegular(), "unexpected source")
		if path != p {
			fmt.Fprintf(h, "%q %d\n", p[len(path):], st.Size())
		}
		f, err := os.Open(p)
		if err != nil {
			return err
		}
		defer f.Close()
		n, err := io.Copy(h, f)
		size += n
		return err
	}))
	return hex.EncodeToString(h.Sum(nil)), size
}

func execute(cmd *exec.Cmd, v any) cost {
	// The first complete JSON response is usable before process teardown.
	var stdout bytes.Buffer
	cmd.Stderr = io.Discard
	pipe, err := cmd.StdoutPipe()
	must(err)
	start := time.Now()
	must(cmd.Start())
	dec := json.NewDecoder(io.TeeReader(pipe, &stdout))
	dec.UseNumber()
	decodeErr := dec.Decode(v)
	ns := time.Since(start).Nanoseconds()
	_, drainErr := io.Copy(&stdout, pipe)
	err = cmd.Wait()
	if err != nil || decodeErr != nil {
		var msg struct{ Error struct{ Code string } }
		_ = json.Unmarshal(stdout.Bytes(), &msg)
		panic(fmt.Sprintf("child failure (%v, JSON %v, code %q)", err, decodeErr, msg.Error.Code))
	}
	must(drainErr)
	require(json.Valid(stdout.Bytes()), "unexpected extra output")
	rss := cmd.ProcessState.SysUsage().(*syscall.Rusage).Maxrss
	if runtime.GOOS == "linux" {
		rss *= 1024
	}
	return cost{ns, rss}
}

type response struct {
	OK    bool
	Token string
	Job   struct {
		ID string `json:"material_id"`
	}
	Pack    replaypack.Manifest
	Offline struct {
		Manifest replaypack.Manifest
		Frame    statefeed.Frame
	}
}

func app(home, token, password string, args ...string) (response, cost) {
	fmt.Println("phase", args[0])
	cmd := exec.Command(*bin, append([]string{"-home", home, "-json"}, args...)...)
	cmd.Env = []string{"INTAKE_TOKEN=" + token, "TMPDIR=" + os.TempDir()}
	cmd.Stdin = strings.NewReader(password + "\n")
	var r response
	m := execute(cmd, &r)
	require(r.OK, args[0]+" unsuccessful")
	return r, m
}
func build(home, src, path string, s *sample) {
	password := rand.Text()
	app(home, "", password, "register", "s4reader")
	account, _ := app(home, "", password, "login", "s4reader")
	token := account.Token
	require(token != "", "empty session")
	imp, c := app(home, token, "", "import", src)
	s.Import = c
	id := imp.Job.ID
	require(id != "", "missing material")
	pack, c := app(home, token, "", "pack", id)
	s.Build = c
	s.RootSHA256 = pack.Pack.RootSHA256
	s.ManifestSHA256 = pack.Pack.SourceSHA256
	_, s.Export = app(home, token, "", "export", id, path)
}
func collect(home, path string, m replaypack.Manifest, s *sample) {
	self, err := os.Executable()
	must(err)
	t := strconv.FormatInt(m.FirstMS, 10)
	for range 3 {
		offline, c := app(home, "", "", "offline", path, t)
		require(offline.Offline.Manifest.RootSHA256 == m.RootSHA256, "offline identity")
		p := observation(offline.Offline.Frame, m.FirstMS)
		p.Cost = c
		s.Offline = append(s.Offline, p)
		var cold point
		child := execute(exec.Command(self, "-worker", "cold", path, t), &cold)
		cold.Cost.RSSBytes = child.RSSBytes
		s.Cold = append(s.Cold, cold)
	}
	var pairs []point
	c := execute(exec.Command(self, "-worker", "random", path, t), &pairs)
	s.RandomProcessRSSBytes = c.RSSBytes
	require(len(pairs) == 200, "random count")
	for i := 0; i < len(pairs); i += 2 {
		s.Random = append(s.Random, pairs[i])
		s.Repeat = append(s.Repeat, pairs[i+1])
	}
}
func runSample(i int, src, path string, s *sample) {
	s.Name = names[i]
	s.SourceSHA256, s.SourceBytes = fingerprint(src)
	home, err := os.MkdirTemp("", "s4-private-*")
	must(err)
	defer os.RemoveAll(home)
	build(home, src, path, s)
	f, err := os.Open(path)
	must(err)
	defer f.Close()
	r := openReader(f)
	m := r.Manifest()
	require(s.RootSHA256 == m.RootSHA256 && s.ManifestSHA256 == m.SourceSHA256, "export identity")
	s.RawBytes, s.PackedBytes, s.IndexBytes, s.Size = m.RawBytes, m.PackedBytes, m.IndexBytes, m.Size
	s.PackedOverRaw = float64(m.PackedBytes) / float64(m.RawBytes)
	s.FirstMS, s.LastMS = m.FirstMS, m.LastMS
	collect(home, path, m, s)
	s.PackSHA256, _ = fingerprint(path)
	expected := reference(r, s, m.Blocks[len(m.Blocks)/2+1].FirstMS)
	s.Damage = corrupt(f, m, expected)
}
func verifySample(s sample, src, path string) {
	source, n := fingerprint(src)
	require(source == s.SourceSHA256 && n == s.SourceBytes, "source changed")
	pack, n := fingerprint(path)
	require(pack == s.PackSHA256 && n == s.Size, "pack changed")
	f, err := os.Open(path)
	must(err)
	defer f.Close()
	r := openReader(f)
	m := r.Manifest()
	require(m.SourceSHA256 == s.ManifestSHA256 && m.RootSHA256 == s.RootSHA256 && m.FirstMS == s.FirstMS && m.LastMS == s.LastMS && m.RawBytes == s.RawBytes && m.PackedBytes == s.PackedBytes && m.IndexBytes == s.IndexBytes, "package metadata")
	// Recompute the access pattern in a fresh reader, without trusting
	// reported block hit/miss deltas or reusing the sequential-pass cache.
	cached := openReader(f)
	for j, t := range targets(m.FirstMS, m.LastMS) {
		for _, p := range []point{s.Random[j], s.Repeat[j]} {
			before := cached.Stats()
			_, err := cached.Seek(ctx, t)
			must(err)
			after := cached.Stats()
			require(after.Hits-before.Hits == p.Hits && after.Misses-before.Misses == p.Misses, "cache replay")
		}
	}
	for _, p := range s.Cold {
		fresh := openReader(f)
		_, err := fresh.Seek(ctx, p.TargetMS)
		must(err)
		require(fresh.Stats().Hits == p.Hits && fresh.Stats().Misses == p.Misses, "cold cache replay")
	}
	var replay sample
	replay.FirstMS, replay.LastMS = m.FirstMS, m.LastMS
	expected := reference(r, &replay, m.Blocks[len(m.Blocks)/2+1].FirstMS)
	require(reflect.DeepEqual(replay.Reference, s.Reference) && reflect.DeepEqual(replay.Tracks, s.Tracks) && corrupt(f, m, expected) == s.Damage, "replayed evidence mismatch")
}
func machine() string {
	if runtime.GOOS == "darwin" {
		data, err := exec.Command("system_profiler", "SPHardwareDataType").Output()
		must(err)
		var labels []string
		for _, line := range strings.Split(string(data), "\n") {
			line = strings.TrimSpace(line)
			for _, k := range []string{"Model Identifier:", "Chip:", "Total Number of Cores:", "Memory:"} {
				if strings.HasPrefix(line, k) {
					labels = append(labels, line)
				}
			}
		}
		osver, err := exec.Command("sw_vers", "-productVersion").Output()
		must(err)
		require(len(labels) >= 3, "machine inventory")
		return strings.Join(labels, ", ") + ", macOS " + strings.TrimSpace(string(osver))
	}
	require(runtime.GOOS == "linux", "unsupported RSS units")
	b, err := os.ReadFile("/proc/cpuinfo")
	must(err)
	for _, l := range strings.Split(string(b), "\n") {
		if strings.HasPrefix(l, "model name") {
			return fmt.Sprintf("%s, %d CPUs", l, runtime.NumCPU())
		}
	}
	panic("machine inventory")
}
func utc() string { return time.Now().UTC().Format(time.RFC3339Nano) }
func main() {
	flag.Parse()
	if *mode != "" {
		t, err := strconv.ParseInt(flag.Arg(1), 10, 64)
		must(err)
		worker(*mode, flag.Arg(0), t)
		return
	}
	require(digestOK(*candidate) && *packs != "" && *corpus != "" && *bin != "" && ((*out == "") != (*check == "")), "need candidate, corpus, bin, packs and exactly one of out/check")
	var sources map[string]string
	read(*corpus, &sources)
	require(len(sources) == 7, "corpus size")
	binary, _ := fingerprint(*bin)
	path := func(k string) string { return filepath.Join(*packs, k+".pack") }
	if *check != "" {
		var r report
		read(*check, &r)
		require(r.Candidate == *candidate && r.BinarySHA256 == binary && r.Go != "" && r.OS != "" && r.Arch != "" && r.Machine != "" && r.StartedUTC != "" && r.FinishedUTC != "" && r.Seed == 42 && r.PageCache == "unknown" && !r.Prefetch && r.Parallelism == 1, "identity or environment")
		require(reflect.DeepEqual(r.Summary, summary(r.Samples)), "summary changed")
		for _, s := range r.Samples {
			verifySample(s, sources[s.Name], path(s.Name))
			fmt.Println("S4-"+s.Name, "verified")
		}
		return
	}
	must(os.MkdirAll(*packs, 0700))
	st, err := os.Lstat(*packs)
	must(err)
	require(st.IsDir() && st.Mode().Perm()&0077 == 0, "private packs directory required")
	f, err := os.OpenFile(*out, os.O_CREATE|os.O_WRONLY|os.O_EXCL, 0600)
	must(err)
	defer f.Close()
	r := report{Candidate: *candidate, BinarySHA256: binary, Go: runtime.Version(), OS: runtime.GOOS, Arch: runtime.GOARCH, Machine: machine(), StartedUTC: utc(), Seed: 42, PageCache: "unknown", Parallelism: 1}
	defer func() { must(json.NewEncoder(f).Encode(r)) }()
	for i, k := range names {
		fmt.Println("S4-"+k, "started")
		r.Samples = append(r.Samples, sample{})
		runSample(i, sources[k], path(k), &r.Samples[i])
		validate(r.Samples[i], i)
		fmt.Println("S4-"+k, "passed")
	}
	r.Summary = summary(r.Samples)
	r.FinishedUTC = utc()
}
