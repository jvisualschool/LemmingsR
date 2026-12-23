package main

import (
	"net/http/httptest"
	"os"
	"path/filepath"
	"testing"
)

func TestPlayback(t *testing.T) {
	dir := t.TempDir()
	if err := os.WriteFile(filepath.Join(dir, "test.mp3"), []byte("abcdef"), 0644); err != nil {
		t.Fatal(err)
	}
	root, err := os.OpenRoot(dir)
	if err != nil {
		t.Fatal(err)
	}
	defer root.Close()
	host := "127.0.0.1:8081"
	for _, test := range []struct {
		path, method, host string
		status             int
	}{
		{"/test.mp3", "GET", host, 206}, {"/test.mp3", "HEAD", host, 206},
		{"/test.mp3", "POST", host, 405}, {"/test.mp3", "GET", "example.org", 403},
		{"/../test.mp3", "GET", host, 404}, {"/.git/config", "GET", host, 404},
		{"/", "GET", host, 404}, {"/data/", "GET", host, 404},
	} {
		req := httptest.NewRequest(test.method, test.path, nil)
		req.Host = test.host
		req.Header.Set("Range", "bytes=1-2")
		out := httptest.NewRecorder()
		localFiles(root, host).ServeHTTP(out, req)
		if out.Code != test.status {
			t.Errorf("%+v got %d", test, out.Code)
		}
		if test.status == 206 && (out.Header().Get("Content-Type") != "audio/mpeg" || test.method == "GET" && out.Body.String() != "bc") {
			t.Fatal(out.Body.String())
		}
	}
}

func TestRejectCrossSite(t *testing.T) {
	dir, err := os.OpenRoot(t.TempDir())
	if err != nil {
		t.Fatal(err)
	}
	defer dir.Close()
	req := httptest.NewRequest("GET", "/", nil)
	req.Header.Set("Sec-Fetch-Site", "cross-site")
	out := httptest.NewRecorder()
	localFiles(dir, req.Host).ServeHTTP(out, req)
	if out.Code != 403 {
		t.Fatal(out.Code)
	}
}
