@echo off
setlocal
set "ELECTRON_RUN_AS_NODE=1"
if exist "%LOCALAPPDATA%\Programs\Mira\Mira.exe" (
  "%LOCALAPPDATA%\Programs\Mira\Mira.exe" "%~dp0once.mjs" --now
) else (
  node "%~dp0once.mjs" --now
)
if errorlevel 1 pause
