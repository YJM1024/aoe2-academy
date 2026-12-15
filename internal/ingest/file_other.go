//go:build !unix

package ingest

import "os"

const readFlags = os.O_RDONLY

func isRegular(fi os.FileInfo) bool { return fi.Mode().IsRegular() }
