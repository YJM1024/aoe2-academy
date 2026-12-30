package winproc

import (
	"fmt"
	"net"
	"time"
	"unsafe"

	"golang.org/x/sys/windows"
)

// TCPOwnerRow is one AF_INET row from iphlpapi!GetExtendedTcpTable with
// TCP_TABLE_OWNER_PID_ALL. Ports are host-order numbers; addresses are dotted
// quads.
type TCPOwnerRow struct {
	LocalAddr  string `json:"local_addr"`
	LocalPort  int    `json:"local_port"`
	RemoteAddr string `json:"remote_addr"`
	RemotePort int    `json:"remote_port"`
	State      string `json:"state"`
	StateCode  uint32 `json:"state_code"`
	PID        uint32 `json:"pid"`
}

const (
	tcpTableOwnerPIDAll = 5
	mibTCPStateListen   = 2
	mibTCPStateEstab    = 5
)

type mibTCPRowOwnerPID struct {
	State      uint32
	LocalAddr  uint32
	LocalPort  uint32
	RemoteAddr uint32
	RemotePort uint32
	OwningPID  uint32
}

// TCPRows queries the IPv4 TCP table with owner PIDs directly through
// iphlpapi!GetExtendedTcpTable. No netstat child process is involved.
func TCPRows() ([]TCPOwnerRow, error) {
	iphlpapi := windows.NewLazySystemDLL("iphlpapi.dll")
	proc := iphlpapi.NewProc("GetExtendedTcpTable")
	if err := proc.Find(); err != nil {
		return nil, fmt.Errorf("GetExtendedTcpTable: %w", err)
	}
	var size uint32
	r1, _, _ := proc.Call(0, uintptr(unsafe.Pointer(&size)), 0, uintptr(windows.AF_INET), tcpTableOwnerPIDAll, 0)
	if r1 != uintptr(windows.ERROR_INSUFFICIENT_BUFFER) && r1 != 0 {
		return nil, fmt.Errorf("GetExtendedTcpTable(size): returned %d", r1)
	}
	if size == 0 || size > 64<<20 {
		return nil, fmt.Errorf("GetExtendedTcpTable(size): implausible table size %d", size)
	}
	for attempt := 0; attempt < 5; attempt++ {
		buf := make([]byte, size)
		sz := uint32(len(buf))
		r1, _, _ = proc.Call(uintptr(unsafe.Pointer(&buf[0])), uintptr(unsafe.Pointer(&sz)), 0, uintptr(windows.AF_INET), tcpTableOwnerPIDAll, 0)
		if r1 == uintptr(windows.ERROR_INSUFFICIENT_BUFFER) {
			size = sz
			continue
		}
		if r1 != 0 {
			return nil, fmt.Errorf("GetExtendedTcpTable: returned %d", r1)
		}
		return parseTCPTable(buf)
	}
	return nil, fmt.Errorf("GetExtendedTcpTable: table size kept changing")
}

func parseTCPTable(buf []byte) ([]TCPOwnerRow, error) {
	if len(buf) < 4 {
		return nil, fmt.Errorf("TCP table too short: %d bytes", len(buf))
	}
	num := *(*uint32)(unsafe.Pointer(&buf[0]))
	rowSize := int(unsafe.Sizeof(mibTCPRowOwnerPID{}))
	if num > 1_000_000 || 4+int(num)*rowSize > len(buf) {
		return nil, fmt.Errorf("TCP table header says %d rows but buffer is %d bytes (row=%d)", num, len(buf), rowSize)
	}
	out := make([]TCPOwnerRow, 0, num)
	for i := uint32(0); i < num; i++ {
		off := 4 + int(i)*rowSize
		row := *(*mibTCPRowOwnerPID)(unsafe.Pointer(&buf[off]))
		out = append(out, TCPOwnerRow{
			LocalAddr:  ipv4String(row.LocalAddr),
			LocalPort:  ntohs16(row.LocalPort),
			RemoteAddr: ipv4String(row.RemoteAddr),
			RemotePort: ntohs16(row.RemotePort),
			State:      tcpStateName(row.State),
			StateCode:  row.State,
			PID:        row.OwningPID,
		})
	}
	return out, nil
}

func ntohs16(v uint32) int {
	b := uint16(v & 0xffff)
	return int(b<<8 | b>>8)
}

func ipv4String(v uint32) string {
	return fmt.Sprintf("%d.%d.%d.%d", byte(v), byte(v>>8), byte(v>>16), byte(v>>24))
}

func tcpStateName(s uint32) string {
	switch s {
	case 1:
		return "CLOSED"
	case mibTCPStateListen:
		return "LISTENING"
	case 3:
		return "SYN_SENT"
	case 4:
		return "SYN_RCVD"
	case mibTCPStateEstab:
		return "ESTABLISHED"
	case 6:
		return "FIN_WAIT1"
	case 7:
		return "FIN_WAIT2"
	case 8:
		return "CLOSE_WAIT"
	case 9:
		return "CLOSING"
	case 10:
		return "LAST_ACK"
	case 11:
		return "TIME_WAIT"
	case 12:
		return "DELETE_TCB"
	default:
		return fmt.Sprintf("STATE_%d", s)
	}
}

// ListenersForPort returns LISTEN rows bound to port.
func ListenersForPort(rows []TCPOwnerRow, port int) []TCPOwnerRow {
	var out []TCPOwnerRow
	for _, r := range rows {
		if r.LocalPort == port && r.StateCode == mibTCPStateListen {
			out = append(out, r)
		}
	}
	return out
}

// ClientsForPort returns ESTABLISHED rows whose remote port is port. A server
// that also connects out to port would be included; for the engine port the
// listener rows are excluded by the caller.
func ClientsForPort(rows []TCPOwnerRow, port int) []TCPOwnerRow {
	var out []TCPOwnerRow
	for _, r := range rows {
		if r.RemotePort == port && r.StateCode == mibTCPStateEstab {
			out = append(out, r)
		}
	}
	return out
}

// Dial reports whether a TCP connection to addr can be established within
// timeout. It closes the connection immediately.
func Dial(addr string, timeout time.Duration) (bool, string) {
	c, err := net.DialTimeout("tcp", addr, timeout)
	if err != nil {
		return false, err.Error()
	}
	_ = c.Close()
	return true, ""
}
