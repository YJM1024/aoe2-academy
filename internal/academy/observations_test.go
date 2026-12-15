package academy

import (
	"archive/zip"
	"bytes"
	"os"
	"path/filepath"
	"reflect"
	"slices"
	"testing"
)

func TestInspectInputCapabilities(t *testing.T) {
	for _, code := range []uint32{0x44e666, 0x44e667} {
		d := t.TempDir()
		b := syntheticRecording(t, 188329, code)
		file := filepath.Join(d, "original.aoe2record")
		if err := os.WriteFile(file, b, 0600); err != nil {
			t.Fatal(err)
		}
		var buf bytes.Buffer
		z := zip.NewWriter(&buf)
		entry, err := z.Create("renamed.aoe2record")
		if err != nil {
			t.Fatal(err)
		}
		if _, err = entry.Write(b); err != nil {
			t.Fatal(err)
		}
		if err = z.Close(); err != nil {
			t.Fatal(err)
		}
		compressed := filepath.Join(d, "single.zip")
		if err = os.WriteFile(compressed, buf.Bytes(), 0600); err != nil {
			t.Fatal(err)
		}
		bare, err := Observations(file, nil)
		if err != nil {
			t.Fatal(err)
		}
		zipped, err := Observations(compressed, nil)
		if err != nil || !reflect.DeepEqual(zipped, bare) {
			t.Fatal("probe depends on envelope", err)
		}
		if bare.Width != 0 || bare.Height != 0 || bare.EndVerified || bare.Windows != 0 || bare.Build != 188329 || bare.RecordingSHA256 == bare.Digest || len(bare.Digest) != 64 {
			t.Fatal(bare)
		}
		if code == 0x44e666 {
			if bare.Commands == nil || *bare.Commands != 1 || bare.Unknown == nil || *bare.Unknown != 1 || bare.LastMS != 100 {
				t.Fatal(bare)
			}
		} else if bare.Commands != nil || bare.Unknown != nil || !slices.Equal(bare.Capabilities, []string{"de_header"}) {
			t.Fatal("unknown version inferred command counts")
		}
		var dst bytes.Buffer
		if _, err = Observations(compressed, &dst); err == nil || dst.Len() != 0 {
			t.Fatal("manufactured entity observations from raw commands")
		}
	}
}
