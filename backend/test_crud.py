import urllib.request
import json

BASE = "http://localhost:8000"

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

results = []

# 1. GET students
students, s = req("GET", "/api/students/")
results.append(f"[1] GET /api/students/ -> {s} | Jumlah: {len(students)}")
for st in students:
    results.append(f"     [{st['id']}] {st['name']} | {st['kelas']}")

# 2. POST siswa baru
new_s, s = req("POST", "/api/students/", {"name":"CRUDTest","birth_date":"2020-01-01","kelas":"TK A"})
sid = new_s.get("id")
results.append(f"[2] POST /api/students/ -> {s} | id={sid} name={new_s.get('name')}")

# 3. PUT update siswa
upd, s = req("PUT", f"/api/students/{sid}", {"name":"CRUDTest-UPDATED","birth_date":"2020-06-15","kelas":"TK B"})
results.append(f"[3] PUT /api/students/{sid} -> {s} | name={upd.get('name')} kelas={upd.get('kelas')}")

# 4. POST absensi
att, s = req("POST", "/api/attendance/", {"student_id":sid,"date":"2026-02-18","status":"Hadir"})
results.append(f"[4] POST /api/attendance/ -> {s} | {att.get('murid_name')} | {att.get('status')}")

# 5. GET absensi by date
att_list, s = req("GET", "/api/attendance/?date=2026-02-18")
results.append(f"[5] GET /api/attendance/?date=2026-02-18 -> {s} | Jumlah: {len(att_list)}")

# 6. POST raport
rpt, s = req("POST", "/api/reports/", {"student_id":sid,"motorik":4,"bahasa":3,"sosial":5,"notes":"Test","semester":"Semester 1 2025/2026"})
rid = rpt.get("id")
results.append(f"[6] POST /api/reports/ -> {s} | id={rid} M={rpt.get('motorik')} B={rpt.get('bahasa')} S={rpt.get('sosial')}")

# 7. PUT update raport
upd_r, s = req("PUT", f"/api/reports/{rid}", {"motorik":5,"bahasa":5,"sosial":5,"notes":"Updated","semester":"Semester 1 2025/2026"})
results.append(f"[7] PUT /api/reports/{rid} -> {s} | M={upd_r.get('motorik')} B={upd_r.get('bahasa')} S={upd_r.get('sosial')}")

# 8. GET raport by student
rpt_list, s = req("GET", f"/api/reports/{sid}")
results.append(f"[8] GET /api/reports/{sid} -> {s} | Jumlah: {len(rpt_list)}")

# 9. DELETE siswa (cascade delete absensi & raport)
try:
    r = urllib.request.Request(BASE + f"/api/students/{sid}", method="DELETE")
    with urllib.request.urlopen(r) as resp:
        del_s = resp.status
except urllib.error.HTTPError as e:
    del_s = e.code
results.append(f"[9] DELETE /api/students/{sid} -> {del_s}")

# 10. Verifikasi DELETE
students_after, s = req("GET", "/api/students/")
ids_after = [st["id"] for st in students_after]
deleted_ok = sid not in ids_after
results.append(f"[10] Verifikasi DELETE -> siswa {sid} terhapus: {deleted_ok}")

# Tulis ke file
with open("test_result.txt", "w", encoding="utf-8") as f:
    f.write("=" * 50 + "\n")
    f.write("HASIL TEST CRUD - TK App API\n")
    f.write("=" * 50 + "\n\n")
    for line in results:
        f.write(line + "\n")
    f.write("\nSEMUA TEST SELESAI\n")

print("Test selesai. Lihat test_result.txt")
