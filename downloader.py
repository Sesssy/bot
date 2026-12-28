"""
Downloader media untuk Ros Media Downloader Bot.

Mesinnya yt-dlp (video: YouTube, Reels IG, TikTok, X, Facebook, dll) dan
gallery-dl (foto/carousel IG) — dua-duanya gratis dan open source.
Hanya konten publik: tanpa login, tanpa cookies, tanpa bypass private/DRM.
Pakai untuk konten milikmu sendiri atau yang memang kamu punya haknya.
"""
import re
import shutil
import subprocess
from pathlib import Path
from urllib.parse import urlparse

ALLOWED_HOSTS = (
    "youtube.com", "youtu.be", "instagram.com", "tiktok.com",
    "x.com", "twitter.com", "facebook.com", "fb.watch",
    "threads.net", "vimeo.com", "pinterest.com", "pin.it",
)
MAX_MB = 45  # batas kirim file bot Telegram 50 MB, sisakan margin


class DownloadError(Exception):
    pass


def validate_url(text):
    """Ambil URL pertama dari teks dan pastikan host-nya dikenal."""
    m = re.search(r"https?://[^\s]+", text or "")
    if not m:
        raise DownloadError("Link-nya mana? Contoh: /dl https://youtu.be/xxxx")
    url = m.group(0).rstrip(").,")
    host = (urlparse(url).hostname or "").lower().removeprefix("www.").removeprefix("m.")
    if not any(host == h or host.endswith("." + h) for h in ALLOWED_HOSTS):
        raise DownloadError(
            f"Domain {host} belum kudukung. Yang bisa: YouTube, Instagram, "
            "TikTok, X/Twitter, Facebook, Threads, Vimeo, Pinterest.")
    return url


def _run(cmd, timeout=300):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except FileNotFoundError:
        raise DownloadError(
            f"{cmd[0]} belum terinstall. Jalankan: pip install -r requirements.txt")
    except subprocess.TimeoutExpired:
        raise DownloadError("Download kelamaan (>5 menit), kubatalkan. Coba video yang lebih pendek.")
    return p


def _files(outdir):
    return sorted(
        (p for p in Path(outdir).rglob("*")
         if p.is_file() and p.suffix.lower() not in (".part", ".ytdl", ".json")),
        key=lambda p: p.stat().st_size, reverse=True)


def download(url, outdir, audio_only=False):
    """Download ke outdir, kembalikan list Path hasil (maks 10 file)."""
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    if audio_only:
        fmt = ["-f", "ba/b", "-x", "--audio-format", "mp3"]
    else:
        # Maks 720p supaya muat dikirim balik lewat Telegram.
        fmt = ["-f", "bv*[height<=720]+ba/b[height<=720]/b",
               "--merge-output-format", "mp4"]
    cmd = ["yt-dlp", "--no-playlist", "--no-warnings",
           "--max-filesize", f"{MAX_MB}M",
           "-o", str(outdir / "%(title).80s.%(ext)s"), *fmt, url]
    p = _run(cmd)
    files = [f for f in _files(outdir) if f.stat().st_size <= MAX_MB * 1024 * 1024]
    if files:
        return files[:10]

    # Foto/carousel Instagram sering gagal di yt-dlp -> coba gallery-dl.
    if "instagram.com" in url and shutil.which("gallery-dl"):
        p2 = _run(["gallery-dl", "-d", str(outdir), url], timeout=180)
        files = [f for f in _files(outdir) if f.stat().st_size <= MAX_MB * 1024 * 1024]
        if files:
            return files[:10]
        p = p2

    err = (p.stderr or p.stdout or "").strip().splitlines()
    tail = err[-1] if err else "penyebab tidak diketahui"
    if "max-filesize" in (p.stdout + p.stderr) or "larger than" in (p.stdout + p.stderr):
        raise DownloadError(f"File-nya di atas {MAX_MB} MB, nggak muat dikirim bot Telegram. "
                            "Coba versi yang lebih pendek/kecil.")
    raise DownloadError(
        "Gagal download. Biasanya karena kontennya private, butuh login, "
        f"atau sudah dihapus. Detail: {tail[:200]}")
