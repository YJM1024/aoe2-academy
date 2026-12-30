package winproc

import "testing"

func TestNTOHS16(t *testing.T) {
	cases := []struct {
		in   uint32
		want int
	}{
		{0xf510, 4341}, // TCP port 4341 (0x10f5) in network byte order in the low word
		{0x0500, 5},
		{0x0000, 0},
		{0xffff, 0xffff},
	}
	for _, c := range cases {
		if got := ntohs16(c.in); got != c.want {
			t.Errorf("ntohs16(%#x) = %d, want %d", c.in, got, c.want)
		}
	}
}

func TestIPv4String(t *testing.T) {
	cases := map[uint32]string{
		0x0100007f: "127.0.0.1",
		0x00000000: "0.0.0.0",
		0x0101a8c0: "192.168.1.1",
	}
	for in, want := range cases {
		if got := ipv4String(in); got != want {
			t.Errorf("ipv4String(%#x) = %q, want %q", in, got, want)
		}
	}
}

func TestTCPStateName(t *testing.T) {
	cases := map[uint32]string{2: "LISTENING", 5: "ESTABLISHED", 11: "TIME_WAIT", 99: "STATE_99"}
	for in, want := range cases {
		if got := tcpStateName(in); got != want {
			t.Errorf("tcpStateName(%d) = %q, want %q", in, got, want)
		}
	}
}

func TestTCPRowsReadable(t *testing.T) {
	rows, err := TCPRows()
	if err != nil {
		t.Fatalf("TCPRows: %v", err)
	}
	if len(rows) == 0 {
		t.Fatal("TCPRows returned no rows")
	}
	for _, r := range rows {
		if r.LocalPort < 0 || r.LocalPort > 65535 {
			t.Fatalf("row has implausible local port: %+v", r)
		}
	}
}
