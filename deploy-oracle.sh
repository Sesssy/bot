#!/usr/bin/env bash
# Setup Ros Media Downloader Bot di VM Ubuntu (Oracle Always Free).
# Jalankan dari folder bot:  bash deploy-oracle.sh
set -euo pipefail
cd "$(dirname "$0")"
BOT_DIR="$(pwd)"
BOT_USER="$(whoami)"

sudo apt-get update -y
sudo apt-get install -y python3 python3-venv ffmpeg unzip

python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt

if [ ! -f .env ]; then
  cp .env.example .env
  echo ""
  echo "File .env dibuat. Isi dulu tokennya:  nano .env"
  echo "TELEGRAM_BOT_TOKEN=<token dari BotFather, tanpa kata bot>"
  echo "ALLOWED_CHAT_IDS=   (kosongkan dulu, isi setelah /start ke bot)"
  echo "Lalu jalankan lagi:  bash deploy-oracle.sh"
  exit 0
fi

sudo tee /etc/systemd/system/ros-downloader.service > /dev/null <<EOF
[Unit]
Description=Ros Media Downloader Bot
After=network-online.target
Wants=network-online.target

[Service]
User=$BOT_USER
WorkingDirectory=$BOT_DIR
Environment=PATH=$BOT_DIR/.venv/bin:/usr/local/bin:/usr/bin:/bin
ExecStart=$BOT_DIR/.venv/bin/python bot.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable --now ros-downloader
sudo systemctl --no-pager status ros-downloader | head -12
echo ""
echo "Bot jalan sebagai service. Log:  journalctl -u ros-downloader -f"
echo "Update yt-dlp berkala:  .venv/bin/pip install -U yt-dlp gallery-dl && sudo systemctl restart ros-downloader"
