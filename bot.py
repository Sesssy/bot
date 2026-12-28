#!/usr/bin/env python3
"""
Ros Media Downloader Bot — bot Telegram pribadi, 100% gratis.

Satu tugas saja: terima link media publik (YouTube, Instagram, TikTok, X,
Facebook, Threads, Vimeo, Pinterest), download, kirim balik filenya.
Mesin: yt-dlp + gallery-dl (gratis, open source). Tanpa login/cookies,
tanpa bypass konten private/berbayar/DRM.

Jalankan:  python3 bot.py     (konfigurasi di .env, lihat .env.example)
"""
import json
import mimetypes
import os
import shutil
import tempfile
import threading
import time
import urllib.request
import uuid
from pathlib import Path

import downloader

BASE = Path(__file__).resolve().parent

HELP = """Kirim link media publik, langsung kudownload dan kukirim balik filenya.

Contoh:
 https://www.instagram.com/reel/xxxx/
 https://youtu.be/xxxx
 /mp3 https://youtu.be/xxxx   <- audionya saja

Platform: YouTube, Instagram, TikTok, X/Twitter, Facebook, Threads, Vimeo, Pinterest.
Batas: video maks 720p / 45 MB (batas kirim file bot Telegram).
Hanya konten publik — akun private dan konten berbayar tidak bisa."""


def load_env(path=BASE / ".env"):
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


class Telegram:
    """Token dari .env (jalan di laptop) ATAU dari Secure Vault Muse
    (jalan di mesin JARVIS, token tidak pernah menyentuh file/chat)."""

    def __init__(self, token="", muse_credential=""):
        self.token = token
        self.muse_credential = muse_credential

    def _url(self, method):
        if self.muse_credential:
            import sys
            sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
            from dynamic_credentials import url_with_surrogate_path_segment
            # Credential tersimpan sebagai "bot<token>" (satu segmen URL utuh),
            # sesuai format https://api.telegram.org/bot<token>/METHOD
            return url_with_surrogate_path_segment(
                f"https://api.telegram.org/{{}}/{method}",
                self.muse_credential, allowed_hosts=["api.telegram.org"])
        return f"https://api.telegram.org/bot{self.token}/{method}"

    def call(self, method, payload=None, timeout=35):
        data = json.dumps(payload or {}).encode()
        req = urllib.request.Request(
            self._url(method), data=data,
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())

    def send(self, chat_id, text):
        self.call("sendMessage", {"chat_id": chat_id, "text": text[:4000]})

    def send_file(self, chat_id, path):
        path = Path(path)
        boundary = uuid.uuid4().hex
        ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        body = (
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{chat_id}\r\n"
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"document\"; "
            f"filename=\"{path.name}\"\r\nContent-Type: {ctype}\r\n\r\n"
        ).encode() + path.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
        req = urllib.request.Request(
            self._url("sendDocument"), data=body,
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read())


def download_job(tg, chat_id, arg, audio_only=False):
    """Thread sendiri supaya bot tetap responsif saat download jalan."""
    tmp = tempfile.mkdtemp(prefix="ros-dl-")
    try:
        url = downloader.validate_url(arg)
        tg.send(chat_id, "Lagi kudownload, tunggu sebentar…")
        files = downloader.download(url, tmp, audio_only=audio_only)
        for f in files:
            tg.send_file(chat_id, f)
        tg.send(chat_id, f"Beres, {len(files)} file terkirim.")
    except downloader.DownloadError as e:
        tg.send(chat_id, str(e))
    except Exception as e:
        tg.send(chat_id, f"Error tak terduga: {e}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def handle(tg, allowed, msg):
    chat_id = msg["chat"]["id"]
    text = (msg.get("text") or "").strip()
    if not text:
        return
    if text.startswith("/start"):
        if chat_id in allowed:
            tg.send(chat_id, HELP)
        else:
            tg.send(chat_id, f"Chat ID kamu: {chat_id}\n"
                             "Masukkan angka ini ke ALLOWED_CHAT_IDS di file .env, "
                             "lalu restart bot. Setelah itu bot cuma melayani kamu.")
        return
    if chat_id not in allowed:
        tg.send(chat_id, "Bot ini privat. Kirim /start untuk lihat Chat ID kamu.")
        return
    if text.startswith("/help"):
        tg.send(chat_id, HELP)
    elif text.startswith("/mp3"):
        threading.Thread(target=download_job,
                         args=(tg, chat_id, text[4:], True), daemon=True).start()
    elif "http" in text:  # link polos / /dl <link> sama saja
        threading.Thread(target=download_job,
                         args=(tg, chat_id, text, False), daemon=True).start()
    else:
        tg.send(chat_id, "Kirim link-nya saja, Ros.\n\n" + HELP)


def main():
    load_env()
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    muse_credential = os.environ.get("MUSE_CREDENTIAL", "").strip()
    if not token and not muse_credential:
        raise SystemExit("Token belum ada. Di laptop: isi TELEGRAM_BOT_TOKEN di .env. "
                         "Di mesin JARVIS: isi MUSE_CREDENTIAL=custom.telegram-downloader.")
    allowed = {int(x) for x in os.environ.get("ALLOWED_CHAT_IDS", "").split(",")
               if x.strip().lstrip("-").isdigit()}
    tg = Telegram(token, muse_credential)
    print("Ros Media Downloader Bot jalan. Ctrl+C buat berhenti.")
    offset = None
    while True:
        try:
            res = tg.call("getUpdates", {"timeout": 30, "offset": offset})
            for upd in res.get("result", []):
                offset = upd["update_id"] + 1
                if "message" in upd:
                    handle(tg, allowed, upd["message"])
        except KeyboardInterrupt:
            break
        except Exception as e:
            print("polling error:", e)
            time.sleep(5)


if __name__ == "__main__":
    main()
