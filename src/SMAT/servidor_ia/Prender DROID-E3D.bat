@echo off
chcp 65001 > nul
title DROID-E3D
cd /d "%~dp0"
"C:\Users\Morena\AppData\Local\Programs\Python\Python312\python.exe" -X utf8 prender_droid.py
if errorlevel 1 pause
