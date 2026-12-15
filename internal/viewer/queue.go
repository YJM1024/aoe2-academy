package viewer

import (
	"errors"
	"net/url"
	"strconv"

	"github.com/YJM1024/aoe2-academy/internal/engine"
)

const reviewPageSize = 20

type queuePage struct {
	Match  string              `json:"match"`
	Offset int                 `json:"offset"`
	Limit  int                 `json:"limit"`
	Total  int                 `json:"total"`
	Counts engine.ReviewCounts `json:"counts"`
	Items  []engine.ReviewItem `json:"items"`
}

// Each index contains positions in the original stable ordering. Serve an
// entire evidence list for the selected row, never a truncated citation.
type queueIndex struct {
	q        engine.ReviewQueue
	byReason map[string][]int
}

func indexQueue(q engine.ReviewQueue) *queueIndex {
	idx := &queueIndex{q: q, byReason: map[string][]int{"unknown_command": {}, "unlinked_action": {}, "unresolved_pattern": {}}}
	for i, item := range q.Items {
		idx.byReason[item.Reason] = append(idx.byReason[item.Reason], i)
	}
	return idx
}

func (idx *queueIndex) page(query url.Values) (queuePage, error) {
	bad := errors.New("expected a nonnegative offset and a supported reason")
	offset, reason := 0, "all"
	for key, values := range query {
		if len(values) != 1 {
			return queuePage{}, bad
		}
		switch key {
		case "offset":
			n, err := strconv.ParseUint(values[0], 10, 31)
			if err != nil {
				return queuePage{}, bad
			}
			offset = int(n)
		case "reason":
			reason = values[0]
		default:
			return queuePage{}, bad
		}
	}
	positions, known := idx.byReason[reason]
	total := len(positions)
	if reason == "all" {
		total = len(idx.q.Items)
	} else if !known {
		return queuePage{}, bad
	}
	if offset > total {
		return queuePage{}, bad
	}
	n := min(total-offset, reviewPageSize)
	items := make([]engine.ReviewItem, n)
	for i := range n {
		pos := offset + i
		if reason != "all" {
			pos = positions[pos]
		}
		items[i] = idx.q.Items[pos]
	}
	return queuePage{Match: idx.q.Match, Offset: offset, Limit: reviewPageSize, Total: total, Counts: idx.q.Counts, Items: items}, nil
}
