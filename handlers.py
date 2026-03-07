import logging
import time
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CommandHandler, CallbackQueryHandler
from telegram.constants import ParseMode
from database import get_db
from utils import parse_duration, format_time, is_admin, choose_winners
from jobs import schedule_giveaway_end
from config import CHANNEL_ID

logger = logging.getLogger(__name__)

# ================== COMMAND HANDLERS ==================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Perintah /start."""
    await update.message.reply_text(
        "👋 Halo! Saya adalah bot giveaway untuk channel.\n\n"
        "Admin dapat membuat giveaway dengan mengirim perintah:\n"
        "/giveaway <jumlah_pemenang> <hadiah> <durasi>\n\n"
        "Contoh: `/giveaway 2 \"Voucher 100k\" 1h`\n\n"
        "Bot akan memposting ke channel dan memilih pemenang secara otomatis."
    )

async def new_giveaway(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Membuat giveaway baru (hanya untuk admin)."""
    user = update.effective_user
    if not is_admin(user.id):
        await update.message.reply_text("⛔ Anda tidak diizinkan menggunakan perintah ini.")
        return

    args = context.args
    if len(args) < 3:
        await update.message.reply_text(
            "📌 *Format Salah*\n\n"
            "Gunakan: `/giveaway <jumlah_pemenang> <hadiah> <durasi>`\n\n"
            "Contoh:\n"
            "`/giveaway 1 \"Voucher 50k\" 2h`\n"
            "`/giveaway 3 \"Pulsa 25k\" 30m`\n\n"
            "Durasi: `30s` (detik), `5m` (menit), `2h` (jam), `1d` (hari)",
            parse_mode='Markdown'
        )
        return

    try:
        winners_count = int(args[0])
        prize = args[1]
        duration_str = args[2]
        duration_seconds = parse_duration(duration_str)
        end_time = time.time() + duration_seconds

        # Validasi channel ID
        if not CHANNEL_ID:
            await update.message.reply_text("❌ CHANNEL_ID belum dikonfigurasi di file .env")
            return

        # Buat tombol partisipasi
        keyboard = [[InlineKeyboardButton("🎉 Ikut Giveaway", callback_data="join_giveaway")]]
        reply_markup = InlineKeyboardMarkup(keyboard)

        # Kirim pesan ke channel
        try:
            message = await context.bot.send_message(
                chat_id=CHANNEL_ID,
                text=(
                    f"🎁 *GIVEAWAY BARU* 🎁\n\n"
                    f"🏆 *Hadiah:* {prize}\n"
                    f"👥 *Pemenang:* {winners_count} orang\n"
                    f"⏳ *Berakhir:* {format_time(end_time)}\n\n"
                    f"Klik tombol di bawah untuk ikut serta!"
                ),
                reply_markup=reply_markup,
                parse_mode=ParseMode.MARKDOWN
            )
        except Exception as e:
            logger.error(f"Gagal mengirim ke channel: {e}")
            await update.message.reply_text(
                "❌ Gagal mengirim ke channel. Pastikan bot sudah menjadi admin channel."
            )
            return

        # Simpan ke database
        with get_db() as conn:
            c = conn.cursor()
            c.execute('''
                INSERT INTO giveaways (channel_id, message_id, prize, winners, end_time, created_by)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (CHANNEL_ID, message.message_id, prize, winners_count, end_time, user.id))
            giveaway_id = c.lastrowid

        # Jadwalkan pengumuman pemenang
        context.job_queue.run_once(
            schedule_giveaway_end,
            duration_seconds,
            data={'channel_id': CHANNEL_ID, 'giveaway_id': giveaway_id},
            name=f"giveaway_{giveaway_id}"
        )

        # Konfirmasi ke admin
        await update.message.reply_text(
            f"✅ Giveaway berhasil dibuat di channel!\n\n"
            f"ID Giveaway: {giveaway_id}\n"
            f"Hadiah: {prize}\n"
            f"Pemenang: {winners_count}\n"
            f"Berakhir: {format_time(end_time)}"
        )

        logger.info(f"Giveaway {giveaway_id} dibuat oleh {user.id}")

    except ValueError as e:
        await update.message.reply_text(f"❌ Error: {e}")
    except Exception as e:
        logger.exception("Error in new_giveaway")
        await update.message.reply_text("❌ Terjadi kesalahan internal. Coba lagi nanti.")

# ================== CALLBACK HANDLER ==================

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Menangani klik tombol 'Ikut Giveaway'."""
    query = update.callback_query
    await query.answer()

    if query.data != "join_giveaway":
        return

    user = query.from_user
    message = query.message

    # Dapatkan giveaway berdasarkan chat_id (channel) dan message_id
    with get_db() as conn:
        c = conn.cursor()
        c.execute('''
            SELECT id, end_time FROM giveaways
            WHERE channel_id = ? AND message_id = ?
        ''', (str(message.chat_id), message.message_id))
        row = c.fetchone()

        if not row:
            await query.answer("Giveaway tidak ditemukan atau sudah berakhir.", show_alert=True)
            return

        giveaway_id, end_time = row

        # Cek apakah masih berlangsung
        if time.time() > end_time:
            await query.answer("Maaf, giveaway sudah berakhir.", show_alert=True)
            return

        # Cek apakah user sudah ikut
        c.execute('''
            SELECT 1 FROM participants WHERE giveaway_id = ? AND user_id = ?
        ''', (giveaway_id, user.id))
        if c.fetchone():
            await query.answer("Kamu sudah ikut giveaway ini!", show_alert=True)
            return

        # Daftarkan peserta
        username = user.username or user.first_name
        c.execute('''
            INSERT INTO participants (giveaway_id, user_id, username)
            VALUES (?, ?, ?)
        ''', (giveaway_id, user.id, username))

        # Hitung jumlah peserta
        c.execute('SELECT COUNT(*) FROM participants WHERE giveaway_id = ?', (giveaway_id,))
        count = c.fetchone()[0]

    # Update tombol dengan jumlah peserta terbaru
    keyboard = [[InlineKeyboardButton(f"🎉 Ikut Giveaway ({count} peserta)", callback_data="join_giveaway")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    try:
        await query.edit_message_reply_markup(reply_markup=reply_markup)
    except Exception as e:
        logger.warning(f"Gagal update tombol: {e}")

    await query.answer("✅ Kamu berhasil ikut giveaway!", show_alert=False)

    # Kirim pesan private ke user sebagai konfirmasi (opsional)
    try:
        await context.bot.send_message(
            chat_id=user.id,
            text=f"✅ Kamu terdaftar dalam giveaway di channel.\n\nSemoga beruntung! 🍀",
            parse_mode=ParseMode.MARKDOWN
        )
    except Exception as e:
        logger.warning(f"Gagal kirim pesan private ke {user.id}: {e}")

# ================== REGISTER HANDLERS ==================

def get_handlers():
    return [
        CommandHandler("start", start),
        CommandHandler("giveaway", new_giveaway),
        CallbackQueryHandler(button_callback, pattern="^join_giveaway$"),
    ]
