// ChordStudio Windows launcher: private runtime, verified payload, preserved user data.
package main

import (
	"archive/zip"
	"bytes"
	"context"
	"crypto/sha256"
	_ "embed"
	"encoding/base64"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"syscall"
	"time"
	"unicode/utf16"
	"unsafe"
)

//go:embed app.zip
var payload []byte

const noWindow = 0x08000000

var user32 = syscall.NewLazyDLL("user32.dll")
var kernel32 = syscall.NewLazyDLL("kernel32.dll")

func message(s string, flags uintptr) uintptr {
	text, _ := syscall.UTF16PtrFromString(s)
	title, _ := syscall.UTF16PtrFromString("ChordStudio 2.6.10")
	r, _, _ := user32.NewProc("MessageBoxW").Call(0, uintptr(unsafe.Pointer(text)), uintptr(unsafe.Pointer(title)), flags)
	return r
}
func configPath() string {
	return filepath.Join(os.Getenv("LOCALAPPDATA"), "ChordStudioLauncher", "storage.json")
}

type preference struct {
	Home string `json:"home"`
}

func configHome() string {
	b, e := os.ReadFile(configPath())
	var p preference
	if e == nil && json.Unmarshal(b, &p) == nil && filepath.IsAbs(p.Home) {
		return filepath.Clean(p.Home)
	}
	return ""
}
func saveHome(home string) error {
	p := configPath()
	if err := os.MkdirAll(filepath.Dir(p), 0700); err != nil {
		return err
	}
	b, _ := json.MarshalIndent(preference{home}, "", "  ")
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
func isDir(p string) bool  { i, e := os.Stat(p); return e == nil && i.IsDir() }
func isFile(p string) bool { i, e := os.Stat(p); return e == nil && i.Mode().IsRegular() }
func hiddenCommand(ctx context.Context, p string, args ...string) *exec.Cmd {
	c := exec.CommandContext(ctx, p, args...)
	c.SysProcAttr = &syscall.SysProcAttr{HideWindow: true, CreationFlags: noWindow}
	return c
}
func chooseFolder(start, desc string) (string, error) {
	ps := filepath.Join(os.Getenv("SystemRoot"), "System32", "WindowsPowerShell", "v1.0", "powershell.exe")
	script := `$ErrorActionPreference='Stop'; [Console]::OutputEncoding=[System.Text.UTF8Encoding]::new($false); Add-Type -AssemblyName System.Windows.Forms; $d=New-Object System.Windows.Forms.FolderBrowserDialog; $d.Description=$env:CS_PICK_DESC; $d.ShowNewFolderButton=$true; if(Test-Path -LiteralPath $env:CS_PICK_START -PathType Container){$d.SelectedPath=$env:CS_PICK_START}; $owner=New-Object System.Windows.Forms.Form; $owner.ShowInTaskbar=$false; $owner.TopMost=$true; $owner.Opacity=0; $owner.Size=New-Object System.Drawing.Size(1,1); $owner.StartPosition=[System.Windows.Forms.FormStartPosition]::CenterScreen; $owner.Show(); $owner.Activate(); try{if($d.ShowDialog($owner) -eq [System.Windows.Forms.DialogResult]::OK){[Console]::WriteLine($d.SelectedPath)}}finally{$d.Dispose();$owner.Close();$owner.Dispose()}`
	u := utf16.Encode([]rune(script))
	data := make([]byte, len(u)*2)
	for i, v := range u {
		data[2*i] = byte(v)
		data[2*i+1] = byte(v >> 8)
	}
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Minute)
	defer cancel()
	c := hiddenCommand(ctx, ps, "-NoLogo", "-NoProfile", "-STA", "-EncodedCommand", base64.StdEncoding.EncodeToString(data))
	c.Env = append(os.Environ(), "CS_PICK_START="+start, "CS_PICK_DESC="+desc)
	b, e := c.Output()
	if e != nil {
		return "", fmt.Errorf("folder picker: %w", e)
	}
	p := strings.TrimSpace(string(b))
	if p == "" {
		return "", nil
	}
	if !filepath.IsAbs(p) || !isDir(p) {
		return "", errors.New("Invalid folder")
	}
	return filepath.Clean(p), nil
}
func runtimeCandidates(home string) []string {
	r := filepath.Join(home, "runtime")
	out := []string{filepath.Join(r, "3.12.16-20261211", "python", "python.exe"), filepath.Join(r, "python", "python.exe"), filepath.Join(r, "python.exe")}
	dirs, _ := os.ReadDir(r)
	for _, d := range dirs {
		if d.IsDir() && !strings.HasPrefix(d.Name(), "ui-") {
			out = append(out, filepath.Join(r, d.Name(), "python", "python.exe"), filepath.Join(r, d.Name(), "python.exe"))
		}
	}
	return out
}
func existingHome(p string) string {
	for _, h := range []string{p, filepath.Join(p, "ChordStudio"), filepath.Join(p, "Models", "ChordStudio")} {
		if filepath.IsAbs(h) && isDir(filepath.Join(h, "data")) {
			for _, py := range runtimeCandidates(h) {
				if isFile(py) {
					return h
				}
			}
		}
	}
	return ""
}
func selectedHome(p string) string {
	if h := existingHome(p); h != "" {
		return h
	}
	if isDir(filepath.Join(p, "data")) || isDir(filepath.Join(p, "runtime")) || strings.EqualFold(filepath.Base(p), "ChordStudio") {
		return p
	}
	return filepath.Join(p, "ChordStudio")
}
func getHome() (string, error) {
	saved := configHome()
	if saved != "" {
		return saved, nil
	}
	self, _ := os.Executable()
	defaultHome := filepath.Join(os.Getenv("LOCALAPPDATA"), "ChordStudio")
	for _, p := range []string{filepath.Dir(self), defaultHome} {
		if h := existingHome(p); h != "" {
			return h, saveHome(h)
		}
	}
	r := message("First launch / Khoi dong lan dau\n\nYes: use the default folder / Dung thu muc mac dinh\n"+defaultHome+"\n\nNo: select another folder or existing installation / Chon thu muc khac hoac ban cu\nCancel: exit / Thoat", 0x23)
	if r == 2 {
		return "", nil
	}
	h := defaultHome
	if r == 7 {
		p, e := chooseFolder(defaultHome, "Choose a storage folder / Chon thu muc luu tru")
		if e != nil || p == "" {
			return "", e
		}
		h = selectedHome(p)
	}
	if r != 6 && r != 7 {
		return "", nil
	}
	return h, saveHome(h)
}
func findPython(home string) (string, error) {
	seen := map[string]bool{}
	for _, p := range runtimeCandidates(home) {
		if seen[p] || !isFile(p) {
			continue
		}
		seen[p] = true
		ctx, cancel := context.WithTimeout(context.Background(), 45*time.Second)
		cmd := hiddenCommand(ctx, p, "-I", "-c", "import sys,numpy,scipy,imageio_ffmpeg; assert sys.version_info[:2]==(3,12) and sys.maxsize>2**32")
		e := cmd.Run()
		cancel()
		if e == nil {
			return p, nil
		}
	}
	return "", errors.New("Private Python 3.12 x64 not ready")
}
func unpack(home string) (string, error) {
	hash := fmt.Sprintf("%x", sha256.Sum256(payload))[:12]
	parent := filepath.Join(home, "apps")
	dst := filepath.Join(parent, "2.6.10-"+hash)
	if err := os.MkdirAll(parent, 0700); err != nil {
		return "", err
	}
	z, e := zip.NewReader(bytes.NewReader(payload), int64(len(payload)))
	if e != nil {
		return "", e
	}
	// Verify all installed files before reusing the app cache. No data/engines/runtime writes.
	matches := func() bool {
		for _, f := range z.File {
			if f.FileInfo().IsDir() {
				continue
			}
			b, e := os.ReadFile(filepath.Join(dst, filepath.FromSlash(f.Name)))
			if e != nil {
				return false
			}
			r, e := f.Open()
			if e != nil {
				return false
			}
			want, e := io.ReadAll(r)
			r.Close()
			if e != nil || !bytes.Equal(b, want) {
				return false
			}
		}
		return true
	}
	if matches() {
		return dst, nil
	}
	if _, e = os.Stat(dst); e == nil {
		return "", fmt.Errorf("Existing app cache is incomplete: %s. Rename only this app-cache folder and retry (do not delete models or data).", dst)
	}
	tmp, e := os.MkdirTemp(parent, ".rebuild-")
	if e != nil {
		return "", e
	}
	defer os.RemoveAll(tmp)
	for _, f := range z.File {
		name := filepath.FromSlash(f.Name)
		p := filepath.Join(tmp, name)
		rel, e := filepath.Rel(tmp, p)
		if e != nil || filepath.IsAbs(name) || rel == ".." || strings.HasPrefix(rel, ".."+string(os.PathSeparator)) {
			return "", errors.New("Invalid embedded path")
		}
		if f.FileInfo().IsDir() {
			if e = os.MkdirAll(p, 0700); e != nil {
				return "", e
			}
			continue
		}
		if !f.Mode().IsRegular() {
			return "", errors.New("Non-regular embedded file")
		}
		if e = os.MkdirAll(filepath.Dir(p), 0700); e != nil {
			return "", e
		}
		r, e := f.Open()
		if e != nil {
			return "", e
		}
		o, e := os.OpenFile(p, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0600)
		if e != nil {
			r.Close()
			return "", e
		}
		_, e = io.Copy(o, r)
		ce := o.Close()
		r.Close()
		if e != nil {
			return "", e
		}
		if ce != nil {
			return "", ce
		}
	}
	if e = os.Rename(tmp, dst); e != nil {
		if matches() {
			return dst, nil
		}
		return "", e
	}
	return dst, nil
}
func run() error {
	args := os.Args[1:]
	saved := configHome()
	if len(args) > 0 && args[0] == "--browse-engine-folder" {
		start := saved
		if len(args) > 1 {
			start = args[1]
		}
		p, e := chooseFolder(start, "Select model folder / Chon thu muc model")
		if e != nil {
			return e
		}
		return json.NewEncoder(os.Stdout).Encode(map[string]interface{}{"path": p, "cancelled": p == ""})
	}
	if len(args) > 0 && args[0] == "--choose-storage" {
		p, e := chooseFolder(saved, "Select an existing ChordStudio data folder")
		if e != nil {
			return e
		}
		if p == "" {
			return nil
		}
		return saveHome(selectedHome(p))
	}
	if len(args) > 0 && args[0] == "--ensure-pitch-runtime" {
		h := os.Getenv("CHORDSTUDIO_HOME")
		if !filepath.IsAbs(h) {
			return errors.New("Missing ChordStudio home")
		}
		logDir := filepath.Join(h, "data", "logs")
		if e := os.MkdirAll(logDir, 0700); e != nil {
			return e
		}
		f, e := os.OpenFile(filepath.Join(logDir, "pitch-runtime.log"), os.O_CREATE|os.O_APPEND|os.O_WRONLY, 0600)
		if e != nil {
			return e
		}
		defer f.Close()
		p, e := installRuntime(h, pitchRuntime, false, io.MultiWriter(f, os.Stderr))
		if e != nil {
			return e
		}
		return json.NewEncoder(os.Stdout).Encode(map[string]string{"python": p})
	}
	// Prevent concurrent extraction / startup. Desktop process has its own lifetime mutex.
	n, _ := syscall.UTF16PtrFromString(`Local\ChordStudio-Launcher-260`)
	handle, _, _ := kernel32.NewProc("CreateMutexW").Call(0, 0, uintptr(unsafe.Pointer(n)))
	if handle == 0 {
		return errors.New("Cannot create startup mutex")
	}
	defer kernel32.NewProc("CloseHandle").Call(handle)
	wait, _, _ := kernel32.NewProc("WaitForSingleObject").Call(handle, 0)
	if wait != 0 && wait != 0x80 {
		return errors.New("ChordStudio is already starting.")
	}
	defer kernel32.NewProc("ReleaseMutex").Call(handle)
	h, e := getHome()
	if e != nil || h == "" {
		return e
	}
	logs := filepath.Join(h, "data", "logs")
	if e = os.MkdirAll(logs, 0700); e != nil {
		return e
	}
	log, e := os.OpenFile(filepath.Join(logs, "launcher.log"), os.O_CREATE|os.O_APPEND|os.O_WRONLY, 0600)
	if e != nil {
		return e
	}
	defer log.Close()
	fmt.Fprintln(log, time.Now(), "ChordStudio 2.6.10; home:", h)
	py, e := findPython(h)
	if e != nil {
		if message("ChordStudio needs its private Python runtime and audio libraries. Download and install now? Internet is required; no system Python or administrator rights needed.\n\nCan tai runtime rieng va thu vien am thanh. Tiep tuc?", 0x24) != 6 {
			return nil
		}
		kernel32.NewProc("AllocConsole").Call()
		con, _ := os.OpenFile("CONOUT$", os.O_WRONLY, 0)
		var output io.Writer = log
		if con != nil {
			output = io.MultiWriter(log, con)
		}
		py, e = installRuntime(h, baseRuntime, true, output)
		if con != nil {
			con.Close()
		}
		kernel32.NewProc("FreeConsole").Call()
		if e != nil {
			fmt.Fprintln(log, e)
			return fmt.Errorf("Runtime setup failed. Retry after checking your connection. See %s: %w", log.Name(), e)
		}
	}
	app, e := unpack(h)
	if e != nil {
		fmt.Fprintln(log, e)
		return e
	}
	self, e := os.Executable()
	if e != nil {
		return e
	}
	env := append(os.Environ(), "CHORDSTUDIO_HOME="+h, "CHORDSTUDIO_LAUNCHER="+self, "CHORDSTUDIO_STORAGE_CONFIG="+configPath(), "PYTHONUTF8=1", "PYTHONIOENCODING=utf-8", "PIP_PROGRESS_BAR=on")
	ctx, cancel := context.WithTimeout(context.Background(), 60*time.Second)
	defer cancel()
	probe := hiddenCommand(ctx, py, "-I", "-c", "import sys; sys.path.insert(0,sys.argv[1]); import server; print('ChordStudio self-test OK')", app)
	probe.Dir = app
	probe.Env = env
	probe.Stdout = log
	probe.Stderr = log
	if e = probe.Run(); e != nil {
		return fmt.Errorf("Application import test failed. See %s: %w", log.Name(), e)
	}
	if len(args) > 0 && args[0] == "--self-test" {
		fmt.Fprintln(log, "Self-test OK")
		message("ChordStudio self-test OK", 0x40)
		return nil
	}
	// Do not start an incompatible app on the shared port. Use the verified runtime.
	guardCtx, guardCancel := context.WithTimeout(context.Background(), 8*time.Second)
	defer guardCancel()
	guard := hiddenCommand(guardCtx, py, "-I", "-c", `import hashlib,json,sys,urllib.request
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
try:
    with opener.open('http://127.0.0.1:8765/api/desktop/status',timeout=2) as r:
        d=json.load(r)
except (OSError,ValueError):
    sys.exit(0)
expected=hashlib.sha256(sys.argv[1].lower().encode()).hexdigest()[:20]
sys.exit(0 if d.get('instance')==expected else 3)`, app)
	guard.Env = env
	if e = guard.Run(); e != nil {
		return errors.New("Another ChordStudio version may be open. Quit the old application (Settings > Quit), then open this EXE again.")
	}
	runArgs := []string{filepath.Join(app, "desktop.py"), "--window"}
	if len(args) > 0 && args[0] == "--browser" {
		runArgs[1] = "--browser"
	}
	c := exec.Command(py, runArgs...)
	c.SysProcAttr = &syscall.SysProcAttr{HideWindow: true, CreationFlags: noWindow}
	c.Dir = app
	c.Env = env
	c.Stdout = log
	c.Stderr = log
	if e = c.Start(); e != nil {
		return e
	}
	fmt.Fprintln(log, "Started", py, app)
	return c.Process.Release()
}
func main() {
	if e := run(); e != nil {
		fmt.Fprintln(os.Stderr, e)
		if len(os.Args) == 1 || os.Args[1] != "--browse-engine-folder" && os.Args[1] != "--choose-storage" && os.Args[1] != "--ensure-pitch-runtime" {
			message(e.Error(), 0x10)
		}
		os.Exit(1)
	}
}
