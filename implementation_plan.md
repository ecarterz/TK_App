# Implementation Plan — Perubahan Story Learning, Report Output & RPP Mingguan

## Ringkasan Perubahan

Tiga area utama yang diubah:
1. **Story Learning** — Dari satu kategori pilihan menjadi form perkembangan anak dengan **5 aspek wajib** (Kognitif, Bahasa, Motorik, Sosial Emosional, Seni), tambah upload foto, hapus judul kegiatan.
2. **Output Report** — Tambah fitur laporan perkembangan anak dengan scoring SAW (BB/MB/BSH/BSB) per 7 aspek, plus status keseluruhan.
3. **RPP Harian → RPP Mingguan** — Ganti ke rentang tanggal mingguan, tambah field **Karakter**.

---

## Proposed Changes

### 1. Backend — Story Learning (Multi-Aspek)

#### [MODIFY] [models.py](file:///e:/Project%20Pribadi/TK_App/backend/models.py)
- Ubah `StoryLearning`: hapus kolom `judul`, hapus `kategori` (karena sekarang semua aspek wajib diisi)
- Tambah kolom: `catatan_kognitif`, `catatan_bahasa`, `catatan_motorik_kasar`, `catatan_motorik_halus`, `catatan_sosial_emosional`, `catatan_seni`, `foto_path` (opsional)
- Tambah model `ReportPerkembangan` untuk fitur report dengan aspek scoring

#### [MODIFY] [schemas.py](file:///e:/Project%20Pribadi/TK_App/backend/schemas.py)
- Ubah `StoryBase/StoryCreate/StoryUpdate/StoryOut` sesuai model baru
- Tambah schema `ReportCreate`, `ReportOut`, `AspekSkor`

#### [MODIFY] [routers/story.py](file:///e:/Project%20Pribadi/TK_App/backend/routers/story.py)
- Sesuaikan endpoint CRUD dengan struktur multi-aspek baru
- Tambah endpoint upload foto: `POST /api/story/{id}/upload-foto`
- Hapus filter per-kategori (tidak relevan lagi)

#### [NEW] [routers/reports.py](file:///e:/Project%20Pribadi/TK_App/backend/routers/reports.py)
- `POST /api/reports/` — Simpan report perkembangan anak
- `GET /api/reports/` — List semua report
- `GET /api/reports/{id}` — Detail report
- `DELETE /api/reports/{id}` — Hapus report
- Logic perhitungan SAW otomatis dari skor yang diinput

#### [MODIFY] [main.py](file:///e:/Project%20Pribadi/TK_App/backend/main.py)
- Include router `reports`

---

### 2. Backend — RPP Mingguan

#### [MODIFY] [models.py](file:///e:/Project%20Pribadi/TK_App/backend/models.py)
- Ubah `RPP`: ganti `date` (unique harian) menjadi `tanggal_mulai` + `tanggal_selesai` (mingguan)
- Tambah kolom `karakter` (text)

#### [MODIFY] [schemas.py](file:///e:/Project%20Pribadi/TK_App/backend/schemas.py)
- Sesuaikan `RPPBase/RPPCreate/RPPUpdate/RPPOut` dengan field baru

#### [MODIFY] [routers/rpp.py](file:///e:/Project%20Pribadi/TK_App/backend/routers/rpp.py)
- Sesuaikan endpoint dengan struktur mingguan baru

---

### 3. Frontend — Story Learning

#### [MODIFY] [StoryView.vue](file:///e:/Project%20Pribadi/TK_App/frontend/src/views/StoryView.vue)
- **Hapus** filter kategori, statistik kategori, field judul, field kategori dropdown
- **Tambah** form dengan:
  - Field: Nama Anak, Tanggal
  - 5 textarea aspek wajib (Kognitif, Bahasa, Motorik Kasar, Motorik Halus, Sosial Emosional, Seni)
  - Upload foto
- **Kartu list** tampilkan nama anak, tanggal, preview catatan per aspek

---

### 4. Frontend — Report Perkembangan

#### [NEW] [ReportView.vue](file:///e:/Project Pribadi/TK_App/frontend/src/views/ReportView.vue)
- Form input:
  - Nama Anak (pilih dari daftar siswa)
  - Usia (auto-kalkulasi dari tanggal lahir)
  - Kelas
  - Per 7 aspek: pilih BB/MB/BSH/BSB
- Output report:
  - Tabel capaian per aspek dengan ikon (✅/⭐/📈/⚠️)
  - Status keseluruhan (berdasarkan weighted SAW score dari gambar)
  - Highlight aspek yang perlu perhatian

#### [MODIFY] [App.vue](file:///e:/Project%20Pribadi/TK_App/frontend/src/App.vue)
- Tambah menu navigasi "📊 Report"

#### [MODIFY] [router/index.js](file:///e:/Project%20Pribadi/TK_App/frontend/src/router/index.js)
- Tambah route `/report`

---

### 5. Frontend — RPP Mingguan

#### [MODIFY] [RPPView.vue](file:///e:/Project%20Pribadi/TK_App/frontend/src/views/RPPView.vue)
- Ubah judul jadi "RPP Mingguan"
- Ganti input tanggal tunggal → `tanggal_mulai` + `tanggal_selesai` (range mingguan)
- Tambah field **Karakter**
- Sesuaikan tampilan riwayat RPP

---

## Bobot SAW (dari gambar)
| Aspek | Kode | Bobot |
|-------|------|-------|
| Nilai Agama & Moral | NAM | 20% |
| Sosial Emosional | SE | 20% |
| Kognitif | KOG | 18% |
| Bahasa | BHS | 17% |
| Motorik Halus | MOH | 10% |
| Motorik Kasar | MOK | 10% |
| Seni | SNI | 5% |

Skala: BB=1, MB=2, BSH=3, BSB=4

---

## Database Migration

Karena ada perubahan struktur tabel, perlu:
1. Backup `tk_app.db` (sudah ada `tk_app_backup.db`)
2. Jalankan `migrate.py` baru untuk alter table atau drop-recreate

> [!WARNING]
> Data story lama akan hilang karena perubahan struktur kolom yang signifikan. Data RPP lama juga akan berubah. Pastikan backup sudah aman sebelum migrasi.

## Verification Plan

### Automated
- Backend: start server, test endpoint via `/docs`

### Manual
- Test form Story Learning: isi semua aspek + upload foto, simpan, tampil di list
- Test Report: pilih siswa, input skor per aspek, lihat output report dengan SAW
- Test RPP Mingguan: pilih rentang minggu, isi karakter, simpan & tampil di riwayat
