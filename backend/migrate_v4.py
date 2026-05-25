"""
migrate_v4.py — Migrasi database ke versi 4
- Drop & recreate tabel story_learning (tambah kolom catatan_agama_moral)
- Alter tabel murid (tambah jenis_kelamin, nama_orang_tua)
- Buat tabel baru: guru, kelas
"""
import shutil, os
from datetime import datetime
from sqlalchemy import text, inspect
from database import engine
import models


def backup_db():
    src = "tk_app.db"
    dst = f"tk_app_backup_v4_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
    if os.path.exists(src):
        shutil.copy2(src, dst)
        print(f"[OK] Backup dibuat: {dst}")
    else:
        print("[WARN] File tk_app.db tidak ditemukan, skip backup.")


def migrate():
    print("[*] Memulai migrasi database v4...")
    backup_db()

    inspector = inspect(engine)
    existing_tables = inspector.get_table_names()

    with engine.connect() as conn:
        # ── 1. story_learning: drop & recreate (tambah kolom agama_moral) ───
        if "story_learning" in existing_tables:
            conn.execute(text("DROP TABLE IF EXISTS story_learning"))
            print("[DROP] Tabel story_learning (akan dibuat ulang + kolom agama_moral)")

        # ── 2. murid: tambah kolom baru jika belum ada ───────────────────────
        if "murid" in existing_tables:
            existing_cols = [c["name"] for c in inspector.get_columns("murid")]
            if "jenis_kelamin" not in existing_cols:
                conn.execute(text("ALTER TABLE murid ADD COLUMN jenis_kelamin TEXT"))
                print("[ALTER] murid: tambah kolom jenis_kelamin")
            if "nama_orang_tua" not in existing_cols:
                conn.execute(text("ALTER TABLE murid ADD COLUMN nama_orang_tua TEXT"))
                print("[ALTER] murid: tambah kolom nama_orang_tua")
        
        # ── 3. report_perkembangan: drop & recreate (bobot & threshold baru) ──
        if "report_perkembangan" in existing_tables:
            conn.execute(text("DROP TABLE IF EXISTS report_perkembangan"))
            print("[DROP] Tabel report_perkembangan (akan dibuat ulang, bobot dikoreksi)")

        conn.commit()

    # Buat ulang semua tabel dari models terbaru (guru, kelas, story, report)
    models.Base.metadata.create_all(bind=engine)
    print("[OK] Semua tabel berhasil dibuat/diperbarui!")
    print("[OK] Migrasi v4 selesai.")


if __name__ == "__main__":
    migrate()
