// Command server runs a local, read-only spectator viewer.
package main

import (
	"errors"
	"flag"
	"fmt"
	"log"
	"net"
	"net/http"
	"strconv"
	"time"

	"github.com/YJM1024/aoe2-academy/internal/viewer"
)

func main() {
	addr := flag.String("addr", "127.0.0.1:8787", "listen on 127.0.0.1:PORT")
	web := flag.String("web", "web/dist", "frontend build directory")
	source := flag.String("source", "", "SAGE export directory, .aoeobs or .aoe2record (default: synthetic demo)")
	store := flag.String("store", "outputs/viewer", "local import and analysis cache")
	flag.Parse()
	if flag.NArg() != 0 {
		log.Fatal("unexpected arguments")
	}
	if err := run(*addr, *web, *source, *store); err != nil {
		log.Fatal(err)
	}
}

func run(addr, web, source, store string) error {
	host, p, err := net.SplitHostPort(addr)
	port, portErr := strconv.ParseUint(p, 10, 16)
	if err != nil || host != "127.0.0.1" || portErr != nil {
		return errors.New("expected -addr 127.0.0.1:PORT")
	}
	h, err := viewer.Handler(web, source, store)
	if err != nil {
		return err
	}
	ln, err := net.ListenTCP("tcp4", &net.TCPAddr{IP: net.IPv4(127, 0, 0, 1), Port: int(port)})
	if err != nil {
		return err
	}
	fmt.Printf("帝国学院 · 本地观战  http://%s/\n", ln.Addr())
	s := http.Server{Handler: h, ReadHeaderTimeout: 5 * time.Second, WriteTimeout: 15 * time.Second, IdleTimeout: 60 * time.Second, MaxHeaderBytes: 32 << 10}
	return s.Serve(ln)
}
