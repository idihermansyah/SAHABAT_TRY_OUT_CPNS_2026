"""Skrip Migrasi Aman: Memastikan skema SQLite selalu terbaru tanpa menghapus data."""
from database import init_db, ensure_db_persisted_stats

if __name__ == "__main__":
    init_db()
    stats = ensure_db_persisted_stats()
    print("✅ Migrasi aman selesai! Statistik database:", stats)
