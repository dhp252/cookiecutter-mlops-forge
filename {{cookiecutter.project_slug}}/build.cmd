@echo off
setlocal

if "%1"=="" (
    powershell -ExecutionPolicy Bypass -File build.ps1 help
) else (
    powershell -ExecutionPolicy Bypass -File build.ps1 %*
)

endlocal
