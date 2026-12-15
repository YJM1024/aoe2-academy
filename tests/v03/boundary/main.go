// Check every block endpoint and both adjacent milliseconds. The expected
// frame comes only from forward iteration and is checked against the direct
// source oracle in a separate suite. Use two readers so seeks cannot disturb it.
package main

import (
	"context"
	"fmt"
	"github.com/YJM1024/aoe2-academy/internal/replaypack"
	"github.com/YJM1024/aoe2-academy/internal/statefeed"
	"os"
	"slices"
)

func check(err error) {
	if err != nil {
		panic(err)
	}
}
func main() {
	ctx := context.Background()
	f, err := os.Open(os.Args[1])
	check(err)
	defer f.Close()
	st, err := f.Stat()
	check(err)
	stream, err := replaypack.Open(ctx, f, st.Size())
	check(err)
	seek, err := replaypack.Open(ctx, f, st.Size())
	check(err)
	m := stream.Manifest()
	targets := []int64{0, m.LastMS}
	for _, block := range m.Blocks {
		for _, ms := range []int64{block.FirstMS, block.LastMS} {
			for offset := int64(-1); offset <= 1; offset++ {
				if t := ms + offset; t >= 0 && t <= m.LastMS {
					targets = append(targets, t)
				}
			}
		}
	}
	slices.Sort(targets)
	targets = slices.Compact(targets)
	prev := statefeed.Frame{AtMS: -1, Window: -1}
	i := 0
	check(stream.Read(ctx, 0, m.LastMS, func(frame statefeed.Frame) error {
		for i < len(targets) && targets[i] <= frame.AtMS {
			t := targets[i]
			want := prev
			if frame.AtMS == t && frame.Window >= 0 {
				want = frame
			}
			want.Events = nil
			for _, e := range frame.Events {
				if e.AtMS == t {
					want.Events = append(want.Events, e)
				}
			}
			got, err := seek.Seek(ctx, t)
			check(err)
			if len(got.Events) == 0 {
				got.Events = nil
			}
			if field := statefeed.FirstDifference(want, got); field != "" {
				return fmt.Errorf("seek %d first difference %s", t, field)
			}
			i++
		}
		if frame.Window >= 0 {
			prev = frame
		}
		return nil
	}))
	if i != len(targets) {
		panic("missing targets")
	}
	fmt.Println(i)
}
