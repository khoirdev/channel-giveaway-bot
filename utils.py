import time
import secrets
import logging
from datetime import datetime
from typing import List, Tuple

logger = logging.getLogger(__name__)

def parse_duration(duration_str: str) -> int:
    """
    Parse durasi string (30s, 5m, 2h, 1d) ke detik.
    """
    duration_str = duration_str.strip().lower()
    if not duration_str:
        raise ValueError("Durasi tidak boleh kosong")
    
    unit = duration_str[-1]
    try:
        value = int(duration_str[:-1])
    except ValueError:
        raise ValueError("Format durasi salah. Contoh: 30s, 5m, 2h, 1d")
    
    if unit == 's':
        return value
    elif unit == 'm':
        return value * 60
    elif unit == 'h':
        return value * 3600
    elif unit == 'd':
        return value * 86400
    else:
        raise ValueError("Unit durasi tidak dikenal. Gunakan s, m, h, atau d")

def choose_winners(participants: List[Tuple[int, str]], num_winners: int) -> List[Tuple[int, str]]:
    """
    Memilih pemenang secara acak dengan sistem rotasi (random shuffle).
    """
    if num_winners >= len(participants):
        return participants.copy()
    
    # Salin daftar peserta
    pool = participants.copy()
    # Acak urutan
    shuffled = secrets.SystemRandom().sample(pool, len(pool))
    # Ambil sejumlah pemenang dari hasil acak
    return shuffled[:num_winners]

def format_time(timestamp: float) -> str:
    """Format timestamp ke string yang mudah dibaca."""
    return datetime.fromtimestamp(timestamp).strftime('%d %b %Y %H:%M:%S')

def is_admin(user_id: int) -> bool:
    """Cek apakah user termasuk admin (berdasarkan config)."""
    from config import ADMIN_IDS
    # Jika ADMIN_IDS kosong, semua user bisa membuat (tidak disarankan)
    if not ADMIN_IDS:
        return True
    return user_id in ADMIN_IDS
