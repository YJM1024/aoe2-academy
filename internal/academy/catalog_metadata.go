package academy

import (
	"bytes"
	"crypto/sha256"
	"encoding/csv"
	"errors"
	"fmt"
	"io"
	"maps"
	"regexp"
	"slices"
	"strconv"
	"strings"
)

const catalogHeader = "match,ref,game,type,series,round,format,ruleset,map,build,side,player,band,civ"

var (
	catalogID     = regexp.MustCompile(`^[a-f0-9]{64}$`)
	catalogToken  = regexp.MustCompile(`^[a-z0-9][a-z0-9_-]{0,47}$`)
	catalogPlayer = regexp.MustCompile(`^p[1-9][0-9]{0,5}$`)
)

func catalogNumber(s string, bits int) bool {
	n, err := strconv.ParseUint(s, 10, bits)
	return err == nil && n > 0 && s == strconv.FormatUint(n, 10)
}

func catalogTokens(values ...string) bool {
	for _, s := range values {
		if s != "" && (!catalogToken.MatchString(s) || s == "unknown" || s == "null" || s == "na") {
			return false
		}
	}
	return true
}

func catalogMap(key string) bool {
	if number, ok := strings.CutPrefix(key, "rms-"); ok {
		return catalogNumber(number, 32) && number != "4294967295"
	}
	return catalogTokens(key)
}

func catalogType(s string) bool { return s == "tournament" || s == "ladder" }

// A supplied sheet is the entire query scope. Never fill it from other games
// or unidentified slots. One source set per declared game prevents double
// counting a replay and a state export when the curator knows they coincide.
func readCatalog(r io.Reader) ([]CatalogMatch, string, error) {
	const maxBytes = 4 << 20
	data, err := io.ReadAll(io.LimitReader(r, maxBytes+1))
	if err != nil || len(data) > maxBytes {
		return nil, "", errors.New("比赛清单读取失败或超过 4 MiB")
	}
	reader := csv.NewReader(bytes.NewReader(data))
	header, err := reader.Read()
	if err != nil || !slices.Equal(header, strings.Split(catalogHeader, ",")) {
		return nil, "", errors.New("比赛清单表头应为 " + catalogHeader)
	}
	entries := map[string]*CatalogMatch{}
	games, rounds := map[string]bool{}, map[[2]string]bool{}
	for n := 2; ; n++ {
		row, err := reader.Read()
		if err == io.EOF {
			break
		}
		fail := func(reason string) ([]CatalogMatch, string, error) {
			return nil, "", fmt.Errorf("比赛清单第 %d 条记录%s", n, reason)
		}
		if err != nil {
			return fail("格式错误")
		}
		info := CatalogInfo{Match: row[0], Ref: row[1], Game: row[2], Type: row[3], Series: row[4],
			Format: row[6], Ruleset: row[7], Map: row[8], Build: row[9]}
		if !catalogID.MatchString(info.Match) || info.Ref == "" || info.Game == "" || !catalogType(info.Type) ||
			!catalogTokens(info.Ref, info.Game, info.Series, info.Ruleset, row[12], row[13]) || !catalogMap(info.Map) ||
			(info.Build != "" && !catalogNumber(info.Build, 32)) ||
			!slices.Contains([]string{"", "1v1", "2v2", "3v3", "4v4"}, info.Format) {
			return fail("来源、比赛资料或字段编码无效")
		}
		if info.Series != "" {
			if info.Type != "tournament" || !catalogNumber(row[5], 16) {
				return fail("系列赛需要赛事类型和正整数局序")
			}
			info.Round, _ = strconv.Atoi(row[5])
		} else if row[5] != "" {
			return fail("局序缺少系列赛")
		}
		entry := entries[info.Match]
		if entry == nil {
			key := [2]string{info.Series, row[5]}
			if games[info.Game] || (info.Series != "" && rounds[key]) {
				return fail("重复使用场次或系列赛局序")
			}
			games[info.Game], rounds[key] = true, true
			entry = &CatalogMatch{CatalogInfo: info, Seats: []CatalogSeat{}}
			entries[info.Match] = entry
		} else if entry.CatalogInfo != info {
			return fail("与同一场次的资料冲突")
		}
		if len(row[10]) != 1 || row[10] < "1" || row[10] > "8" ||
			(row[11] != "" && !catalogPlayer.MatchString(row[11])) {
			return fail("席位或选手代号无效")
		}
		side, _ := strconv.Atoi(row[10])
		for _, seat := range entry.Seats {
			if seat.Side == side || (row[11] != "" && seat.Player == row[11]) {
				return fail("席位或选手代号重复")
			}
		}
		entry.Seats = append(entry.Seats, CatalogSeat{Side: side, Player: row[11], Band: row[12], Civ: row[13]})
	}
	if len(entries) == 0 {
		return nil, "", errors.New("比赛清单没有数据")
	}
	matches := make([]CatalogMatch, 0, len(entries))
	for _, id := range slices.Sorted(maps.Keys(entries)) {
		matches = append(matches, *entries[id])
	}
	return matches, fmt.Sprintf("%x", sha256.Sum256(data)), nil
}
