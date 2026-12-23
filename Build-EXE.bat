@echo off
setlocal
cd /d "%~dp0"
where python >nul 2>&1 || (echo Developer build needs Python. & pause & exit /b 1)
where go >nul 2>&1 || (echo Developer build needs Go. & pause & exit /b 1)
python scripts\build_payload.py %*
if errorlevel 1 (pause & exit /b 1)
set GOOS=windows
set GOARCH=amd64
set CGO_ENABLED=0
if not exist dist mkdir dist
go build -trimpath -ldflags="-s -w -H=windowsgui" -o dist\ChordStudio.exe launcher\main.go launcher\portable.go
if errorlevel 1 (echo Build failed. & pause & exit /b 1)
echo Built dist\ChordStudio.exe
pause
