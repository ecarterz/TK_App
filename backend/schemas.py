from pydantic import BaseModel
from typing import Optional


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



KATEGORI_LIST = ["Kognitif", "Bahasa", "Motorik", "Sosial-Emosional", "Seni"]

class StoryBase(BaseModel):
    date: str
    judul: str
    isi: str
    kategori: str

class StoryCreate(StoryBase):
    pass

class StoryUpdate(StoryBase):
    pass

class StoryOut(StoryBase):
    id: int
    created_at: str

    class Config:
        from_attributes = True

class KategoriStat(BaseModel):
    kategori: str
    frekuensi: int
    persen: float

class StoryStatsOut(BaseModel):
    total: int
    stats: list[KategoriStat]
    kategori_dominan: Optional[str] = None


# ─── RPP ─────────────────────────────────────────────────────────────────────

class RPPBase(BaseModel):
    date: str
    tema: str
    sub_tema: str
    kegiatan_pembuka: str
    kegiatan_inti: str
    kegiatan_penutup: str

class RPPCreate(RPPBase):
    pass

class RPPUpdate(BaseModel):
    tema: str
    sub_tema: str
    kegiatan_pembuka: str
    kegiatan_inti: str
    kegiatan_penutup: str

class RPPOut(RPPBase):
    id: int
    created_at: str

    class Config:
        from_attributes = True


