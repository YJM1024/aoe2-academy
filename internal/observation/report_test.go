package observation

import (
	"slices"
	"testing"
)

func TestCadence(t *testing.T) {
	tr := Track{FirstMS: -1, LastMS: -1}
	for _, point := range []struct {
		at    int64
		split bool
	}{
		{80, false}, {80, false}, {85, false}, {99, false}, {799, true}, {800, false},
	} {
		tr.Add(point.at, point.split)
	}
	if tr.MinIntervalMS != 1 || tr.MaxIntervalMS != 700 || tr.Samples != 6 ||
		!slices.Equal(tr.Segments, []Segment{{80, 99, 4}, {799, 800, 2}}) {
		t.Fatal(tr)
	}
}
