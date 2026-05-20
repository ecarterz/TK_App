# -*- coding: utf-8 -*-
"""
test_v3.py - Test suite untuk API versi 3
Menguji semua endpoint baru: Story multi-aspek, Report SAW, RPP Mingguan
"""
import sys
import os
import requests

# Fix encoding Windows
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

BASE = "http://127.0.0.1:8000"
PASS_LIST = []
FAIL_LIST = []

def test(name, fn):
    try:
        result = fn()
        if result:
            PASS_LIST.append(name)
            print(f"  [PASS] {name}")
        else:
            FAIL_LIST.append(name)
            print(f"  [FAIL] {name}")
    except AssertionError as e:
        FAIL_LIST.append(name)
        print(f"  [FAIL] {name}")
        print(f"         >> {e}")
    except Exception as e:
        FAIL_LIST.append(name)
        print(f"  [ERROR] {name}: {e}")

print("\n" + "="*60)
print("  TK App v3 - API Test Suite")
print("="*60)

# ─── 1. Health Check ──────────────────────────────────────────────
print("\n[1] Health Check")

def check_health():
    r = requests.get(f"{BASE}/")
    assert r.status_code == 200, f"Status {r.status_code}"
    assert "v3" in r.json().get("message", ""), "Versi bukan v3"
    return True
test("GET / - API v3 berjalan", check_health)

# ─── 2. Students ────────────────────────────────────────────────
print("\n[2] Students API")
student_id = None

def create_student():
    global student_id
    r = requests.post(f"{BASE}/api/students/", json={
        "name": "Anami Putri",
        "birth_date": "2020-02-15",
        "kelas": "TK B",
        "is_inklusi": False
    })
    assert r.status_code == 201, f"Status {r.status_code}: {r.text}"
    student_id = r.json()["id"]
    return True
test("POST /api/students/ - Buat siswa test", create_student)

def get_students():
    r = requests.get(f"{BASE}/api/students/")
    assert r.status_code == 200
    assert any(s["name"] == "Anami Putri" for s in r.json())
    return True
test("GET /api/students/ - List siswa ada data baru", get_students)

# ─── 3. Story Learning (Multi-Aspek) ──────────────────────────
print("\n[3] Story Learning API (Multi-Aspek)")
story_id = None

def create_story():
    global story_id
    r = requests.post(f"{BASE}/api/story/", json={
        "nama_anak": "Anami",
        "date": "2025-05-05",
        "catatan_kognitif": "Mampu mengenal angka 1-15 dan huruf A-Z. Bisa mengelompokkan benda berdasarkan warna.",
        "catatan_bahasa": "Lancar berbicara, kosakata kaya, mulai membaca suku kata sederhana.",
        "catatan_motorik_kasar": "Berlari dengan koordinasi baik, melompat dengan satu kaki.",
        "catatan_motorik_halus": "Memegang pensil dengan benar, bisa menggunting mengikuti garis.",
        "catatan_sosial_emosional": "Mulai berbagi mainan, antri dengan sabar.",
        "catatan_seni": "Suka menggambar dan mewarnai, sangat antusias saat bernyanyi.",
        "foto_path": None
    })
    assert r.status_code == 201, f"Status {r.status_code}: {r.text}"
    data = r.json()
    story_id = data["id"]
    assert data["nama_anak"] == "Anami", "nama_anak tidak sesuai"
    assert "catatan_kognitif" in data, "catatan_kognitif tidak ada"
    assert "catatan_bahasa" in data, "catatan_bahasa tidak ada"
    assert "catatan_motorik_kasar" in data, "catatan_motorik_kasar tidak ada"
    assert "catatan_motorik_halus" in data, "catatan_motorik_halus tidak ada"
    assert "catatan_sosial_emosional" in data, "catatan_sosial_emosional tidak ada"
    assert "catatan_seni" in data, "catatan_seni tidak ada"
    assert "judul" not in data, "Field 'judul' masih ada (harusnya sudah dihapus)"
    assert "kategori" not in data, "Field 'kategori' masih ada (harusnya sudah dihapus)"
    return True
test("POST /api/story/ - Buat catatan (6 aspek, tanpa judul/kategori)", create_story)

def get_stories_all_aspek():
    r = requests.get(f"{BASE}/api/story/")
    assert r.status_code == 200
    data = r.json()
    assert len(data) > 0
    item = data[0]
    for field in ["catatan_kognitif","catatan_bahasa","catatan_motorik_kasar","catatan_motorik_halus","catatan_sosial_emosional","catatan_seni"]:
        assert field in item, f"Field {field} tidak ada di response"
    return True
test("GET /api/story/ - Semua 6 aspek tersedia di response", get_stories_all_aspek)

def filter_story_by_name():
    r = requests.get(f"{BASE}/api/story/?nama_anak=Anami")
    assert r.status_code == 200
    data = r.json()
    assert len(data) > 0, "Filter by nama tidak mengembalikan data"
    assert all("Anami" in s["nama_anak"] for s in data), "Hasil filter tidak sesuai nama"
    return True
test("GET /api/story/?nama_anak=Anami - Filter by nama anak", filter_story_by_name)

def update_story():
    r = requests.put(f"{BASE}/api/story/{story_id}", json={
        "nama_anak": "Anami",
        "date": "2025-05-05",
        "catatan_kognitif": "UPDATE: Mampu mengenal angka 1-20 sekarang.",
        "catatan_bahasa": "Mulai membaca kata sederhana.",
        "catatan_motorik_kasar": "Berlompat tali dengan lancar.",
        "catatan_motorik_halus": "Menulis nama sendiri.",
        "catatan_sosial_emosional": "Aktif bermain kelompok.",
        "catatan_seni": "Membuat kolase dari kertas.",
        "foto_path": None
    })
    assert r.status_code == 200, f"Status {r.status_code}: {r.text}"
    assert "UPDATE" in r.json()["catatan_kognitif"]
    return True
test("PUT /api/story/{id} - Update semua aspek catatan", update_story)

# ─── 4. Report Perkembangan (SAW) ────────────────────────────
print("\n[4] Report Perkembangan API (SAW)")
report_id = None

def create_report_saw():
    global report_id
    # NAM=3,MOK=4,MOH=2,KOG=3,BHS=3,SE=1,SNI=4
    # SAW = (3*0.20)+(1*0.20)+(3*0.18)+(3*0.17)+(2*0.10)+(4*0.10)+(4*0.05)
    #      = 0.60+0.20+0.54+0.51+0.20+0.40+0.20 = 2.65
    # 2.65 >= 2.5 -> BSH (Berkembang Sesuai Harapan)
    r = requests.post(f"{BASE}/api/reports/", json={
        "student_id": student_id,
        "periode": "Mei 2025",
        "skor_nam": 3,
        "skor_mok": 4,
        "skor_moh": 2,
        "skor_kog": 3,
        "skor_bhs": 3,
        "skor_se": 1,
        "skor_sni": 4,
        "catatan_tambahan": "Perlu perhatian pada aspek sosial emosional."
    })
    assert r.status_code == 201, f"Status {r.status_code}: {r.text}"
    data = r.json()
    report_id = data["id"]
    expected = round((3*0.20)+(1*0.20)+(3*0.18)+(3*0.17)+(2*0.10)+(4*0.10)+(4*0.05), 4)
    assert abs(data["skor_total"] - expected) < 0.001, f"SAW salah: expected {expected}, got {data['skor_total']}"
    assert data["status_akhir"] == "BSH", f"Status salah: expected BSH (score 2.65>=2.5), got {data['status_akhir']}"
    assert data["murid_name"] == "Anami Putri", f"Nama murid tidak sesuai: {data['murid_name']}"
    assert data["murid_kelas"] == "TK B"
    assert data["persentase"] > 60, f"Persentase terlalu rendah: {data['persentase']}"
    return True
test("POST /api/reports/ - SAW: 2.65 score = BSH + murid info di-join", create_report_saw)

def verify_saw_detail():
    r = requests.get(f"{BASE}/api/reports/{report_id}")
    assert r.status_code == 200
    data = r.json()
    # Verifikasi ulang semua angka SAW
    expected = (3*0.20)+(1*0.20)+(3*0.18)+(3*0.17)+(2*0.10)+(4*0.10)+(4*0.05)
    assert abs(data["skor_total"] - expected) < 0.001
    expected_persen = (expected / 4.0) * 100
    assert abs(data["persentase"] - expected_persen) < 0.1
    assert data["skor_nam"] == 3
    assert data["skor_se"] == 1    # SE paling rendah (BB)
    assert data["skor_mok"] == 4   # Motorik Kasar paling tinggi (BSB)
    return True
test("GET /api/reports/{id} - Verifikasi SAW: skor & persentase akurat", verify_saw_detail)

def test_all_bsb():
    r = requests.post(f"{BASE}/api/reports/", json={
        "student_id": student_id, "periode": "Agustus 2025",
        "skor_nam": 4, "skor_mok": 4, "skor_moh": 4,
        "skor_kog": 4, "skor_bhs": 4, "skor_se": 4, "skor_sni": 4,
    })
    assert r.status_code == 201
    data = r.json()
    assert data["skor_total"] == 4.0, f"Semua BSB harusnya 4.0, got {data['skor_total']}"
    assert data["status_akhir"] == "BSB", f"Expected BSB, got {data['status_akhir']}"
    assert data["persentase"] == 100.0
    requests.delete(f"{BASE}/api/reports/{data['id']}")
    return True
test("POST /api/reports/ - Semua BSB: skor=4.0, status=BSB, persen=100%", test_all_bsb)

def test_all_bb():
    r = requests.post(f"{BASE}/api/reports/", json={
        "student_id": student_id, "periode": "September 2025",
        "skor_nam": 1, "skor_mok": 1, "skor_moh": 1,
        "skor_kog": 1, "skor_bhs": 1, "skor_se": 1, "skor_sni": 1,
    })
    assert r.status_code == 201
    data = r.json()
    assert data["skor_total"] == 1.0, f"Semua BB harusnya 1.0, got {data['skor_total']}"
    assert data["status_akhir"] == "BB", f"Expected BB, got {data['status_akhir']}"
    requests.delete(f"{BASE}/api/reports/{data['id']}")
    return True
test("POST /api/reports/ - Semua BB: skor=1.0, status=BB", test_all_bb)

def test_bsh_boundary():
    # Score tepat di 2.5 -> BSH
    # Misal: semua aspek = 2 -> total = 2.0 -> MB
    # Agar total >= 2.5, bisa kombinasi: NAM=3(0.6)+SE=2(0.4)+KOG=2(0.36)+BHS=2(0.34)+MOH=2(0.2)+MOK=2(0.2)+SNI=2(0.1) = 2.2 -> MB
    r = requests.post(f"{BASE}/api/reports/", json={
        "student_id": student_id, "periode": "Oktober 2025",
        "skor_nam": 3, "skor_mok": 3, "skor_moh": 3,
        "skor_kog": 3, "skor_bhs": 3, "skor_se": 2, "skor_sni": 2,
    })
    assert r.status_code == 201
    data = r.json()
    expected = (3*0.20)+(2*0.20)+(3*0.18)+(3*0.17)+(3*0.10)+(3*0.10)+(2*0.05)
    assert abs(data["skor_total"] - expected) < 0.001
    assert data["status_akhir"] == "BSH", f"Expected BSH, got {data['status_akhir']} ({data['skor_total']})"
    requests.delete(f"{BASE}/api/reports/{data['id']}")
    return True
test("POST /api/reports/ - Batas BSH: mixed skor -> BSH benar", test_bsh_boundary)

def test_invalid_skor():
    r = requests.post(f"{BASE}/api/reports/", json={
        "student_id": student_id, "periode": "Invalid Test",
        "skor_nam": 5, "skor_mok": 1, "skor_moh": 1,
        "skor_kog": 1, "skor_bhs": 1, "skor_se": 1, "skor_sni": 1,
    })
    assert r.status_code == 400, f"Skor=5 harusnya ditolak, got {r.status_code}"
    return True
test("POST /api/reports/ - Skor invalid (5) -> 400 Bad Request", test_invalid_skor)

def test_invalid_student():
    r = requests.post(f"{BASE}/api/reports/", json={
        "student_id": 99999, "periode": "Ghost Test",
        "skor_nam": 3, "skor_mok": 3, "skor_moh": 3,
        "skor_kog": 3, "skor_bhs": 3, "skor_se": 3, "skor_sni": 3,
    })
    assert r.status_code == 404, f"Student tidak ada harusnya 404, got {r.status_code}"
    return True
test("POST /api/reports/ - Student ID tidak ada -> 404 Not Found", test_invalid_student)

def get_reports_by_student():
    r = requests.get(f"{BASE}/api/reports/?student_id={student_id}")
    assert r.status_code == 200
    data = r.json()
    assert all(rep["student_id"] == student_id for rep in data), "Ada report dari student lain"
    return True
test("GET /api/reports/?student_id=X - Filter by student", get_reports_by_student)

# ─── 5. RPP Mingguan ────────────────────────────────────────────
print("\n[5] RPP Mingguan API")
rpp_id = None

def create_rpp_mingguan():
    global rpp_id
    r = requests.post(f"{BASE}/api/rpp/", json={
        "tanggal_mulai": "2025-05-05",
        "tanggal_selesai": "2025-05-09",
        "tema": "Alam Semesta",
        "sub_tema": "Benda Langit",
        "karakter": "Rasa Ingin Tahu dan Kreatif",
        "kegiatan_pembuka": "Salam, doa pagi, absen, bernyanyi lagu bintang",
        "kegiatan_inti": "Melukis langit malam, tanya jawab tentang bintang dan bulan",
        "kegiatan_penutup": "Recalling kegiatan, doa pulang, salam"
    })
    assert r.status_code == 201, f"Status {r.status_code}: {r.text}"
    data = r.json()
    rpp_id = data["id"]
    assert data["tanggal_mulai"] == "2025-05-05", "tanggal_mulai tidak sesuai"
    assert data["tanggal_selesai"] == "2025-05-09", "tanggal_selesai tidak sesuai"
    assert data["karakter"] == "Rasa Ingin Tahu dan Kreatif", "karakter tidak sesuai"
    assert "date" not in data, "Field 'date' lama masih ada"
    return True
test("POST /api/rpp/ - Buat RPP Mingguan (tanggal_mulai, tanggal_selesai, karakter)", create_rpp_mingguan)

def get_rpp_mingguan_list():
    r = requests.get(f"{BASE}/api/rpp/")
    assert r.status_code == 200
    data = r.json()
    assert len(data) > 0
    item = data[0]
    assert "tanggal_mulai" in item, "tanggal_mulai tidak ada di response"
    assert "tanggal_selesai" in item, "tanggal_selesai tidak ada di response"
    assert "karakter" in item, "karakter tidak ada di response"
    return True
test("GET /api/rpp/ - Response punya tanggal_mulai, tanggal_selesai, karakter", get_rpp_mingguan_list)

def update_rpp_mingguan():
    r = requests.put(f"{BASE}/api/rpp/{rpp_id}", json={
        "tanggal_mulai": "2025-05-05",
        "tanggal_selesai": "2025-05-09",
        "tema": "Alam Semesta",
        "sub_tema": "Matahari dan Bulan",
        "karakter": "Rasa Ingin Tahu, Kreatif, dan Teliti",
        "kegiatan_pembuka": "Salam, doa, absen",
        "kegiatan_inti": "UPDATED: Eksperimen bayangan matahari dengan senter",
        "kegiatan_penutup": "Recalling, doa pulang"
    })
    assert r.status_code == 200, f"Status {r.status_code}: {r.text}"
    data = r.json()
    assert "UPDATED" in data["kegiatan_inti"], "Update tidak tersimpan"
    assert "Teliti" in data["karakter"], "Karakter tidak terupdate"
    return True
test("PUT /api/rpp/{id} - Update RPP Mingguan berhasil", update_rpp_mingguan)

def prevent_duplicate_rpp():
    r = requests.post(f"{BASE}/api/rpp/", json={
        "tanggal_mulai": "2025-05-05",
        "tanggal_selesai": "2025-05-09",
        "tema": "Duplikat",
        "sub_tema": "Test",
        "kegiatan_pembuka": "test",
        "kegiatan_inti": "test",
        "kegiatan_penutup": "test"
    })
    assert r.status_code == 400, f"Duplikat minggu harusnya 400, got {r.status_code}"
    return True
test("POST /api/rpp/ - Duplikat tanggal_mulai -> 400 Bad Request", prevent_duplicate_rpp)

def create_rpp_karakter_null():
    # Karakter boleh kosong/null
    r = requests.post(f"{BASE}/api/rpp/", json={
        "tanggal_mulai": "2025-05-12",
        "tanggal_selesai": "2025-05-16",
        "tema": "Hewan",
        "sub_tema": "Hewan Peliharaan",
        "kegiatan_pembuka": "Salam dan doa",
        "kegiatan_inti": "Menggambar hewan",
        "kegiatan_penutup": "Recalling dan pulang"
    })
    assert r.status_code == 201, f"Status {r.status_code}: {r.text}"
    data = r.json()
    assert data["karakter"] is None or data["karakter"] == "", "Karakter null/kosong OK"
    requests.delete(f"{BASE}/api/rpp/{data['id']}")
    return True
test("POST /api/rpp/ - Karakter boleh dikosongkan (null)", create_rpp_karakter_null)

# ─── 6. Cleanup ─────────────────────────────────────────────────
print("\n[6] Cleanup Data Test")

def delete_story_test():
    r = requests.delete(f"{BASE}/api/story/{story_id}")
    assert r.status_code == 204
    # Verify deleted
    r2 = requests.get(f"{BASE}/api/story/{story_id}")
    assert r2.status_code == 404
    return True
test("DELETE /api/story/{id} - Hapus & verify 404", delete_story_test)

def delete_report_test():
    r = requests.delete(f"{BASE}/api/reports/{report_id}")
    assert r.status_code == 204
    r2 = requests.get(f"{BASE}/api/reports/{report_id}")
    assert r2.status_code == 404
    return True
test("DELETE /api/reports/{id} - Hapus & verify 404", delete_report_test)

def delete_rpp_test():
    r = requests.delete(f"{BASE}/api/rpp/{rpp_id}")
    assert r.status_code == 204
    r2 = requests.get(f"{BASE}/api/rpp/{rpp_id}")
    assert r2.status_code == 404
    return True
test("DELETE /api/rpp/{id} - Hapus & verify 404", delete_rpp_test)

def delete_student_test():
    r = requests.delete(f"{BASE}/api/students/{student_id}")
    assert r.status_code == 204
    return True
test("DELETE /api/students/{id} - Hapus siswa test", delete_student_test)

# ─── Hasil ──────────────────────────────────────────────────────
total = len(PASS_LIST) + len(FAIL_LIST)
print("\n" + "="*60)
print(f"  HASIL: {len(PASS_LIST)}/{total} PASS  |  {len(FAIL_LIST)} FAIL")
print("="*60)
if FAIL_LIST:
    print("\n  GAGAL:")
    for f in FAIL_LIST:
        print(f"    - {f}")
    sys.exit(1)
else:
    print("\n  Semua test berhasil! Aplikasi siap digunakan.")
    sys.exit(0)
