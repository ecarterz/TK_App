"""
migrate_v3.py — Migrasi database ke versi 3
- Drop & recreate tabel story_learning (struktur berubah total)
- Drop & recreate tabel rpp (ganti date → tanggal_mulai + tanggal_selesai + karakter)
- Buat tabel baru report_perkembangan
"""
import shutil
import os
from datetime import datetime
from database import engine
import models

def backup_db():
    src = "tk_app.db"
    dst = f"tk_app_backup_v3_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
    if os.path.exists(src):
        shutil.copy2(src, dst)
        print(f"[OK] Backup dibuat: {dst}")
    else:
        print("[WARN] File tk_app.db tidak ditemukan, skip backup.")

def migrate():
    print("[*] Memulai migrasi database v3...")
    backup_db()

    from sqlalchemy import text, inspect
    inspector = inspect(engine)
    existing_tables = inspector.get_table_names()

    with engine.connect() as conn:
        # Drop tabel yang berubah struktur
        if "story_learning" in existing_tables:
            conn.execute(text("DROP TABLE IF EXISTS story_learning"))
            print("[DROP] Tabel story_learning (struktur berubah total)")

        if "rpp" in existing_tables:
            conn.execute(text("DROP TABLE IF EXISTS rpp"))
            print("[DROP] Tabel rpp (struktur berubah ke mingguan)")

        if "report_perkembangan" in existing_tables:
            conn.execute(text("DROP TABLE IF EXISTS report_perkembangan"))
            print("[DROP] Tabel report_perkembangan (akan dibuat ulang)")

        conn.commit()

    # Buat ulang semua tabel berdasarkan models terbaru
    models.Base.metadata.create_all(bind=engine)
    print("[OK] Semua tabel berhasil dibuat/diperbarui!")
    print("[OK] Migrasi selesai. Siap digunakan.")

if __name__ == "__main__":
    migrate()
