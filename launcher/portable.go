//go:build windows

package main

import (
	"archive/tar"
	"archive/zip"
	"bytes"
	"compress/gzip"
	"crypto/sha256"
	_ "embed"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"os"
	"path/filepath"
	"strings"
	"time"
)

//go:embed app_payload.zip
var payload []byte

//go:embed runtime_payload.zip
var runtimePayload []byte

const runtimeVersion = "3.12.16-20261211"
const runtimeURL = "https://github.com/astral-sh/python-build-standalone/releases/download/20261211/cpython-3.12.16%2B20261211-x86_64-pc-windows-msvc-install_only_stripped.tar.gz"
const runtimeSHA = "7e10570ab4d0c7b21560f86ddf8b2214f4192a9ec4428c57b8250adab68755cd"

func quotePython(s string) string { b, _ := json.Marshal(s); return string(b) }
func validTarget(dir, name string) (string, error) {
	if strings.Contains(name, ":") || strings.Contains(name, "\\") {
		return "", errors.New("Unexpected archive path")
	}
	p := filepath.Join(dir, filepath.FromSlash(name))
	rel, e := filepath.Rel(dir, p)
	if e != nil || rel == ".." || strings.HasPrefix(rel, ".."+string(os.PathSeparator)) || filepath.IsAbs(name) {
		return "", errors.New("Unsafe archive path")
	}
	return p, nil
}
func writeFile(p string, r io.Reader, size int64) error {
	if e := os.MkdirAll(filepath.Dir(p), 0755); e != nil {
		return e
	}
	f, e := os.OpenFile(p, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0644)
	if e != nil {
		return e
	}
	defer f.Close()
	n, e := io.Copy(f, io.LimitReader(r, size+1))
	if e != nil {
		return e
	}
	if n != size {
		return errors.New("Archive size mismatch")
	}
	return nil
}
func unpackZIP(blob []byte, dir string) error {
	zr, e := zip.NewReader(bytes.NewReader(blob), int64(len(blob)))
	if e != nil {
		return e
	}
	var total uint64
	for _, f := range zr.File {
		total += f.UncompressedSize64
		if total > 2*1024*1024*1024 {
			return errors.New("ZIP exceeds size limit")
		}
		p, e := validTarget(dir, f.Name)
		if e != nil {
			return e
		}
		if f.FileInfo().IsDir() {
			if e = os.MkdirAll(p, 0755); e != nil {
				return e
			}
			continue
		}
		if !f.Mode().IsRegular() {
			return errors.New("ZIP contains non-regular file")
		}
		rr, e := f.Open()
		if e != nil {
			return e
		}
		e = writeFile(p, rr, int64(f.UncompressedSize64))
		rr.Close()
		if e != nil {
			return e
		}
	}
	return nil
}
func unpackTar(archive, dir string) error {
	f, e := os.Open(archive)
	if e != nil {
		return e
	}
	defer f.Close()
	g, e := gzip.NewReader(f)
	if e != nil {
		return e
	}
	defer g.Close()
	tr := tar.NewReader(g)
	var total int64
	for {
		h, e := tr.Next()
		if e == io.EOF {
			break
		}
		if e != nil {
			return e
		}
		p, e := validTarget(dir, h.Name)
		if e != nil {
			return e
		}
		switch h.Typeflag {
		case tar.TypeDir:
			if e = os.MkdirAll(p, 0755); e != nil {
				return e
			}
		case tar.TypeReg, tar.TypeRegA:
			total += h.Size
			if h.Size < 0 || total > 2*1024*1024*1024 {
				return errors.New("Runtime archive too large")
			}
			if e = writeFile(p, tr, h.Size); e != nil {
				return e
			}
		default:
			return fmt.Errorf("Unexpected archive member: %s", h.Name)
		}
	}
	return nil
}
func digest(b []byte) string { h := sha256.Sum256(b); return hex.EncodeToString(h[:]) }
func prepareApp() (string, string, error) {
	home := os.Getenv("LOCALAPPDATA")
	if home == "" {
		return "", "", errors.New("LOCALAPPDATA is unavailable")
	}
	home = filepath.Join(home, "ChordStudio")
	if override := os.Getenv("CHORDSTUDIO_TEST_HOME"); override != "" && len(os.Args) > 1 && os.Args[1] == "--self-test" {
		home = override
	}
	apps := filepath.Join(home, "apps")
	if e := os.MkdirAll(apps, 0755); e != nil {
		return "", "", e
	}
	root := filepath.Join(apps, digest(payload)[:20])
	if _, e := os.Stat(filepath.Join(root, ".complete")); e != nil {
		tmp, e := os.MkdirTemp(apps, "extract-")
		if e != nil {
			return "", "", e
		}
		defer os.RemoveAll(tmp)
		if e = unpackZIP(payload, tmp); e != nil {
			return "", "", e
		}
		if e = os.WriteFile(filepath.Join(tmp, ".complete"), []byte("ok"), 0644); e != nil {
			return "", "", e
		}
		if e = os.Rename(tmp, root); e != nil {
			if _, e2 := os.Stat(filepath.Join(root, ".complete")); e2 != nil {
				return "", "", e
			}
		}
	}
	for _, name := range []string{"data", "engines", "data/logs"} {
		if e := os.MkdirAll(filepath.Join(home, filepath.FromSlash(name)), 0755); e != nil {
			return "", "", e
		}
	}
	for _, name := range []string{"btc", "chordino", "qm-vamp", "sonic-annotator", "vamp-pack"} {
		if e := os.MkdirAll(filepath.Join(home, "engines", name), 0755); e != nil {
			return "", "", e
		}
	}
	return root, home, nil
}
func downloadRuntime(path string) error {
	client := &http.Client{Timeout: 10 * time.Minute}
	req, e := http.NewRequest("GET", runtimeURL, nil)
	if e != nil {
		return e
	}
	req.Header.Set("User-Agent", "ChordStudio/2.2.0")
	res, e := client.Do(req)
	if e != nil {
		return e
	}
	defer res.Body.Close()
	if res.StatusCode != 200 {
		return fmt.Errorf("Runtime download HTTP %d", res.StatusCode)
	}
	f, e := os.Create(path)
	if e != nil {
		return e
	}
	h := sha256.New()
	n, e := io.Copy(io.MultiWriter(f, h), io.LimitReader(res.Body, 150*1024*1024+1))
	f.Close()
	if e != nil {
		return e
	}
	if n > 150*1024*1024 || hex.EncodeToString(h.Sum(nil)) != runtimeSHA {
		return errors.New("Runtime SHA-256 verification failed")
	}
	return nil
}
func bootstrap(root, home string, selfTest bool) (string, error) {
	base := filepath.Join(home, "runtime")
	if e := os.MkdirAll(base, 0755); e != nil {
		return "", e
	}
	// Separate runtime directories for the network and embedded builds.
	z, e := zip.NewReader(bytes.NewReader(runtimePayload), int64(len(runtimePayload)))
	if e != nil {
		return "", e
	}
	bundled := len(z.File) > 0
	key := runtimeVersion
	if bundled {
		key += "-" + digest(runtimePayload)[:12]
	}
	target := filepath.Join(base, key)
	py := filepath.Join(target, "python", "python.exe")
	test := []string{"-I", "-c", "import sys,numpy,scipy,imageio_ffmpeg; assert sys.version_info[:2]==(3,12); assert sys.maxsize>2**32"}
	if probe(root, py, test) {
		return py, nil
	}
	if selfTest && !bundled {
		return "", errors.New("Self-test needs the bundled runtime build or an existing runtime")
	}
	if !bundled && box("ChordStudio - First launch / Lan dau", "Download private Python runtime and audio libraries?\nInternet is required once. No system Python installation.\n\nTai runtime rieng va thu vien am thanh? Khong can cai Python vao Windows.", mbYesNo|mbIconInfo) != 6 {
		return "", errors.New("Setup cancelled")
	}
	tmp, e := os.MkdirTemp(base, "setup-")
	if e != nil {
		return "", e
	}
	defer os.RemoveAll(tmp)
	if bundled {
		if e = unpackZIP(runtimePayload, tmp); e != nil {
			return "", e
		}
	} else {
		// Display progress in the console used by the existing installer; no user commands required.
		allocated, _, _ := kernel32.NewProc("AllocConsole").Call()
		if allocated != 0 {
			defer kernel32.NewProc("FreeConsole").Call()
		}
		out, _ := os.OpenFile("CONOUT$", os.O_WRONLY, 0)
		if out != nil {
			fmt.Fprintln(out, "ChordStudio - Downloading private Python runtime and verifying SHA-256...")
			defer out.Close()
		}
		archive := filepath.Join(tmp, "runtime.tar.gz")
		if e = downloadRuntime(archive); e != nil {
			return "", e
		}
		if out != nil {
			fmt.Fprintln(out, "Extracting verified runtime...")
		}
		if e = unpackTar(archive, tmp); e != nil {
			return "", e
		}
		os.Remove(archive)
		p := filepath.Join(tmp, "python", "python.exe")
		if !probe(root, p, []string{"-I", "-m", "pip", "--version"}) {
			if e = setupCommand(home, p, []string{"-I", "-m", "ensurepip", "--upgrade"}); e != nil {
				return "", e
			}
		}
		if e = setupCommand(home, p, []string{"-I", "-m", "pip", "install", "--only-binary=:all:", "-r", filepath.Join(root, "requirements.txt")}); e != nil {
			return "", fmt.Errorf("Audio dependencies: %w", e)
		}
	}
	p := filepath.Join(tmp, "python", "python.exe")
	if !probe(root, p, test) {
		return "", errors.New("Private runtime import test failed")
	}
	// Avoid removing an existing runtime directory. Move a failed copy aside for diagnostics.
	if _, e = os.Stat(target); e == nil {
		if e = os.Rename(target, target+"-old-"+fmt.Sprint(time.Now().UnixNano())); e != nil {
			return "", e
		}
	}
	if e = os.Rename(tmp, target); e != nil {
		return "", e
	}
	if !probe(root, py, test) {
		return "", errors.New("Relocated private runtime failed its import test")
	}
	return py, nil
}
