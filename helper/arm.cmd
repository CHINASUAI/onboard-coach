@echo off
setlocal
set "MODE=--arm"
for %%D in ("%~dp0..") do if /i "%%~nxD"=="onboard-coach-030" set "MODE=--dev"
set "ELECTRON_RUN_AS_NODE=1"
if exist "%LOCALAPPDATA%\Programs\Mira\Mira.exe" (
  "%LOCALAPPDATA%\Programs\Mira\Mira.exe" "%~dp0once.mjs" %MODE%
) else (
  node "%~dp0once.mjs" %MODE%
)
if errorlevel 1 pause
