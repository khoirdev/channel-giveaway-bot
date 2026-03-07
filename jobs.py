import logging
from telegram.ext import ContextTypes
from database import get_db
from utils import choose_winners, format_time

logger = logging.getLogger(__name__)

async def schedule_giveaway_end(context: ContextTypes.DEFAULT_TYPE):
    """Job yang dipanggil saat giveaway berakhir."""
    job = context.job
    channel_id = job.data['channel_id']
    giveaway_id = job.data['giveaway_id']

    with get_db() as conn:
        c = conn.cursor()

        # Ambil data giveaway
        c.execute('SELECT prize, winners FROM giveaways WHERE id = ?', (giveaway_id,))
        row = c.fetchone()
        if not row:
            logger.error(f"Giveaway {giveaway_id} tidak ditemukan.")
            return
        prize, num_winners = row

        # Ambil semua peserta
        c.execute('SELECT user_id, username FROM participants WHERE giveaway_id = ?', (giveaway_id,))
        participants = c.fetchall()

        if not participants:
            # Tidak ada peserta
            await context.bot.send_message(
                chat_id=channel_id,
                text=f"🎁 Giveaway *{prize}* berakhir tanpa peserta 😢",
                parse_mode='Markdown'
            )
        else:
            # Pilih pemenang
            winners = choose_winners(participants, num_winners)

            # Buat teks sebutan pemenang (dengan link user)
            mentions = []
            for uid, uname in winners:
                # Gunakan tg://user?id= untuk mention
                mentions.append(f"👤 [Peserta](tg://user?id={uid})")
            winners_text = "\n".join([f"{i+1}. {m}" for i, m in enumerate(mentions)])

            await context.bot.send_message(
                chat_id=channel_id,
                text=(
                    f"🎉 *GIVEAWAY BERAKHIR* 🎉\n\n"
                    f"🏆 *Hadiah:* {prize}\n"
                    f"👥 *Pemenang:*\n{winners_text}\n\n"
                    f"Selamat! Admin akan segera menghubungi kalian."
                ),
                parse_mode='Markdown'
            )

            # Opsional: kirim pesan private ke pemenang
            for uid, _ in winners:
                try:
                    await context.bot.send_message(
                        chat_id=uid,
                        text=(
                            f"🎉 *SELAMAT!* 🎉\n\n"
                            f"Kamu terpilih sebagai pemenang giveaway *{prize}* di channel.\n"
                            f"Silakan hubungi admin untuk klaim hadiah."
                        ),
                        parse_mode='Markdown'
                    )
                except Exception as e:
                    logger.warning(f"Gagal kirim pesan ke pemenang {uid}: {e}")

        # Hapus giveaway dari database
        c.execute('DELETE FROM giveaways WHERE id = ?', (giveaway_id,))
        c.execute('DELETE FROM participants WHERE giveaway_id = ?', (giveaway_id,))

    logger.info(f"Giveaway {giveaway_id} selesai, pemenang diumumkan.")
