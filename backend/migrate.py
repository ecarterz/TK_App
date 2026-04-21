# Script migrasi untuk menambah tabel gallery
from database import engine
import models

# Buat semua tabel yang belum ada (termasuk gallery yang baru)
models.Base.metadata.create_all(bind=engine)

import sqlite3
conn = sqlite3.connect('tk_app.db')
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cur.fetchall()]
print('Tabel tersedia:', tables)
conn.close()
print('Migrasi gallery selesai!')
