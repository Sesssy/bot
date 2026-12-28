# Ros Media Downloader Bot — bot Telegram gratis

Satu tugas: terima link media publik, download, kirim balik filenya ke chat.
YouTube, Instagram (Reels/foto/carousel), TikTok, X/Twitter, Facebook,
Threads, Vimeo, Pinterest. `/mp3 <link>` untuk audionya saja.

**Biaya: Rp0.** BotFather + Telegram Bot API gratis, mesinnya yt-dlp +
gallery-dl (gratis, open source), tidak ada API berbayar.

## Bot ini jalan di mana? (soal laptop)

Bot adalah program yang harus hidup di suatu mesin:

- **Di laptopmu** → bergantung penuh: laptop mati/sleep = bot offline.
  Pesan yang kamu kirim saat bot mati disimpan Telegram ±24 jam dan
  diproses saat bot hidup lagi, tapi download-nya jelas menunggu.
- **Di mesin JARVIS (Muse)** → laptopmu bebas mati, bot tetap jalan dan
  download memakai internet mesin JARVIS. Ini opsi yang direkomendasikan
  dan tetap gratis. Catatan jujur: mesin JARVIS sesekali restart untuk
  update, jadi bot dipasang dengan pengawas yang menyalakannya lagi
  otomatis; bukan jaminan uptime 100% seperti server berbayar.
- **Server/VPS sendiri** → paling mandiri, tapi yang benar-benar gratis
  biasanya bersyarat (kartu kredit, tidur saat idle, kuota kecil).
  Belum perlu untuk pemakaian pribadi.

## Cara pasang

1. Di Telegram, buka **@BotFather** → `/newbot` → nama bebas, username
   berakhiran `bot` (mis. `ros_downloader_bot`). BotFather memberi **token**
   — itu kunci bot-mu, jangan dibagikan/ditempel di chat.
2. Salin `.env.example` jadi `.env`, isi tokennya.
3. `pip install -r requirements.txt` (pastikan `ffmpeg` juga ada).
4. `python3 bot.py` (Windows: `py bot.py`).
5. Chat bot-mu `/start`, dia membalas Chat ID kamu. Masukkan ke
   `ALLOWED_CHAT_IDS=` di `.env`, restart. Bot jadi privat, cuma kamu.
6. Kirim link video publik buat tes.

Kalau bot dititip di mesin JARVIS, langkah 2–5 dikerjakan JARVIS; kamu
cukup langkah 1 dan menyerahkan token lewat jalur aman.

## Batasan (jujur)

- Hanya konten **publik**: tanpa login/cookies, jadi akun private, story
  close-friends, konten berbayar/DRM tidak bisa dan tidak dibypass.
  Pakai untuk konten milikmu atau yang kamu punya haknya.
- Bot Telegram maks kirim file 50 MB → video dibatasi 720p/45 MB.
- Instagram kadang memblokir download tanpa login (rate limit). Reels
  publik biasanya bisa; foto/carousel dicoba lewat gallery-dl.
- Update berkala: `pip install -U yt-dlp gallery-dl`.
