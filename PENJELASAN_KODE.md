# 📂 Penjelasan File Kode — Aplikasi TK

Dokumen ini menjelaskan **setiap file** dalam proyek secara rinci, mulai dari fungsi, isi kode, hingga hubungannya dengan file lain. Ditujukan agar pembaca dapat memahami cara kerja aplikasi secara menyeluruh.

---

## 🗂️ Gambaran Umum Arsitektur

```
TK_App/
├── backend/        ← Kode Python (Server & Database)
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── routers/
│       ├── students.py
│       ├── attendance.py
│       ├── story.py
│       ├── rpp.py
│       └── reports.py
└── frontend/       ← Kode Vue.js (Tampilan)
    └── src/
        ├── main.js
        ├── App.vue
        ├── style.css
        ├── router/index.js
        ├── stores/auth.js
        └── views/
            ├── LoginView.vue
            ├── DashboardView.vue
            ├── AbsensiView.vue
            ├── StoryView.vue
            ├── RPPView.vue
            ├── RaportView.vue
            └── SiswaView.vue
```

**Alur komunikasi:**
```
Browser (Vue) ──HTTP Request──► FastAPI (Python) ──SQL──► SQLite (.db)
```

---

---

# 🐍 BACKEND — File Python

---

## 1. `backend/requirements.txt`

**Fungsi:** Daftar library Python yang dibutuhkan agar aplikasi bisa berjalan.

```
fastapi          → Framework utama untuk membuat REST API
uvicorn          → Web server yang menjalankan FastAPI
sqlalchemy       → ORM (Object Relational Mapper) untuk komunikasi dengan database
python-multipart → Mendukung form-data (upload file)
aiofiles         → Membaca/menulis file secara asinkron
```

**Cara install semua sekaligus:**
```bash
pip install -r requirements.txt
```

---

## 2. `backend/database.py`

**Fungsi:** Mengatur koneksi ke database SQLite dan menyediakan "sesi" database untuk dipakai oleh setiap request API.

**Isi & Penjelasan:**

```python
SQLALCHEMY_DATABASE_URL = "sqlite:///./tk_app.db"
```
→ Lokasi file database. `./` artinya di folder yang sama dengan `database.py`.

```python
engine = create_engine(...)
```
→ "Mesin" yang menghubungkan Python ke file database SQLite.

```python
SessionLocal = sessionmaker(...)
```
→ Pabrik session — setiap kali ada request, akan dibuat satu sesi database baru.

```python
Base = declarative_base()
```
→ Kelas dasar yang diwarisi oleh semua model tabel (di `models.py`).

```python
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```
→ Fungsi dependency — otomatis membuka dan menutup koneksi database untuk setiap permintaan API, mencegah kebocoran koneksi.

---

## 3. `backend/models.py`

**Fungsi:** Mendefinisikan **struktur tabel database** menggunakan kelas Python (SQLAlchemy ORM). Setiap kelas = satu tabel di database.

### Kelas `Murid` → Tabel `murid`
```python
id          → Nomor unik siswa (Primary Key, auto-increment)
name        → Nama lengkap siswa
birth_date  → Tanggal lahir (format string: "YYYY-MM-DD")
kelas       → Kelas siswa: "TK A" atau "TK B"
created_at  → Waktu data dibuat

# Relasi:
kehadiran   → semua data absensi milik siswa ini (cascade delete)
reports     → semua raport milik siswa ini (cascade delete)
```
> `cascade="all, delete"` artinya jika siswa dihapus, semua absensi dan raportnya ikut terhapus otomatis.

### Kelas `Kehadiran` → Tabel `kehadiran`
```python
id          → Nomor unik (Primary Key)
student_id  → Referensi ke tabel murid (Foreign Key)
date        → Tanggal absensi (format: "YYYY-MM-DD")
status      → Status kehadiran: "Hadir", "Izin", atau "Sakit"
```

### Kelas `StoryLearning` → Tabel `story_learning`
```python
id          → Nomor unik (Primary Key)
date        → Tanggal catatan
judul       → Judul kegiatan
isi         → Isi catatan panjang (Text)
kategori    → Jenis: "Kognitif" / "Bahasa" / "Motorik" / "Sosial-Emosional" / "Seni"
created_at  → Waktu dibuat
```

### Kelas `RPP` → Tabel `rpp`
```python
id                 → Nomor unik (Primary Key)
date               → Tanggal RPP (unique — hanya boleh 1 RPP per tanggal)
tema               → Tema pembelajaran
sub_tema           → Sub tema
kegiatan_pembuka   → Rencana kegiatan awal kelas
kegiatan_inti      → Rencana kegiatan utama
kegiatan_penutup   → Rencana kegiatan penutup
created_at         → Waktu dibuat
```

### Kelas `Report` → Tabel `reports`
```python
id          → Nomor unik (Primary Key)
student_id  → Referensi ke tabel murid (Foreign Key)
motorik     → Nilai perkembangan motorik (1–5)
bahasa      → Nilai perkembangan bahasa (1–5)
sosial      → Nilai perkembangan sosial-emosional (1–5)
notes       → Catatan guru (opsional)
semester    → Contoh: "Semester 1 2025/2026"
```

---

## 4. `backend/schemas.py`

**Fungsi:** Mendefinisikan **bentuk data** yang diterima (input) dan dikirim (output) oleh API menggunakan Pydantic. Pydantic otomatis memvalidasi data — jika data tidak sesuai, API langsung menolak dengan pesan error yang jelas.

**Pola penamaan:**
- `XxxBase` → Field dasar yang dipakai bersama
- `XxxCreate` → Data yang dikirim user saat membuat data baru (POST)
- `XxxUpdate` → Data yang dikirim user saat mengubah data (PUT)
- `XxxOut` → Data yang dikembalikan API ke frontend (response)

**Contoh alur Murid:**
```
Frontend kirim POST → MuridCreate (name, birth_date, kelas)
                                    ↓ disimpan ke database
API kirim balik → MuridOut (id, name, birth_date, kelas, created_at)
```

**Schema khusus:**

`AttendanceStatStudent` & `AttendanceStatsOut`
→ Dipakai endpoint rekap kehadiran. Berisi: total, hadir, izin, sakit, dan **persen_hadir** (hasil kalkulasi).

`KategoriStat` & `StoryStatsOut`
→ Dipakai endpoint statistik story. Berisi frekuensi per kategori, persentase, dan **kategori_dominan**.

---

## 5. `backend/main.py`

**Fungsi:** File utama yang **menjalankan aplikasi FastAPI** — titik masuk (entry point) server backend.

**Isi & Penjelasan:**

```python
app = FastAPI(title="TK App API", version="2.0.0")
```
→ Membuat instance aplikasi FastAPI. Otomatis menghasilkan dokumentasi di `/docs`.

```python
models.Base.metadata.create_all(bind=engine)
```
→ Membuat semua tabel di database **secara otomatis** saat server pertama kali dijalankan, berdasarkan class di `models.py`. Jika tabel sudah ada, baris ini diabaikan.

```python
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], ...)
```
→ Mengizinkan frontend Vue.js (di port 5173) untuk mengakses API (di port 8000). Tanpa ini, browser akan memblokir request (CORS error).

```python
app.include_router(students.router)
app.include_router(attendance.router)
# dst...
```
→ Mendaftarkan semua grup endpoint ke aplikasi utama.

---

## 6. `backend/routers/students.py`

**Fungsi:** Menangani semua operasi CRUD untuk data siswa.

| Endpoint | Method | Fungsi |
|----------|--------|--------|
| `/api/students/` | GET | Ambil daftar semua siswa |
| `/api/students/` | POST | Tambah siswa baru |
| `/api/students/{id}` | PUT | Update data siswa |
| `/api/students/{id}` | DELETE | Hapus siswa (+ cascade) |

**Logika penting:**
- Saat POST, `created_at` diisi otomatis dengan waktu sekarang
- Saat DELETE, data absensi dan raport siswa ikut terhapus (karena relasi `cascade`)
- Jika `id` tidak ditemukan, API mengembalikan error **404 Not Found**

---

## 7. `backend/routers/attendance.py`

**Fungsi:** Menangani input absensi harian dan kalkulasi statistik kehadiran.

| Endpoint | Method | Fungsi |
|----------|--------|--------|
| `/api/attendance/` | GET | Daftar absensi (bisa filter `?date=`) |
| `/api/attendance/` | POST | Input/update absensi |
| `/api/attendance/stats-all` | GET | Persentase kehadiran semua siswa |
| `/api/attendance/stats/{id}` | GET | Persentase kehadiran satu siswa |

**Logika penting (upsert):**
Saat POST absensi, sistem otomatis mengecek apakah absensi tanggal itu sudah ada.
- Jika **belum ada** → buat baru (INSERT)
- Jika **sudah ada** → update status saja (UPDATE)

Ini memungkinkan guru memperbaiki absensi yang salah tanpa duplikat data.

**Kalkulasi persentase:**
```python
persen_hadir = round((hadir / total * 100), 1)
```

> ⚠️ Urutan endpoint penting: `stats-all` dan `stats/{id}` harus terdaftar **sebelum** `GET /` agar FastAPI tidak salah routing.

---

## 8. `backend/routers/story.py`

**Fungsi:** CRUD catatan Story Learning + kalkulasi statistik frekuensi kategori.

| Endpoint | Method | Fungsi |
|----------|--------|--------|
| `/api/story/` | GET | Daftar catatan (bisa filter `?kategori=`) |
| `/api/story/stats` | GET | Frekuensi & kategori dominan |
| `/api/story/` | POST | Buat catatan baru |
| `/api/story/{id}` | PUT | Edit catatan |
| `/api/story/{id}` | DELETE | Hapus catatan |

**Logika statistik:**
```python
frek = {"Kognitif": 0, "Bahasa": 0, "Motorik": 0, ...}
for s in stories:
    frek[s.kategori] += 1
# Hitung persentase, sort dari terbesar, ambil kategori pertama = dominan
```

---

## 9. `backend/routers/rpp.py`

**Fungsi:** CRUD Rencana Pelaksanaan Pembelajaran harian.

| Endpoint | Method | Fungsi |
|----------|--------|--------|
| `/api/rpp/` | GET | Daftar RPP (bisa filter `?date=`) |
| `/api/rpp/` | POST | Buat RPP baru |
| `/api/rpp/{id}` | PUT | Update RPP |
| `/api/rpp/{id}` | DELETE | Hapus RPP |

**Logika penting:**
- Saat POST, sistem cek apakah sudah ada RPP untuk tanggal tersebut
- Jika sudah ada → tolak dengan error **400 Bad Request** dan pesan: *"Gunakan PUT untuk update"*
- Ini memastikan setiap tanggal hanya punya **satu RPP**

---

## 10. `backend/routers/reports.py`

**Fungsi:** CRUD raport perkembangan siswa.

| Endpoint | Method | Fungsi |
|----------|--------|--------|
| `/api/reports/{student_id}` | GET | Semua raport milik satu siswa |
| `/api/reports/` | POST | Buat raport baru |
| `/api/reports/{id}` | PUT | Update raport |

**Logika penting:**
- Raport bisa lebih dari satu per siswa (per semester berbeda)
- Satu siswa bisa punya raport Semester 1, Semester 2, dst.

---

---

# 🟢 FRONTEND — File Vue.js

---

## 11. `frontend/package.json`

**Fungsi:** Daftar library JavaScript yang dipakai frontend dan perintah-perintah npm.

```json
"dependencies": {
  "vue": "^3.x"          → Framework utama UI
  "vue-router": "^4.x"   → Mengatur navigasi antar halaman
  "pinia": "^2.x"        → State management (menyimpan data global)
  "axios": "^1.x"        → Mengirim HTTP request ke backend
},
"devDependencies": {
  "vite": "^5.x"         → Build tool / dev server
  "tailwindcss": "^3.x"  → Framework CSS utility
}
```

**Perintah penting:**
```bash
npm install    → Download semua library (hanya sekali)
npm run dev    → Jalankan dev server (localhost:5173)
npm run build  → Build untuk produksi
```

---

## 12. `frontend/vite.config.js`

**Fungsi:** Konfigurasi Vite — tool yang menjalankan server development dan memproses file Vue.

```js
plugins: [vue()]   → Mengaktifkan pemrosesan file .vue
server: { port: 5173 }  → Frontend berjalan di port ini
```

---

## 13. `frontend/src/style.css`

**Fungsi:** File CSS global — mendefinisikan tampilan dasar dan kelas-kelas komponen yang dipakai di seluruh aplikasi.

**Kelas utama:**
```css
.btn-primary   → Tombol warna amber/kuning (aksi utama)
.btn-danger    → Tombol warna merah (hapus)
.btn-outline   → Tombol outline abu-abu (aksi sekunder)
.card          → Kotak putih dengan shadow (kontainer konten)
.input-field   → Style input form seragam
.badge-hadir   → Label hijau "Hadir"
.badge-izin    → Label biru "Izin"
.badge-sakit   → Label merah "Sakit"
```

---

## 14. `frontend/src/main.js`

**Fungsi:** Titik masuk (entry point) aplikasi Vue — file pertama yang dieksekusi browser.

```js
const app = createApp(App)   // Buat instance Vue
app.use(createPinia())       // Aktifkan Pinia (state management)
app.use(router)              // Aktifkan Vue Router (navigasi)
app.mount('#app')            // Pasang aplikasi ke elemen <div id="app"> di index.html
```

---

## 15. `frontend/src/stores/auth.js`

**Fungsi:** Menyimpan **status login pengguna** secara global menggunakan Pinia. Data disimpan di `localStorage` agar tetap ada meski halaman di-refresh.

**State:**
```js
user: { role: "guru"/"admin", name: "Nama Guru" }
```

**Getters (properti turunan):**
```js
isLoggedIn  → true jika user tidak null
isAdmin     → true jika role === "admin"
isGuru      → true jika role === "guru"
```

**Actions (fungsi):**
```js
login(role, name)  → Simpan user ke state + localStorage
logout()           → Hapus user dari state + localStorage
```

---

## 16. `frontend/src/router/index.js`

**Fungsi:** Mengatur **navigasi antar halaman** — menentukan URL mana menampilkan komponen apa, dan siapa yang boleh mengaksesnya.

**Daftar route:**
```
/login   → LoginView.vue         (publik)
/        → DashboardView.vue     (perlu login)
/absensi → AbsensiView.vue       (perlu login)
/story   → StoryView.vue         (perlu login)
/rpp     → RPPView.vue           (perlu login)
/raport  → RaportView.vue        (perlu login)
/siswa   → SiswaView.vue         (perlu login + harus admin)
```

**Route Guard (penjaga akses):**
```js
router.beforeEach((to, from, next) => {
  // Setiap kali pindah halaman, cek dulu:
  if (perlu login tapi belum login) → redirect ke /login
  if (perlu admin tapi bukan admin)  → redirect ke /
  if (sudah login tapi buka /login)  → redirect ke /
})
```

---

## 17. `frontend/src/App.vue`

**Fungsi:** Komponen induk (root) — menampilkan **navbar** dan `<router-view>` (tempat konten halaman disisipkan).

**Navbar berubah sesuai kondisi:**
- Jika **belum login** → navbar tidak ditampilkan (hanya halaman login)
- Jika login sebagai **Guru** → menu: Dashboard, Absensi, Story, RPP, Raport
- Jika login sebagai **Admin** → semua menu guru + Kelola Siswa

---

## 18. `frontend/src/views/LoginView.vue`

**Fungsi:** Halaman login. Tidak terhubung ke API backend — autentikasi dilakukan di frontend saja menggunakan password hardcoded (untuk demo).

**Alur login:**
1. Pilih role (Guru / Admin)
2. Isi nama
3. Isi password
4. Validasi: `guru123` untuk guru, `admin123` untuk admin
5. Jika cocok → simpan ke auth store → redirect ke Dashboard

---

## 19. `frontend/src/views/DashboardView.vue`

**Fungsi:** Halaman utama setelah login. Menampilkan ringkasan statistik dan menu cepat.

**Data yang diambil dari API saat halaman dibuka:**
```
GET /api/students/              → hitung total siswa
GET /api/attendance/?date=hari  → hitung jumlah hadir hari ini
GET /api/story/                 → hitung total story learning
GET /api/rpp/                   → hitung total RPP
```

---

## 20. `frontend/src/views/AbsensiView.vue`

**Fungsi:** Halaman absensi dengan **2 tab**:

**Tab "Input Absensi":**
- Pilih tanggal → ambil data siswa + data absensi yang sudah ada
- Klik tombol Hadir/Izin/Sakit untuk setiap siswa
- Simpan → kirim `POST /api/attendance/` untuk setiap siswa

**Tab "Rekap Kehadiran":**
- Ambil `GET /api/attendance/stats-all`
- Tampilkan tabel: Hadir, Izin, Sakit, Total, % Kehadiran
- Progress bar warna: 🟢 ≥80%, 🟡 60–79%, 🔴 <60%

---

## 21. `frontend/src/views/StoryView.vue`

**Fungsi:** Halaman catatan Story Learning.

**Fitur utama:**
- **Panel statistik** — frekuensi tiap kategori (bar chart) + kategori dominan dengan badge 🏆
- **Filter** — klik tombol kategori untuk menyaring catatan
- **Modal form** — tambah/edit catatan (Tanggal, Kategori, Judul, Isi)
- Catatan ditampilkan berurut dari **terbaru ke terlama**

**Warna per kategori:**

| Kategori | Warna Badge | Warna Bar |
|----------|-------------|-----------|
| Kognitif | Biru | `bg-blue-400` |
| Bahasa | Ungu | `bg-purple-400` |
| Motorik | Hijau | `bg-emerald-400` |
| Sosial-Emosional | Pink | `bg-pink-400` |
| Seni | Kuning | `bg-amber-400` |

---

## 22. `frontend/src/views/RPPView.vue`

**Fungsi:** Halaman RPP harian.

**Alur kerja:**
1. Pilih tanggal → `GET /api/rpp/?date=...`
2. Jika RPP sudah ada → form terisi otomatis (mode **Edit**)
3. Jika belum ada → form kosong (mode **Buat Baru**)
4. Simpan → PUT jika edit, POST jika baru
5. Riwayat RPP lama ditampilkan di bawah — bisa diklik untuk memuat RPP

**5 field form:**
```
Tema              → topik utama hari ini
Sub Tema          → spesifikasi topik
Kegiatan Pembuka  → salam, doa, apersepsi
Kegiatan Inti     → aktivitas utama belajar
Kegiatan Penutup  → recalling, doa pulang
```

---

## 23. `frontend/src/views/RaportView.vue`

**Fungsi:** Input dan lihat raport perkembangan siswa.

**Alur:**
1. Pilih siswa dari dropdown
2. Pilih semester
3. Klik angka 1–5 untuk nilai Motorik, Bahasa, Sosial
4. Isi catatan (opsional)
5. Simpan

**Logika cerdas:** Jika siswa sudah punya raport di semester yang dipilih, form otomatis terisi (mode edit / PUT). Jika belum, mode buat baru (POST).

---

## 24. `frontend/src/views/SiswaView.vue` *(Khusus Admin)*

**Fungsi:** Kelola data siswa — hanya bisa diakses oleh Admin.

**Fitur:**
- Tabel daftar siswa dengan kolom nama, kelas, tanggal lahir
- **Pencarian** nama siswa secara real-time (filter di frontend)
- **Modal form** untuk tambah / edit siswa
- Tombol **Hapus** dengan konfirmasi dialog

---

## 🔗 Hubungan Antar File (Ringkasan)

```
main.js
  └─ App.vue          ← layout utama (navbar)
       └─ router/index.js  ← menentukan halaman yang aktif
            ├─ LoginView.vue     ── stores/auth.js (login/logout)
            ├─ DashboardView.vue ── axios → /api/students, /api/story, /api/rpp, /api/attendance
            ├─ AbsensiView.vue   ── axios → /api/attendance, /api/attendance/stats-all
            ├─ StoryView.vue     ── axios → /api/story, /api/story/stats
            ├─ RPPView.vue       ── axios → /api/rpp
            ├─ RaportView.vue    ── axios → /api/reports, /api/students
            └─ SiswaView.vue     ── axios → /api/students

main.py (FastAPI)
  ├─ database.py    ← koneksi SQLite
  ├─ models.py      ← struktur tabel
  ├─ schemas.py     ← validasi data
  └─ routers/
       ├─ students.py   → CRUD murid
       ├─ attendance.py → absensi + statistik %
       ├─ story.py      → story + statistik frekuensi
       ├─ rpp.py        → RPP harian
       └─ reports.py    → raport perkembangan
```
