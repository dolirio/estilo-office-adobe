@echo off
chcp 65001 >nul
echo Estilo Office + Adobe - desfazendo tudo...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0instalar-windows.ps1" -Restaurar %*
echo.
pause
