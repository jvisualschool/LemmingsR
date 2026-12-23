// Standalone loopback host for an already built web game. Go 1.24 or later.
package main

import (
	"crypto/sha256"
	"encoding/json"
	"flag"
	"fmt"
	"io/fs"
	"net"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strings"
	"time"
)

func localFiles(root *os.Root, host string) http.Handler {
	types := map[string]string{
		".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
		".css": "text/css; charset=utf-8", ".svg": "image/svg+xml", ".json": "application/json",
		".wasm": "application/wasm", ".woff2": "font/woff2", ".webp": "image/webp",
		".mp3": "audio/mpeg", ".wav": "audio/wav", ".hdpz": "application/octet-stream",
	}
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Host != host || r.Header.Get("Sec-Fetch-Site") == "cross-site" {
			http.Error(w, "Local access only", 403)
			return
		}
		if r.Method != "GET" && r.Method != "HEAD" {
			http.Error(w, "Read only", 405)
			return
		}
		name := strings.TrimPrefix(r.URL.Path, "/")
		if strings.HasSuffix(name, "/") || name == "" {
			name += "index.html"
		}
		if !fs.ValidPath(name) || strings.ContainsAny(name, ":\\") || strings.Contains("/"+name, "/.") {
			http.NotFound(w, r)
			return
		}
		file, err := root.Open(name)
		if err != nil {
			http.NotFound(w, r)
			return
		}
		defer file.Close()
		info, err := file.Stat()
		if err != nil || !info.Mode().IsRegular() {
			http.NotFound(w, r)
			return
		}
		if typ := types[filepath.Ext(name)]; typ != "" {
			w.Header().Set("Content-Type", typ)
		}
		w.Header().Set("X-Content-Type-Options", "nosniff")
		w.Header().Set("Cross-Origin-Resource-Policy", "same-origin")
		w.Header().Set("Cache-Control", "no-cache")
		http.ServeContent(w, r, name, info.ModTime(), file)
	})
}

func checkGame(root *os.Root) error {
	var manifest struct {
		Files []struct{ Name, SHA256 string }
	}
	raw, err := fs.ReadFile(root.FS(), "GAME-DATA.json")
	if err != nil || json.Unmarshal(raw, &manifest) != nil || len(manifest.Files) != 28 {
		return fmt.Errorf("Extract the complete ZIP first. Keep Play next to the game folder.")
	}
	var missing []string
	for _, pin := range manifest.Files {
		data, err := fs.ReadFile(root.FS(), "data/"+pin.Name)
		if err != nil || fmt.Sprintf("%x", sha256.Sum256(data)) != pin.SHA256 {
			missing = append(missing, pin.Name)
		}
	}
	if len(missing) > 0 {
		return fmt.Errorf("Missing or incompatible game data\n%s\n\nExtract the complete Lemmings R portable ZIP again and run Play from the new folder.\nSee START-HERE.txt for details.", strings.Join(missing, ", "))
	}
	return nil
}

func openBrowser(url string) error {
	switch runtime.GOOS {
	case "windows":
		exe := filepath.Join(os.Getenv("SystemRoot"), "System32", "rundll32.exe")
		return exec.Command(exe, "url.dll,FileProtocolHandler", url).Start()
	case "darwin":
		return exec.Command("/usr/bin/open", url).Start()
	default:
		return exec.Command("xdg-open", url).Start()
	}
}
func play() error {
	noBrowser := flag.Bool("no-browser", false, "print the address without opening it")
	flag.Parse()
	exe, err := os.Executable()
	if err != nil {
		return err
	}
	root, err := os.OpenRoot(filepath.Join(filepath.Dir(exe), "game"))
	if err != nil {
		return fmt.Errorf("Extract the entire ZIP. The game folder must be beside Play.")
	}
	defer root.Close()
	if err := checkGame(root); err != nil {
		return err
	}
	ln, err := net.Listen("tcp4", "127.0.0.1:0")
	if err != nil {
		return err
	}
	defer ln.Close()
	addr := ln.Addr().String()
	url := "http://" + addr + "/"
	fmt.Println("Lemmings R", url)
	fmt.Println("Keep this window open while playing. Press Ctrl+C here to quit.")
	if !*noBrowser && openBrowser(url) != nil {
		fmt.Println("Open the address above in your browser.")
	}
	server := http.Server{Handler: localFiles(root, addr), ReadHeaderTimeout: 5 * time.Second, IdleTimeout: 60 * time.Second}
	return server.Serve(ln)
}
func main() {
	if err := play(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		if runtime.GOOS == "windows" {
			fmt.Println("Press Enter to close.")
			fmt.Scanln()
		}
		os.Exit(1)
	}
}
