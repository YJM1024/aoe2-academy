// The probe must fail for permissions, not missing files or an absent listener.
package main

import (
	"errors"
	"fmt"
	"net"
	"os"
	"syscall"
	"time"
)

func denied(err error) bool {
	return errors.Is(err, syscall.EPERM) || errors.Is(err, syscall.EACCES)
}

func main() {
	for _, path := range os.Args[1:] {
		f, err := os.Open(path)
		if err == nil {
			f.Close()
		}
		if !denied(err) {
			panic("source not isolated")
		}
		fmt.Println("file denied")
	}
	conn, err := net.DialTimeout("tcp4", "127.0.0.1:1", time.Second)
	if err == nil {
		conn.Close()
	}
	if !denied(err) {
		panic("network not isolated")
	}
	fmt.Println("network denied")
}
