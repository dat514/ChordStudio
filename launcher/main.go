//go:build windows

// ChordStudio's native Windows GUI entry point. No Go runtime installation needed.
package main

import (
	"encoding/json"
	"fmt"
	"io"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"syscall"
	"time"
	"unsafe"
)

var kernel32 = syscall.NewLazyDLL("kernel32.dll")
var messageBox = syscall.NewLazyDLL("user32.dll").NewProc("MessageBoxW")

const (
	mbIconInfo       = 0x40
	mbIconError      = 0x10
	mbYesNoCancel    = 0x03
	mbYesNo          = 0x04
	mbSetForeground  = 0x10000
	createNoWindow   = 0x08000000
	createNewConsole = 0x00000010
)

func box(title, text string, flags uintptr) uintptr {
	t, _ := syscall.UTF16PtrFromString(title)
	s, _ := syscall.UTF16PtrFromString(text)
	r, _, _ := messageBox.Call(0, uintptr(unsafe.Pointer(s)), uintptr(unsafe.Pointer(t)), flags|mbSetForeground)
	return r
}
func command(dir, path string, args []string, visible bool) *exec.Cmd {
	c := exec.Command(path, args...)
	c.Dir = dir
	c.Env = append(os.Environ(), "PYTHONUTF8=1", "PYTHONIOENCODING=utf-8", "PYTHONUNBUFFERED=1", "PYTHONNOUSERSITE=1", "PIP_DISABLE_PIP_VERSION_CHECK=1")
	flags := uint32(createNoWindow)
	if visible {
		flags = createNewConsole
	}
	c.SysProcAttr = &syscall.SysProcAttr{CreationFlags: flags, HideWindow: !visible}
	return c
}
func setupCommand(dir, path string, args []string) error {
	logs := filepath.Join(dir, "data", "logs")
	if e := os.MkdirAll(logs, 0755); e != nil {
		return e
	}
	lf, e := os.OpenFile(filepath.Join(logs, "launcher.log"), os.O_CREATE|os.O_APPEND|os.O_WRONLY, 0644)
	if e != nil {
		return e
	}
	defer lf.Close()
	allocated, _, _ := kernel32.NewProc("AllocConsole").Call()
	if allocated != 0 {
		defer kernel32.NewProc("FreeConsole").Call()
	}
	out, e := os.OpenFile("CONOUT$", os.O_WRONLY, 0)
	c := command(dir, path, args, false)
	c.Stdout = lf
	c.Stderr = lf
	if e == nil {
		defer out.Close()
		c.Stdout = io.MultiWriter(out, lf)
		c.Stderr = c.Stdout
		c.SysProcAttr.CreationFlags = 0
		c.SysProcAttr.HideWindow = false
		fmt.Fprintln(out, "ChordStudio - Preparing app dependencies...")
	}
	return c.Run()
}
func probe(dir, path string, args []string) bool { return command(dir, path, args, false).Run() == nil }
func fail(err error) {
	box("ChordStudio — Startup error", err.Error()+"\n\nSee data\\logs\\launcher.log in the selected ChordStudio folder if available.", mbIconError)
}
func run() error {
	// Prevent two launchers from writing the same private runtime at once.
	name, _ := syscall.UTF16PtrFromString("Local\\ChordStudio-Launcher-v2")
	mutex, _, _ := kernel32.NewProc("CreateMutexW").Call(0, 0, uintptr(unsafe.Pointer(name)))
	if mutex == 0 {
		return fmt.Errorf("Cannot create startup mutex")
	}
	defer kernel32.NewProc("CloseHandle").Call(mutex)
	wait, _, _ := kernel32.NewProc("WaitForSingleObject").Call(mutex, uintptr((20*time.Minute)/time.Millisecond))
	if wait != 0 && wait != 0x80 {
		return fmt.Errorf("Another ChordStudio setup is running")
	}
	defer kernel32.NewProc("ReleaseMutex").Call(mutex)
	if len(os.Args) > 1 && os.Args[1] == "--browse-engine-folder" {
		initial := defaultHome()
		if len(os.Args) > 2 {
			initial = os.Args[2]
		}
		selected, e := pickParent(initial)
		if e != nil {
			return e
		}
		return json.NewEncoder(os.Stdout).Encode(map[string]string{"path": selected})
	}
	if len(os.Args) > 1 && os.Args[1] == "--choose-storage" {
		old, e := readStorage()
		if e != nil {
			return e
		}
		if old == "" {
			old = defaultHome()
		}
		selected, e := chooseStorage(old)
		if e != nil {
			return e
		}
		if selected == "" {
			selected = old
		}
		return json.NewEncoder(os.Stdout).Encode(storagePreference{selected})
	}
	root, home, e := prepareApp()
	if e != nil {
		return e
	}
	if e = os.Setenv("CHORDSTUDIO_HOME", home); e != nil {
		return e
	}
	if len(os.Args) > 1 && os.Args[1] == "--self-test" {
		py, err := bootstrap(root, home, true)
		if err != nil {
			return err
		}
		return setupCommand(home, py, []string{"-c", "import numpy, scipy, imageio_ffmpeg; import sys; sys.path.insert(0," + quotePython(root) + "); import server; print('ChordStudio self-test OK')"})
	}
	exe, e := os.Executable()
	if e != nil {
		return e
	}
	if e = os.Setenv("CHORDSTUDIO_LAUNCHER", exe); e != nil {
		return e
	}
	cfg, e := storageConfig()
	if e != nil {
		return e
	}
	if e = os.Setenv("CHORDSTUDIO_STORAGE_CONFIG", cfg); e != nil {
		return e
	}
	version := struct {
		Version string `json:"version"`
	}{}
	raw, _ := os.ReadFile(filepath.Join(root, "version.json"))
	_ = json.Unmarshal(raw, &version)
	choice := box("ChordStudio "+version.Version+" — Chọn cách mở", "Choose how to open / Chọn cách mở:\n\nYES — Desktop window / Cửa sổ ứng dụng\nNO — Default browser / Trình duyệt\nCANCEL — Exit / Thoát", mbYesNoCancel|mbIconInfo)
	if choice != 6 && choice != 7 {
		return nil
	}
	mode := "--window"
	if choice == 7 {
		mode = "--browser"
	}
	vp, e := bootstrap(root, home, false)
	if e != nil {
		return e
	}
	pyw := filepath.Join(filepath.Dir(vp), "pythonw.exe")
	if _, e := os.Stat(pyw); e != nil {
		pyw = vp
	}
	logs := filepath.Join(home, "data", "logs")
	if e = os.MkdirAll(logs, 0755); e != nil {
		return e
	}
	lf, e := os.OpenFile(filepath.Join(logs, "launcher.log"), os.O_CREATE|os.O_APPEND|os.O_WRONLY, 0644)
	if e != nil {
		return e
	}
	defer lf.Close()
	fmt.Fprintf(lf, "Launching ChordStudio: %s %s\n", filepath.Base(pyw), mode)
	c := command(root, pyw, []string{filepath.Join(root, "desktop.py"), mode}, false)
	c.Stdout = lf
	c.Stderr = lf
	if e = c.Start(); e != nil {
		return e
	}
	return c.Process.Release()
}
func main() {
	if e := run(); e != nil && !strings.Contains(e.Error(), "cancelled") {
		if len(os.Args) > 1 && (os.Args[1] == "--self-test" || os.Args[1] == "--choose-storage" || os.Args[1] == "--browse-engine-folder") {
			fmt.Fprintln(os.Stderr, e)
			os.Exit(1)
		}
		fail(e)
	}
}
