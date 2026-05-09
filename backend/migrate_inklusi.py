"""
Script migrasi: Menambahkan kolom inklusi ke tabel murid yang sudah ada.
Jalankan 1 kali saja dengan: python migrate_inklusi.py
"""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "tk_app.db")

def migrate():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Cek kolom yang sudah ada
    cur.execute("PRAGMA table_info(murid)")
    existing = {row[1] for row in cur.fetchall()}

    added = []

    if "is_inklusi" not in existing:
        cur.execute("ALTER TABLE murid ADD COLUMN is_inklusi INTEGER NOT NULL DEFAULT 0")
        added.append("is_inklusi")

    if "jenis_kebutuhan" not in existing:
        cur.execute("ALTER TABLE murid ADD COLUMN jenis_kebutuhan TEXT")
        added.append("jenis_kebutuhan")

    if "catatan_inklusi" not in existing:
        cur.execute("ALTER TABLE murid ADD COLUMN catatan_inklusi TEXT")
        added.append("catatan_inklusi")

    conn.commit()
    conn.close()

    if added:
        print(f"✅ Migrasi selesai! Kolom ditambahkan: {', '.join(added)}")
    else:
        print("ℹ️  Semua kolom sudah ada. Tidak ada perubahan.")

if __name__ == "__main__":
    migrate()
