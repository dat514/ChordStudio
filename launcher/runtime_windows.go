package main

import (
	"archive/tar"
	"compress/gzip"
	"context"
	"crypto/sha256"
	"errors"
	"fmt"
	"io"
	"net/http"
	"os"
	"path/filepath"
	"strings"
	"time"
)

type runtimeSpec struct{ folder, version, url, hash string }

var baseRuntime = runtimeSpec{"3.12.16-20261211-official", "3,12", "https://github.com/astral-sh/python-build-standalone/releases/download/20261211/cpython-3.12.16%2B20261211-x86_64-pc-windows-msvc-install_only_stripped.tar.gz", "7e10570ab4d0c7b21560f86ddf8b2214f4192a9ec4428c57b8250adab68755cd"}
var pitchRuntime = runtimeSpec{"3.10.19-20260211-pitch", "3,10", "https://github.com/astral-sh/python-build-standalone/releases/download/20260211/cpython-3.10.19%2B20260211-x86_64-pc-windows-msvc-install_only_stripped.tar.gz", "b892f2c7eb0a04611688d6df7567a2745a204aac694d6d1c56c75b0717dab2d6"}

func unpackRuntime(archive, dest string) error {
	f, e := os.Open(archive)
	if e != nil {
		return e
	}
	defer f.Close()
	gz, e := gzip.NewReader(f)
	if e != nil {
		return e
	}
	defer gz.Close()
	t := tar.NewReader(gz)
	var total int64
	for {
		h, e := t.Next()
		if e == io.EOF {
			break
		}
		if e != nil {
			return e
		}
		name := filepath.FromSlash(h.Name)
		p := filepath.Join(dest, name)
		rel, e := filepath.Rel(dest, p)
		if e != nil || filepath.IsAbs(name) || strings.ContainsAny(name, ":\x00") || rel == ".." || strings.HasPrefix(rel, ".."+string(os.PathSeparator)) {
			return errors.New("invalid runtime archive path")
		}
		// Only the publisher's regular files/directories are accepted, never links.
		switch h.Typeflag {
		case tar.TypeDir:
			if e = os.MkdirAll(p, 0700); e != nil {
				return e
			}
		case tar.TypeReg, tar.TypeRegA:
			total += h.Size
			if h.Size < 0 || total > 1024*1024*1024 {
				return errors.New("runtime archive too large")
			}
			if e = os.MkdirAll(filepath.Dir(p), 0700); e != nil {
				return e
			}
			out, e := os.OpenFile(p, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0600)
			if e != nil {
				return e
			}
			_, e = io.Copy(out, t)
			ce := out.Close()
			if e != nil {
				return e
			}
			if ce != nil {
				return ce
			}
		default:
			return fmt.Errorf("unsupported runtime archive entry %s", h.Name)
		}
	}
	return nil
}

func runtimeProbe(py string, spec runtimeSpec, base bool) bool {
	if !isFile(py) {
		return false
	}
	ctx, cancel := context.WithTimeout(context.Background(), 60*time.Second)
	defer cancel()
	code := "import sys,venv,ensurepip; assert sys.version_info[:2]==(" + spec.version + ") and sys.maxsize>2**32"
	if base {
		code += "; import numpy,scipy,imageio_ffmpeg; assert imageio_ffmpeg.get_ffmpeg_exe()"
	}
	return hiddenCommand(ctx, py, "-I", "-c", code).Run() == nil
}

func installRuntime(home string, spec runtimeSpec, base bool, log io.Writer) (string, error) {
	root := filepath.Join(home, "runtime")
	if e := os.MkdirAll(root, 0700); e != nil {
		return "", e
	}
	dst := filepath.Join(root, spec.folder)
	py := filepath.Join(dst, "python", "python.exe")
	if runtimeProbe(py, spec, base) {
		return py, nil
	}
	// Reuse a valid unpacked runtime after a failed pip install; never remove an old runtime.
	if !runtimeProbe(py, spec, false) {
		if isDir(dst) {
			dst = dst + "-repair-" + fmt.Sprint(time.Now().UnixNano())
			py = filepath.Join(dst, "python", "python.exe")
		}
		tmp, e := os.MkdirTemp(root, ".runtime-")
		if e != nil {
			return "", e
		}
		defer os.RemoveAll(tmp)
		archive := filepath.Join(tmp, "runtime.tar.gz")
		fmt.Fprintln(log, "Downloading / Tai Python", spec.version, "from GitHub...")
		client := &http.Client{Timeout: 15 * time.Minute}
		resp, e := client.Get(spec.url)
		if e != nil {
			return "", e
		}
		defer resp.Body.Close()
		if resp.StatusCode != 200 {
			return "", fmt.Errorf("runtime download HTTP %d", resp.StatusCode)
		}
		f, e := os.Create(archive)
		if e != nil {
			return "", e
		}
		hash := sha256.New()
		n, e := io.Copy(io.MultiWriter(f, hash), io.LimitReader(resp.Body, 200*1024*1024+1))
		ce := f.Close()
		if e != nil {
			return "", e
		}
		if ce != nil {
			return "", ce
		}
		if n > 200*1024*1024 || fmt.Sprintf("%x", hash.Sum(nil)) != spec.hash {
			return "", errors.New("runtime SHA-256 mismatch; no files executed")
		}
		fmt.Fprintln(log, "SHA-256 OK; extracting / Dang giai nen...")
		extracted := filepath.Join(tmp, "extract")
		if e = os.MkdirAll(extracted, 0700); e != nil {
			return "", e
		}
		if e = unpackRuntime(archive, extracted); e != nil {
			return "", e
		}
		if !isFile(filepath.Join(extracted, "python", "python.exe")) {
			return "", errors.New("python.exe missing")
		}
		if e = os.Rename(extracted, dst); e != nil {
			return "", e
		}
	}
	if !runtimeProbe(py, spec, false) {
		return "", errors.New("Python runtime failed its version/venv probe")
	}
	if base {
		ctx, cancel := context.WithTimeout(context.Background(), 30*time.Minute)
		defer cancel()
		for _, args := range [][]string{{"-I", "-m", "ensurepip", "--upgrade"}, {"-I", "-m", "pip", "--isolated", "install", "--only-binary=:all:", "--progress-bar", "on", "--index-url", "https://pypi.org/simple", "numpy>=1.26,<3", "scipy>=1.11,<2", "imageio-ffmpeg>=0.5,<1"}, {"-I", "-m", "pip", "check"}} {
			fmt.Fprintln(log, "Python", strings.Join(args, " "))
			cmd := hiddenCommand(ctx, py, args...)
			cmd.Stdout = log
			cmd.Stderr = log
			if e := cmd.Run(); e != nil {
				return "", e
			}
		}
	}
	if !runtimeProbe(py, spec, base) {
		return "", errors.New("Runtime dependency verification failed")
	}
	fmt.Fprintln(log, "Runtime verified / Da kiem tra:", py)
	return py, nil
}
