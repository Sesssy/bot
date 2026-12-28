# Bot di Oracle Cloud Always Free (aktif 24/7, Rp0)

## 1. Daftar akun
- Buka https://www.oracle.com/cloud/free/ → Start for free.
- Negara: Indonesia. Kartu kredit/debit beneran buat verifikasi
  (virtual/prepaid ditolak; ada hold sementara, balik 3–5 hari, bukan tagihan).
- **Home region: Indonesia (Batam, ap-batam-1)** kalau muncul di pilihan;
  kalau tidak, Singapore (ap-singapore-1). Ini pilihan sekali seumur akun
  dan tidak bisa diganti. Singapore kapasitas gratisnya paling rebutan;
  Batam lebih sepi peminat tapi pool servernya lebih kecil.

## 2. Buat server (instance)
Di console Oracle: Compute → Instances → Create instance.
- Image: **Canonical Ubuntu 24.04** (yang ARM/aarch64 kalau pakai Ampere).
- Shape: **VM.Standard.A1.Flex**, 2 OCPU, 12 GB RAM (batas Always Free).
  Kalau muncul "Out of host capacity": coba 1 OCPU/6 GB, ganti
  availability domain, atau coba lagi jam lain. Alternatif yang biasanya
  lebih gampang dapat: **VM.Standard.E2.1.Micro** (AMD, 1 GB RAM) —
  cukup buat bot ini.
- Networking: biarkan default (VCN baru, public IP otomatis).
- SSH keys: pilih "Paste public keys", tempel kunci publik JARVIS di bawah
  ini kalau mau JARVIS yang setup servernya dari jauh. Kunci publik aman
  dibagikan; aksesnya bisa kamu cabut kapan pun dari server.
  Kalau mau setup sendiri, pakai "Generate a key pair" dan simpan
  private key-nya baik-baik.

```
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIKiAvVNOOuLZiElnymPGqgSyQcGqcCH6kKmUQPVftkI3 hatch
```

- Create. Tunggu status RUNNING, catat **Public IP**-nya, kirim ke JARVIS.

## 3. Setup bot di server
Kalau JARVIS yang setup: cukup kirim Public IP-nya, sisanya beres,
kamu tinggal isi token di file .env server (JARVIS pandu) atau
chat /start ke bot buat ambil Chat ID.

Kalau sendiri:
```bash
ssh ubuntu@<PUBLIC-IP>
# upload zip bot dari laptop, lalu:
unzip ros-media-downloader-bot.zip
cd ros-media-downloader-bot
bash deploy-oracle.sh     # pertama kali: membuat .env, lalu berhenti
nano .env                 # isi TELEGRAM_BOT_TOKEN (tanpa kata bot)
bash deploy-oracle.sh     # kedua kali: bot jalan sebagai service
```
Lalu chat /start ke @linkdownrfimerbot, bot membalas Chat ID kamu.
Isi ALLOWED_CHAT_IDS di .env dengan angka itu, lalu:
```bash
sudo systemctl restart ros-downloader
```

## Catatan jujur
- Always Free tidak ditagih selama di dalam batasnya. Jangan buat
  resource di luar yang bertanda "Always Free-eligible".
- Oracle bisa mengambil kembali instance yang dianggap idle
  (CPU/network/memory di bawah 20% selama 7 hari). Bot polling +
  download sesekali biasanya cukup aktif, tapi risikonya ada.
  Kalau kejadian, buat instance lagi dan deploy ulang — 10 menit.
- Update yt-dlp sebulan sekali (perintahnya ada di akhir script).
