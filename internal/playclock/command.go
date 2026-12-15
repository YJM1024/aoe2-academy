package playclock

import (
	"bytes"
	"encoding/json"
	"errors"
	"io"
	"strconv"
	"strings"
)

var (
	ErrCommand    = errors.New("invalid playback command or speed")
	ErrRange      = errors.New("playback time outside authorized range")
	ErrSource     = errors.New("inconsistent playback source")
	ErrLimit      = errors.New("playback event limit exceeded, shorten interval")
	ErrSuperseded = errors.New("playback request superseded")
)

type Command struct {
	Op   string `json:"op"`
	MS   int64  `json:"ms,omitempty"`
	Rate string `json:"rate,omitempty"`
}

// MarshalJSON retains explicit zero-valued seek and tick arguments.
func (c Command) MarshalJSON() ([]byte, error) {
	if err := c.validate(); err != nil {
		return nil, err
	}
	if c.Op == "seek" || c.Op == "tick" {
		return json.Marshal(struct {
			Op string `json:"op"`
			MS int64  `json:"ms"`
		}{c.Op, c.MS})
	}
	type wire Command
	return json.Marshal(wire(c))
}

// UnmarshalJSON checks the command-specific shape, including duplicate keys.
// A missing seek time must not silently turn into a rewind to game start.
func (c *Command) UnmarshalJSON(raw []byte) error {
	d := json.NewDecoder(bytes.NewReader(raw))
	d.UseNumber()
	if tok, err := d.Token(); err != nil || tok != json.Delim('{') {
		return ErrCommand
	}
	var cmd Command
	var ms, rate bool
	for d.More() {
		k, err := d.Token()
		if err != nil {
			return ErrCommand
		}
		v, err := d.Token()
		if err != nil {
			return ErrCommand
		}
		switch k {
		case "op":
			op, ok := v.(string)
			if !ok || op == "" || cmd.Op != "" {
				return ErrCommand
			}
			cmd.Op = op
		case "ms":
			n, ok := v.(json.Number)
			if !ok || ms {
				return ErrCommand
			}
			cmd.MS, err = n.Int64()
			if err != nil {
				return ErrCommand
			}
			ms = true
		case "rate":
			if rate {
				return ErrCommand
			}
			rate = true
			switch r := v.(type) {
			case string:
				cmd.Rate = r
			case json.Number:
				// Test exact decimal value. Avoid accepting 1.00000000000000001
				// just because it rounds to a supported binary float.
				cmd.Rate = decimalRate(string(r))
			default:
				return ErrCommand
			}
		default:
			return ErrCommand
		}
	}
	if t, err := d.Token(); err != nil || t != json.Delim('}') {
		return ErrCommand
	}
	if _, err := d.Token(); err != io.EOF {
		return ErrCommand
	}
	if (cmd.Op == "seek" || cmd.Op == "tick") != ms || (cmd.Op == "speed") != rate {
		return ErrCommand
	}
	if err := cmd.validate(); err != nil {
		return err
	}
	*c = cmd
	return nil
}

func (c Command) validate() error {
	switch c.Op {
	case "seek", "tick":
		if c.Rate != "" {
			return ErrCommand
		}
		if c.MS < 0 {
			return ErrRange
		}
	case "speed":
		if quarters(c.Rate) == 0 || c.MS != 0 {
			return ErrCommand
		}
	case "next", "prev", "play", "pause":
		if c.MS != 0 || c.Rate != "" {
			return ErrCommand
		}
	default:
		return ErrCommand
	}
	return nil
}

func quarters(rate string) int64 {
	switch rate {
	case "0.25":
		return 1
	case "0.5":
		return 2
	case "1":
		return 4
	case "2":
		return 8
	case "4":
		return 16
	case "8":
		return 32
	}
	return 0
}

// decimalRate normalizes JSON numbers by moving the decimal point without
// allocating an exponent-sized buffer. The decoder verified JSON syntax.
func decimalRate(raw string) string {
	var exp int64
	if i := strings.IndexAny(raw, "eE"); i >= 0 {
		n, err := strconv.ParseInt(raw[i+1:], 10, 32)
		if err != nil {
			return ""
		}
		exp = n
		raw = raw[:i]
	}
	if whole, part, ok := strings.Cut(raw, "."); ok {
		exp -= int64(len(part))
		raw = whole + part
	}
	digits := strings.TrimRight(raw, "0")
	exp += int64(len(raw) - len(digits))
	digits = strings.TrimLeft(digits, "0")
	switch {
	case exp == 0:
		return digits
	case exp == -1 && digits == "5":
		return "0.5"
	case exp == -2 && digits == "25":
		return "0.25"
	}
	return ""
}
