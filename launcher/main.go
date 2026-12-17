// Lanzador de "En Busca del Salmón Perdido — Arcade".
// Incrusta el juego (un solo HTML), lo sirve en 127.0.0.1 y lo abre en una
// ventana propia de Edge/Chrome (modo app, sin barra de navegador).
package main

import (
	_ "embed"
	"bytes"
	"fmt"
	"net"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"sync/atomic"
	"time"
)

//go:embed game.html
var gameHTML []byte

const fixedPort = "47831" // puerto fijo: así el navegador conserva los controles guardados

var lastPing int64 // unix nano del último latido de la página

func main() {
	page := bytes.Replace(gameHTML, []byte("</body>"),
		[]byte("<script>setInterval(function(){fetch('/__alive').catch(function(){})},2000);</script></body>"), 1)

	mux := http.NewServeMux()
	mux.HandleFunc("/__alive", func(w http.ResponseWriter, r *http.Request) {
		atomic.StoreInt64(&lastPing, time.Now().UnixNano())
		w.WriteHeader(http.StatusNoContent)
	})
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/" {
			http.NotFound(w, r)
			return
		}
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		w.Header().Set("Cache-Control", "no-store")
		w.Write(page)
	})

	ln, err := net.Listen("tcp", "127.0.0.1:"+fixedPort)
	if err != nil {
		ln, err = net.Listen("tcp", "127.0.0.1:0")
		if err != nil {
			fmt.Fprintln(os.Stderr, "no pude abrir el puerto local:", err)
			os.Exit(1)
		}
	}
	url := "http://" + ln.Addr().String() + "/"
	go http.Serve(ln, mux)

	// tiempos de espera (más cortos si SP_TEST=1, para probar)
	staleExit, noStart := 120*time.Second, 90*time.Second
	if os.Getenv("SP_TEST") == "1" {
		staleExit, noStart = 4*time.Second, 6*time.Second
	}

	browserDone := make(chan struct{})
	if os.Getenv("SP_NOBROWSER") == "1" {
		fmt.Println(url)
	} else {
		go func() {
			if cmd := openApp(url); cmd != nil {
				cmd.Wait()
			}
			close(browserDone)
		}()
	}

	start := time.Now()
	exited := false
	for {
		time.Sleep(time.Second)
		select {
		case <-browserDone:
			exited = true
		default:
		}
		lp := atomic.LoadInt64(&lastPing)
		if lp == 0 {
			if time.Since(start) > noStart {
				return
			}
			continue
		}
		stale := time.Since(time.Unix(0, lp))
		if stale > staleExit || (exited && stale > 6*time.Second) {
			return
		}
	}
}

// openApp abre la URL en una ventana "app" de Edge o Chrome; si no hay, en el navegador por defecto.
func openApp(url string) *exec.Cmd {
	if runtime.GOOS != "windows" {
		return nil
	}
	pf, pf86, local := os.Getenv("ProgramFiles"), os.Getenv("ProgramFiles(x86)"), os.Getenv("LocalAppData")
	candidates := []string{
		filepath.Join(pf86, `Microsoft\Edge\Application\msedge.exe`),
		filepath.Join(pf, `Microsoft\Edge\Application\msedge.exe`),
		filepath.Join(pf, `Google\Chrome\Application\chrome.exe`),
		filepath.Join(pf86, `Google\Chrome\Application\chrome.exe`),
		filepath.Join(local, `Google\Chrome\Application\chrome.exe`),
	}
	profile := filepath.Join(local, "SalmonPerdidoFighter", "perfil")
	os.MkdirAll(profile, 0o755)
	for _, exe := range candidates {
		if _, err := os.Stat(exe); err == nil {
			cmd := exec.Command(exe,
				"--app="+url,
				"--user-data-dir="+profile,
				"--window-size=1180,700",
				"--no-first-run",
				"--no-default-browser-check",
				"--autoplay-policy=no-user-gesture-required")
			if cmd.Start() == nil {
				return cmd
			}
		}
	}
	cmd := exec.Command("rundll32", "url.dll,FileProtocolHandler", url)
	if cmd.Start() == nil {
		return cmd
	}
	return nil
}
