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
	"runtime"
	"strings"
	"syscall"
	"time"
	"unsafe"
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

// The small preference file remains outside the selected data folder so the next
// EXE can find that folder. Never move a Python environment automatically.
type storagePreference struct {
	Home string `json:"home"`
}

func storageConfig() (string, error) {
	base := os.Getenv("LOCALAPPDATA")
	if base == "" {
		return "", errors.New("LOCALAPPDATA is unavailable")
	}
	return filepath.Join(base, "ChordStudioLauncher", "storage.json"), nil
}
func defaultHome() string { return filepath.Join(os.Getenv("LOCALAPPDATA"), "ChordStudio") }
func readStorage() (string, error) {
	p, e := storageConfig()
	if e != nil {
		return "", e
	}
	raw, e := os.ReadFile(p)
	if os.IsNotExist(e) {
		return "", nil
	}
	if e != nil {
		return "", e
	}
	var cfg storagePreference
	if e = json.Unmarshal(raw, &cfg); e != nil {
		return "", e
	}
	if !filepath.IsAbs(cfg.Home) {
		return "", errors.New("Invalid saved data folder")
	}
	return filepath.Clean(cfg.Home), nil
}
func saveStorage(home string) error {
	p, e := storageConfig()
	if e != nil {
		return e
	}
	if e = os.MkdirAll(filepath.Dir(p), 0755); e != nil {
		return e
	}
	b, e := json.MarshalIndent(storagePreference{home}, "", "  ")
	if e != nil {
		return e
	}
	f, e := os.CreateTemp(filepath.Dir(p), "storage-*.tmp")
	if e != nil {
		return e
	}
	defer os.Remove(f.Name())
	_, e = f.Write(b)
	ce := f.Close()
	if e != nil {
		return e
	}
	if ce != nil {
		return ce
	}
	return os.Rename(f.Name(), p)
}

// Accept a new/empty dedicated directory, a marked ChordStudio home, or a
// recognizable legacy v2.2 home. Do not adopt unrelated populated folders.
func ensureHome(home string) error {
	if !filepath.IsAbs(home) || filepath.Dir(home) == home {
		return errors.New("Select a dedicated folder, not a drive root")
	}
	st, e := os.Lstat(home)
	if e == nil && !st.IsDir() {
		return errors.New("Data folder is not a directory")
	}
	if e != nil && !os.IsNotExist(e) {
		return e
	}
	if e = os.MkdirAll(home, 0755); e != nil {
		return e
	}
	marker := filepath.Join(home, ".chordstudio-home")
	if b, e := os.ReadFile(marker); e == nil && strings.TrimSpace(string(b)) == "ChordStudio storage v1" {
		return writableHome(home)
	}
	entries, e := os.ReadDir(home)
	if e != nil {
		return e
	}
	legacy := true
	for _, n := range []string{"apps", "data", "engines"} {
		st, e := os.Stat(filepath.Join(home, n))
		if e != nil || !st.IsDir() {
			legacy = false
			break
		}
	}
	if len(entries) > 0 && !legacy {
		return errors.New("Folder is not empty and is not a ChordStudio data folder. Choose an empty folder or another parent folder.")
	}
	if e = writableHome(home); e != nil {
		return e
	}
	return os.WriteFile(marker, []byte("ChordStudio storage v1\n"), 0644)
}
func writableHome(home string) error {
	f, e := os.CreateTemp(home, ".write-test-")
	if e != nil {
		return fmt.Errorf("Cannot write to %s: %w", home, e)
	}
	name := f.Name()
	e = f.Close()
	os.Remove(name)
	return e
}

// Native Windows shell folder chooser. No dependency on Python or PowerShell.
type browseInfo struct {
	Owner, Root        uintptr
	DisplayName, Title *uint16
	Flags              uint32
	Callback, Param    uintptr
	Image              int32
}

var browseCallback = syscall.NewCallback(func(hwnd, msg, lparam, data uintptr) uintptr {
	if msg == 1 && data != 0 {
		syscall.NewLazyDLL("user32.dll").NewProc("SendMessageW").Call(hwnd, 0x467, 1, data)
	}
	return 0
})

func pickParent(initial string) (string, error) {
	runtime.LockOSThread()
	defer runtime.UnlockOSThread()
	ole := syscall.NewLazyDLL("ole32.dll")
	h, _, _ := ole.NewProc("CoInitializeEx").Call(0, 2)
	if int32(h) < 0 {
		return "", fmt.Errorf("Cannot initialize folder picker (0x%x)", uint32(h))
	}
	defer ole.NewProc("CoUninitialize").Call()
	shell := syscall.NewLazyDLL("shell32.dll")
	title, _ := syscall.UTF16PtrFromString("Choose a folder for ChordStudio data / Chon thu muc luu model va du lieu")
	start, _ := syscall.UTF16PtrFromString(initial)
	display := make([]uint16, 260)
	bi := browseInfo{DisplayName: &display[0], Title: title, Flags: 0x41, Callback: browseCallback, Param: uintptr(unsafe.Pointer(start))}
	pidl, _, _ := shell.NewProc("SHBrowseForFolderW").Call(uintptr(unsafe.Pointer(&bi)))
	runtime.KeepAlive(start)
	runtime.KeepAlive(title)
	runtime.KeepAlive(display)
	if pidl == 0 {
		return "", nil
	}
	defer ole.NewProc("CoTaskMemFree").Call(pidl)
	path := make([]uint16, 260)
	ok, _, _ := shell.NewProc("SHGetPathFromIDListW").Call(pidl, uintptr(unsafe.Pointer(&path[0])))
	if ok == 0 {
		return "", errors.New("Choose a local filesystem folder")
	}
	return syscall.UTF16ToString(path), nil
}
func chooseStorage(initial string) (string, error) {
	for {
		picked, e := pickParent(initial)
		if e != nil || picked == "" {
			return "", e
		}
		picked = filepath.Clean(picked)
		home := picked
		// Reuse a known storage root; otherwise create a dedicated ChordStudio child.
		if _, e = os.Stat(filepath.Join(picked, ".chordstudio-home")); e != nil && !strings.EqualFold(filepath.Base(picked), "ChordStudio") {
			home = filepath.Join(picked, "ChordStudio")
		}
		if box("ChordStudio - Storage", "Use this data folder? / Dung thu muc nay?\n\n"+home+"\n\nExisting files stay in their original folder. / Khong tu dong di chuyen du lieu cu.", mbYesNo|mbIconInfo) != 6 {
			initial = picked
			continue
		}
		if e = ensureHome(home); e != nil {
			box("ChordStudio - Storage", e.Error(), mbIconError)
			initial = picked
			continue
		}
		if e = saveStorage(home); e != nil {
			return "", e
		}
		return home, nil
	}
}
func resolveHome() (string, error) {
	if override := os.Getenv("CHORDSTUDIO_TEST_HOME"); override != "" && len(os.Args) > 1 && os.Args[1] == "--self-test" {
		return override, nil
	}
	home, e := readStorage()
	if e != nil {
		return "", e
	}
	if home == "" {
		def := defaultHome()
		choice := box("ChordStudio - Data location", "Choose a custom data folder? / Chon thu muc luu du lieu rieng?\n\nYES - Choose drive/folder / Chon thu muc\nNO - Use existing/default / Dung mac dinh:\n"+def+"\nCANCEL - Exit / Thoat", mbYesNoCancel|mbIconInfo)
		if choice == 6 {
			home, e = chooseStorage(filepath.Dir(def))
			if e != nil {
				return "", e
			}
			if home == "" {
				return "", errors.New("Setup cancelled")
			}
		}
		if choice == 7 {
			home = def
			if e = ensureHome(home); e != nil {
				return "", e
			}
			if e = saveStorage(home); e != nil {
				return "", e
			}
		}
		if home == "" {
			return "", errors.New("Setup cancelled")
		}
	}
	if e = ensureHome(home); e != nil {
		if box("ChordStudio - Storage", e.Error()+"\n\nChoose another data folder? / Chon thu muc khac?", mbYesNo|mbIconError) != 6 {
			return "", errors.New("Setup cancelled")
		}
		home, e = chooseStorage(filepath.Dir(defaultHome()))
		if e != nil {
			return "", e
		}
		if home == "" {
			return "", errors.New("Setup cancelled")
		}
	}
	return home, nil
}
func prepareApp() (string, string, error) {
	home, e := resolveHome()
	if e != nil {
		return "", "", e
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
	req.Header.Set("User-Agent", "ChordStudio/2.2.1")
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
