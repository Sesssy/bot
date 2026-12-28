@echo off
REM Ros Media Downloader Bot - klik dua kali file ini di Windows.
REM Pertama kali: salin .env.example jadi .env dan isi token + Chat ID.
cd /d %~dp0
py -m pip install -r requirements.txt
py bot.py
pause
