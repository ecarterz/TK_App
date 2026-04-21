import urllib.request, json

BASE = "http://localhost:8001"
results = []

def req(method, path, data=None):
    url = BASE + path
    body = json.dumps(data).encode() if data else None
    headers = {"Content-Type": "application/json"} if data else {}
    r = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(r) as resp:
            return json.loads(resp.read()), resp.status
    except urllib.error.HTTPError as e:
        return json.loads(e.read()), e.code

# === TEST RPP ===
results.append("=== TEST RPP ===")
rpp, s = req("POST", "/api/rpp/", {"date":"2026-02-24","tema":"Alam Semesta","sub_tema":"Bintang dan Bulan","kegiatan_pembuka":"Doa, salam, bernyanyi","kegiatan_inti":"Mewarnai gambar bintang dan bulan","kegiatan_penutup":"Recalling, doa pulang"})
results.append(f"POST /api/rpp/ -> {s} | id={rpp.get('id')} tema={rpp.get('tema')}")
rpp_id = rpp.get("id")

rpp_list, s = req("GET", "/api/rpp/?date=2026-02-24")
results.append(f"GET /api/rpp/?date=2026-02-24 -> {s} | count={len(rpp_list)}")

upd_rpp, s = req("PUT", f"/api/rpp/{rpp_id}", {"tema":"Alam Semesta UPDATED","sub_tema":"Planet","kegiatan_pembuka":"Doa","kegiatan_inti":"Diskusi planet","kegiatan_penutup":"Doa pulang"})
results.append(f"PUT /api/rpp/{rpp_id} -> {s} | tema={upd_rpp.get('tema')}")

# === TEST STORY LEARNING ===
results.append("\n=== TEST STORY LEARNING ===")
for kategori, judul in [("Kognitif","Mengenal Angka"),("Bahasa","Membaca Cerita"),("Motorik","Bermain Bola"),("Kognitif","Menyusun Puzzle"),("Seni","Melukis Bebas")]:
    st, s = req("POST", "/api/story/", {"date":"2026-02-24","judul":judul,"isi":f"Kegiatan {judul} berjalan lancar","kategori":kategori})
    results.append(f"  POST story '{judul}' [{kategori}] -> {s} id={st.get('id')}")

story_list, s = req("GET", "/api/story/")
results.append(f"GET /api/story/ -> {s} | total={len(story_list)}")

stats, s = req("GET", "/api/story/stats")
results.append(f"GET /api/story/stats -> {s}")
results.append(f"  total={stats.get('total')} | dominan={stats.get('kategori_dominan')}")
for sv in stats.get("stats", []):
    results.append(f"  {sv['kategori']}: {sv['frekuensi']}x ({sv['persen']}%)")

# Filter kategori
filtered, s = req("GET", "/api/story/?kategori=Kognitif")
results.append(f"GET /api/story/?kategori=Kognitif -> {s} | count={len(filtered)}")

# === TEST ATTENDANCE STATS ===
results.append("\n=== TEST ATTENDANCE STATS ===")
att_stats, s = req("GET", "/api/attendance/stats-all")
results.append(f"GET /api/attendance/stats-all -> {s}")
for sv in att_stats.get("students", []):
    results.append(f"  {sv['murid_name']}: Hadir={sv['hadir']} Izin={sv['izin']} Sakit={sv['sakit']} Total={sv['total']} ({sv['persen_hadir']}%)")

# Tulis hasil
with open("test_update_result.txt", "w", encoding="utf-8") as f:
    f.write("=" * 50 + "\n")
    f.write("HASIL TEST UPDATE FITUR - TK App v2\n")
    f.write("=" * 50 + "\n\n")
    for line in results:
        f.write(line + "\n")
    f.write("\nSELESAI\n")

print("Test selesai. Lihat test_update_result.txt")
