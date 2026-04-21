# 📘 Manual Pengguna
# Aplikasi Manajemen Sekolah Taman Kanak-Kanak (TK) v2.0

---

## 🖥️ Persyaratan Sistem

Sebelum instalasi, pastikan software berikut sudah terinstall:

| Software | Minimum | Cara Cek | Download |
|----------|---------|----------|----------|
| **Python** | 3.10+ | `python --version` | [python.org](https://www.python.org/downloads/) |
| **Node.js** | 18+ | `node --version` | [nodejs.org](https://nodejs.org/) |
| **npm** | 9+ | `npm --version` | (ikut Node.js) |

> **Penting saat install Python:** Centang ✅ **"Add Python to PATH"** di halaman pertama installer.

---

## 🚀 Instalasi (Pertama Kali)

### Langkah 1 — Install dependensi Python (Backend)
Buka terminal/PowerShell, arahkan ke folder `backend`, lalu jalankan:

```bash
cd TK_App\backend
pip install -r requirements.txt
```

Output yang diharapkan:
```
Successfully installed fastapi uvicorn sqlalchemy ...
```

### Langkah 2 — Install dependensi Node.js (Frontend)
Buka terminal baru, arahkan ke folder `frontend`:

```bash
cd TK_App\frontend
npm install
```

Output yang diharapkan:
```
added 150 packages in 30s
```

> ⚠️ Langkah 1 dan 2 hanya perlu dilakukan **sekali** saat pertama kali install.

---

## ▶️ Menjalankan Aplikasi

### Metode 1: Otomatis (Direkomendasikan)
**Double-click** file **`start.bat`** di folder utama `TK_App`.

### Metode 2: Manual (2 terminal terpisah)

**Terminal 1 — Backend:**
```bash
cd TK_App\backend
python -m uvicorn main:app --reload --port 8000
```

**Terminal 2 — Frontend:**
```bash
cd TK_App\frontend
npm run dev
```

**Buka browser:**
```
http://localhost:5173
```

---

## 🔑 Login

| Role | Password | Akses |
|------|----------|-------|
| **Guru** | `guru123` | Dashboard, Absensi, Story, RPP, Raport |
| **Admin** | `admin123` | Semua fitur + Kelola Data Siswa |

---

## 📋 Panduan Fitur

### 1. Dashboard
Menampilkan ringkasan:
- Total siswa terdaftar
- Jumlah hadir hari ini
- Jumlah catatan Story Learning
- Jumlah RPP yang sudah dibuat

---

### 2. Absensi Harian — Tab: Input & Rekap

**Tab "📝 Input Absensi":**
1. Pilih tanggal
2. Klik tombol status untuk setiap siswa: **Hadir** / **Izin** / **Sakit**
3. Klik **"💾 Simpan Absensi"**

**Tab "📊 Rekap Kehadiran":**
- Melihat rekap kehadiran seluruh siswa
- Persentase kehadiran dengan indikator warna:
  - 🟢 **≥ 80%** — Baik
  - 🟡 **60–79%** — Cukup
  - 🔴 **< 60%** — Perlu Perhatian

---

### 3. Story Learning (Catatan Harian Kelas)

**Cara tambah catatan:**
1. Klik **"+ Tambah Catatan"**
2. Isi Tanggal, Kategori, Judul, dan Isi catatan
3. Klik **"Simpan"**

**Kategori yang tersedia:**

| Kategori | Warna |
|----------|-------|
| Kognitif | 🔵 Biru |
| Bahasa | 🟣 Ungu |
| Motorik | 🟢 Hijau |
| Sosial-Emosional | 🩷 Pink |
| Seni | 🟡 Kuning |

**Panel Statistik (otomatis):**
- Frekuensi per kategori + persentase (bar chart)
- **Kategori Dominan** — kategori yang paling sering muncul
- Filter catatan per kategori

---

### 4. RPP (Rencana Pelaksanaan Pembelajaran)

**Cara membuat RPP:**
1. Pilih tanggal
2. Isi form 5 bagian:
   - **Tema** (contoh: *Alam Semesta*)
   - **Sub Tema** (contoh: *Bintang dan Planet*)
   - **Kegiatan Pembuka** — salam, doa, apersepsi
   - **Kegiatan Inti** — kegiatan utama belajar
   - **Kegiatan Penutup** — recalling, doa pulang
3. Klik **"💾 Simpan RPP"**

> Jika RPP untuk tanggal tersebut sudah ada, form akan otomatis masuk mode **Edit**.

**Riwayat RPP** — klik entri di daftar riwayat untuk memuat RPP lama.

---

### 5. Raport Perkembangan

1. Pilih nama siswa dari dropdown
2. Pilih semester
3. Beri nilai 1–5 untuk setiap aspek:

| Nilai | Keterangan |
|-------|------------|
| 1 | Perlu Bimbingan |
| 2 | Cukup |
| 3 | Baik |
| 4 | Sangat Baik |
| 5 | Istimewa |

4. Tambahkan catatan guru (opsional)
5. Klik **"💾 Simpan"**

---

### 6. Kelola Siswa *(Khusus Admin)*

- **Tambah:** Klik "+ Tambah Siswa" → isi nama, tanggal lahir, kelas
- **Edit:** Klik tombol "Edit" pada baris siswa
- **Hapus:** Klik "Hapus" → data absensi & raport ikut terhapus

---

## 🔌 API Endpoint

Dokumentasi interaktif: **http://localhost:8000/docs**

| Method | Endpoint | Fungsi |
|--------|----------|--------|
| GET/POST | `/api/students/` | Daftar & tambah siswa |
| PUT/DELETE | `/api/students/{id}` | Edit & hapus siswa |
| GET/POST | `/api/attendance/` | Absensi harian |
| GET | `/api/attendance/stats-all` | Rekap % kehadiran semua siswa |
| GET | `/api/attendance/stats/{id}` | Rekap % kehadiran satu siswa |
| GET/POST | `/api/story/` | Daftar & tambah story |
| GET | `/api/story/stats` | Statistik frekuensi kategori |
| PUT/DELETE | `/api/story/{id}` | Edit & hapus story |
| GET/POST | `/api/rpp/` | Daftar & buat RPP |
| PUT/DELETE | `/api/rpp/{id}` | Edit & hapus RPP |
| GET/POST | `/api/reports/` | Raport siswa |
| PUT | `/api/reports/{id}` | Update raport |

### Contoh Request (curl):

```bash
# Tambah Story Learning
curl -X POST http://localhost:8000/api/story/ \
  -H "Content-Type: application/json" \
  -d '{"date":"2026-02-24","judul":"Bermain Warna","isi":"Anak-anak membuat lukisan...","kategori":"Seni"}'

# Statistik Story Learning
curl http://localhost:8000/api/story/stats

# Buat RPP
curl -X POST http://localhost:8000/api/rpp/ \
  -H "Content-Type: application/json" \
  -d '{"date":"2026-02-24","tema":"Alam","sub_tema":"Hujan","kegiatan_pembuka":"Doa","kegiatan_inti":"Diskusi hujan","kegiatan_penutup":"Doa pulang"}'

# Rekap kehadiran semua siswa
curl http://localhost:8000/api/attendance/stats-all
```

---

## 🗄️ Database

File database: **`backend/tk_app.db`** (dibuat otomatis)

**Tabel:**
```
murid           → data siswa
kehadiran       → absensi harian
story_learning  → catatan story learning
rpp             → rencana pelaksanaan pembelajaran
reports         → raport perkembangan siswa
```

---

## 🏗️ Struktur Folder

```
TK_App/
├── start.bat              ← Jalankan semua (double-click)
├── MANUAL.md              ← Panduan ini
├── backend/
│   ├── main.py            ← Entry point FastAPI
│   ├── models.py          ← Struktur database
│   ├── schemas.py         ← Validasi data
│   ├── requirements.txt   ← Dependensi Python
│   ├── tk_app.db          ← Database SQLite
│   └── routers/
│       ├── students.py    ← API siswa
│       ├── attendance.py  ← API absensi + statistik
│       ├── story.py       ← API story learning
│       ├── rpp.py         ← API RPP
│       └── reports.py     ← API raport
└── frontend/
    ├── package.json       ← Dependensi Node.js
    └── src/
        └── views/
            ├── DashboardView.vue
            ├── AbsensiView.vue
            ├── StoryView.vue
            ├── RPPView.vue
            ├── RaportView.vue
            └── SiswaView.vue
```

---

## ❓ Troubleshooting

| Masalah | Solusi |
|---------|--------|
| `python` tidak dikenal | Reinstall Python, centang "Add to PATH" |
| `npm` tidak dikenal | Reinstall Node.js |
| Port 8000 sudah dipakai | Ganti: `uvicorn main:app --port 8001` |
| Frontend tidak load data | Pastikan backend jalan di port 8000 |
| Error saat `pip install` | Coba: `pip install -r requirements.txt --user` |
| Error saat `npm install` | Hapus folder `node_modules`, ulangi `npm install` |

---

*TK App v2.0 — Dibuat untuk Tugas Akhir Mahasiswa*
