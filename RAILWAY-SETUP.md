# Bot di Railway (gratis, tanpa kartu, aktif terus)

Railway Free plan: $5 kredit pemakaian per bulan, tanpa kartu kredit.
Bot polling Telegram terus mengirim trafik keluar, jadi service-nya
tidak tidur. Pemakaian bot sekecil ini diperkirakan $1–2/bulan,
jauh di bawah kreditnya. Kalau kredit habis, bot berhenti sampai
bulan berikutnya — tidak ada tagihan karena tidak ada kartu terdaftar.

## 1. Upload kode ke GitHub
- Kalau belum punya akun GitHub, buat dulu di github.com (gratis).
- New repository → nama bebas, misal `ros-media-downloader-bot`.
  Boleh public: token TIDAK ada di kode, token nanti diisi di Railway.
- Upload semua file folder ini (drag & drop di halaman repo:
  "uploading an existing file"). JANGAN upload file `.env` kalau ada.

## 2. Deploy di Railway
- Buka railway.app → Login with GitHub.
- New Project → Deploy from GitHub repo → pilih repo bot tadi.
- Railway otomatis membaca `nixpacks.toml` (Python + ffmpeg)
  dan menjalankan `python bot.py`.

## 3. Isi token sebagai Variable
Di project Railway, klik service bot → tab **Variables** → tambah:
- `TELEGRAM_BOT_TOKEN` = token dari BotFather (tanpa kata "bot")
- `ALLOWED_CHAT_IDS` = kosongkan dulu

Lalu Deploy / Redeploy. Cek tab Deployments → View Logs,
harus muncul tanda bot jalan tanpa error token.

## 4. Aktivasi
- Chat /start ke @linkdownrfimerbot → bot membalas Chat ID kamu.
- Balik ke Railway Variables, isi `ALLOWED_CHAT_IDS` dengan angka itu.
- Redeploy sekali lagi. Selesai: kirim link video publik buat tes.

## Catatan
- Update yt-dlp: edit requirements.txt di GitHub (atau redeploy
  berkala), Railway deploy ulang otomatis tiap ada push.
- Pantau pemakaian di Railway → Usage. Kalau mendekati $5,
  kabari JARVIS, kita kecilkan pemakaiannya.
