@echo off
setlocal
cd /d "%~dp0"
python scripts\build_payload.py || exit /b 1
python launcher\make_resource.py || exit /b 1
if not exist dist mkdir dist
set GOOS=windows
set GOARCH=amd64
set CGO_ENABLED=0
pushd launcher
go build -trimpath -ldflags="-s -w -H=windowsgui" -o ..\dist\ChordStudio_v2.6.10.exe .
set ERR=%ERRORLEVEL%
popd
exit /b %ERR%
