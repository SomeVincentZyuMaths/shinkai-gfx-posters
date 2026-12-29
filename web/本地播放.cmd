@echo off
setlocal
node "%~dp0tools\preview.cjs" --open
if errorlevel 1 pause
endlocal
