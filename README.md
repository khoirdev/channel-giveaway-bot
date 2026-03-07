# Channel Giveaway Bot

Bot Telegram untuk mengadakan giveaway di channel. Admin membuat giveaway melalui chat pribadi dengan bot, bot memposting ke channel, dan peserta dapat ikut dengan menekan tombol. Pemenang dipilih secara acak saat giveaway berakhir.

## Fitur
- ✅ Buat giveaway dengan perintah sederhana
- ✅ Tombol partisipasi dengan jumlah peserta real-time
- ✅ Anti duplikat (satu user hanya bisa ikut sekali)
- ✅ Pemenang dipilih secara acak (sistem rotasi)
- ✅ Hanya admin yang diizinkan membuat giveaway
- ✅ Pengumuman otomatis di channel
- ✅ Notifikasi pemenang via private message
- ✅ Database SQLite untuk penyimpanan permanen
- ✅ Logging aktivitas

## Prasyarat
- Python 3.8+
- Bot Telegram (dari [@BotFather](https://t.me/BotFather))
- Channel Telegram dengan bot sebagai admin

## Instalasi

1. Clone repositori:
   ```bash
   git clone https://github.com/khoirdev/channel-giveaway-bot.git
   cd channel-giveaway-bot
   ```

2. Install dependensi:
   ```bash
   pip install -r requirements.txt
   ```

3. Salin file .env.example menjadi .env dan isi dengan data Anda:
   ```
   BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
   CHANNEL_ID=@nama_channel_anda   # atau ID negatif (contoh: -1001234567890)
   ADMIN_IDS=12345678,87654321     # ID user yang boleh membuat giveaway
   ```
   Catatan: ADMIN_IDS bisa dikosongkan jika ingin semua orang bisa membuat giveaway (tidak disarankan). Untuk mendapatkan ID user, gunakan bot @userinfobot.

4. Jalankan bot:
   ```bash
   python main.py
   ```

## Penggunaan

### Membuat Giveaway

Di chat pribadi dengan bot, kirim perintah:

```
/giveaway <jumlah_pemenang> <hadiah> <durasi>
```

Contoh:

```
/giveaway 2 "Voucher 100k" 2h
/giveaway 1 "Pulsa 25k" 30m
```

- **jumlah_pemenang**: angka (misal 1, 2, 3)
- **hadiah**: deskripsi hadiah, gunakan tanda petik jika mengandung spasi
- **durasi**: angka + satuan (s = detik, m = menit, h = jam, d = hari)

### Partisipasi

- User klik tombol "🎉 Ikut Giveaway" pada pesan di channel.
- Tombol akan memperbarui jumlah peserta.
- Setiap user hanya bisa ikut sekali.

### Pengumuman Pemenang

- Saat waktu habis, bot akan memilih pemenang secara acak.
- Pengumuman dikirim ke channel (dengan mention pemenang via link user).
- Pemenang juga mendapat notifikasi private (jika bisa dikirim).

## Konfigurasi Tambahan

### Channel ID

- Untuk channel publik, gunakan `@username`.
- Untuk channel privat, gunakan ID negatif (contoh: `-1001234567890`). Cara mendapatkannya: tambahkan bot ke channel, lalu kirim pesan apa saja, lihat log atau gunakan bot @getidsbot.

### Admin IDs

Daftar ID user yang diizinkan membuat giveaway. Pisahkan dengan koma jika lebih dari satu.

## Keamanan

- Bot hanya akan merespon perintah `/giveaway` dari user yang terdaftar di `ADMIN_IDS`.
- Data peserta disimpan dengan `UNIQUE constraint` untuk mencegah duplikat.
- Pemilihan pemenang menggunakan `secrets.SystemRandom()` untuk keacakan yang aman.

## Troubleshooting

- **Bot tidak bisa mengirim ke channel**: Pastikan bot sudah menjadi admin channel.
- **Tombol tidak muncul**: Pastikan bot dikirim sebagai pesan biasa, bukan sebagai channel post otomatis (gunakan `send_message`).
- **Pemenang tidak mendapat pesan private**: User mungkin memblokir bot, atau privasi pengaturan.

## Menjalankan di Produksi

1. Upload semua file ke server (VPS, Heroku, dll).
2. Install Python dan dependencies.
3. Set environment variables atau gunakan file `.env`.
4. Jalankan dengan `python main.py` atau gunakan process manager seperti `pm2` atau `systemd` agar bot tetap hidup.

### Contoh systemd service (Linux)

Buat file `/etc/systemd/system/giveaway-bot.service`:

```ini
[Unit]
Description=Telegram Giveaway Bot
After=network.target

[Service]
User=youruser
WorkingDirectory=/path/to/channel-giveaway-bot
ExecStart=/usr/bin/python3 /path/to/channel-giveaway-bot/main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Kemudian:

```bash
sudo systemctl enable giveaway-bot
sudo systemctl start giveaway-bot
```

## Lisensi

MIT License
