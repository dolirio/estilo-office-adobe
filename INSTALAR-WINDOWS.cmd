@echo off
chcp 65001 >nul
echo Estilo Office + Adobe - instalando...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0instalar-windows.ps1" %*
echo.
pause
