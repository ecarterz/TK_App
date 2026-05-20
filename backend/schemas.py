from pydantic import BaseModel
from typing import Optional, List


# ─── Murid ───────────────────────────────────────────────────────────────────

class MuridBase(BaseModel):
    name: str
    birth_date: str
    kelas: str
    is_inklusi: bool = False
    jenis_kebutuhan: Optional[str] = None
    catatan_inklusi: Optional[str] = None

class MuridCreate(MuridBase):
    pass

class MuridUpdate(MuridBase):
    pass

class MuridOut(MuridBase):
    id: int
    created_at: str
    is_inklusi: bool
    jenis_kebutuhan: Optional[str] = None
    catatan_inklusi: Optional[str] = None

    class Config:
        from_attributes = True


# ─── Kehadiran ────────────────────────────────────────────────────────────────

class KehadiranBase(BaseModel):
    student_id: int
    date: str
    status: str  # Hadir / Izin / Sakit

class KehadiranCreate(KehadiranBase):
    pass

class KehadiranOut(KehadiranBase):
    id: int
    murid_name: Optional[str] = None

    class Config:
        from_attributes = True

class AttendanceStatStudent(BaseModel):
    student_id: int
    murid_name: str
    total: int
    hadir: int
    izin: int
    sakit: int
    persen_hadir: float

class AttendanceStatsOut(BaseModel):
    students: list[AttendanceStatStudent]


# ─── Gallery ──────────────────────────────────────────────────────────────────

GALLERY_KATEGORI = ["Kegiatan", "Prestasi", "Acara", "Outing", "Lainnya"]

class GalleryOut(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    kategori: str
    image_path: str
    upload_date: str

    class Config:
        from_attributes = True

class GalleryStatsOut(BaseModel):
    total: int
    by_kategori: dict


# ─── Story Learning (Multi-Aspek) ────────────────────────────────────────────

class StoryBase(BaseModel):
    nama_anak: str
    date: str
    catatan_kognitif: str
    catatan_bahasa: str
    catatan_motorik_kasar: str
    catatan_motorik_halus: str
    catatan_sosial_emosional: str
    catatan_seni: str
    foto_path: Optional[str] = None

class StoryCreate(StoryBase):
    pass

class StoryUpdate(StoryBase):
    pass

class StoryOut(StoryBase):
    id: int
    created_at: str

    class Config:
        from_attributes = True


# ─── Report Perkembangan (SAW) ────────────────────────────────────────────────

LEVEL_MAP = {"BB": 1, "MB": 2, "BSH": 3, "BSB": 4}
LEVEL_REVERSE = {1: "BB", 2: "MB", 3: "BSH", 4: "BSB"}

# Bobot SAW per aspek (total = 1.0)
BOBOT_SAW = {
    "nam": 0.20,   # Nilai Agama & Moral
    "se":  0.20,   # Sosial Emosional
    "kog": 0.18,   # Kognitif
    "bhs": 0.17,   # Bahasa
    "moh": 0.10,   # Motorik Halus
    "mok": 0.10,   # Motorik Kasar
    "sni": 0.05,   # Seni
}

class AspekInput(BaseModel):
    """Skor aspek dalam bentuk BB/MB/BSH/BSB"""
    level_nam: str   # Nilai Agama & Moral
    level_mok: str   # Motorik Kasar
    level_moh: str   # Motorik Halus
    level_kog: str   # Kognitif
    level_bhs: str   # Bahasa
    level_se: str    # Sosial Emosional
    level_sni: str   # Seni

class ReportCreate(BaseModel):
    student_id: int
    periode: str
    skor_nam: int
    skor_mok: int
    skor_moh: int
    skor_kog: int
    skor_bhs: int
    skor_se: int
    skor_sni: int
    catatan_tambahan: Optional[str] = None

class ReportOut(BaseModel):
    id: int
    student_id: int
    periode: str
    skor_nam: int
    skor_mok: int
    skor_moh: int
    skor_kog: int
    skor_bhs: int
    skor_se: int
    skor_sni: int
    skor_total: float
    persentase: float
    status_akhir: str
    catatan_tambahan: Optional[str] = None
    created_at: str
    # Enriched fields (dari join dengan Murid)
    murid_name: Optional[str] = None
    murid_birth_date: Optional[str] = None
    murid_kelas: Optional[str] = None

    class Config:
        from_attributes = True


# ─── RPP Mingguan ─────────────────────────────────────────────────────────────

class RPPBase(BaseModel):
    tanggal_mulai: str
    tanggal_selesai: str
    tema: str
    sub_tema: str
    karakter: Optional[str] = None
    kegiatan_pembuka: str
    kegiatan_inti: str
    kegiatan_penutup: str

class RPPCreate(RPPBase):
    pass

class RPPUpdate(BaseModel):
    tanggal_mulai: str
    tanggal_selesai: str
    tema: str
    sub_tema: str
    karakter: Optional[str] = None
    kegiatan_pembuka: str
    kegiatan_inti: str
    kegiatan_penutup: str

class RPPOut(RPPBase):
    id: int
    created_at: str

    class Config:
        from_attributes = True
