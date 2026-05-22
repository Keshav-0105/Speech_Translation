@echo off
:: LinguaCast Git Repo Setup Launcher
:: Double-click to execute the PowerShell initialization script with bypassed execution policies

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0initialize_git.ps1"
pause
