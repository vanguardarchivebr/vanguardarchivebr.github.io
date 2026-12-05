@echo off
cd /d "%~dp0"
py -3 scripts\admin_center.py
if errorlevel 1 pause
