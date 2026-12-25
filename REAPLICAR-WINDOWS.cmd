@echo off
chcp 65001 >nul
echo Estilo Office + Adobe - reaplicando depois de uma atualizacao...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0instalar-windows.ps1" -Reaplicar %*
echo.
pause
