package academy

import (
	"crypto/sha256"
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"

	"github.com/YJM1024/aoe2-academy/internal/recording"
)

// InitialTerrain derives only the static tile layer from the exact recording
// previously imported. It never substitutes a different export or writes facts.
func (s *Service) InitialTerrain(id string) (*recording.Terrain, error) {
	rec, err := s.Recording(id)
	if err != nil {
		return nil, err
	}
	if len(id) != 64 || filepath.Base(id) != id {
		return nil, errors.New("invalid recording identity")
	}
	file, err := os.Open(filepath.Join(s.root, "sources", id, "match.aoe2record"))
	if err != nil {
		return nil, err
	}
	defer file.Close()
	digest := sha256.New()
	stream := io.TeeReader(io.LimitReader(file, (64<<20)+1), digest)
	grid, err := recording.InitialTerrain(stream)
	if err != nil {
		return nil, err
	}
	if _, err = io.Copy(io.Discard, stream); err != nil {
		return nil, err
	}
	if fmt.Sprintf("%x", digest.Sum(nil)) != rec.SourceSHA256 {
		return nil, errors.New("recording changed since import")
	}
	return grid, nil
}
