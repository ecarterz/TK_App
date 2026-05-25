from sqlalchemy import Column, Integer, String, ForeignKey, Text, Boolean, Float
from sqlalchemy.orm import relationship
from database import Base


class Murid(Base):
    __tablename__ = "murid"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    birth_date = Column(String, nullable=False)
    jenis_kelamin = Column(String, nullable=True)      # Laki-laki / Perempuan
    kelas = Column(String, nullable=False)
    nama_orang_tua = Column(String, nullable=True)     # Nama wali/orang tua
    created_at = Column(String, nullable=False)

    # Inklusi / ABK
    is_inklusi = Column(Boolean, default=False, nullable=False)
    jenis_kebutuhan = Column(String, nullable=True)
    catatan_inklusi = Column(Text, nullable=True)

    kehadiran = relationship("Kehadiran", back_populates="murid", cascade="all, delete")


class Kehadiran(Base):
    __tablename__ = "kehadiran"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("murid.id"), nullable=False)
    date = Column(String, nullable=False)
    status = Column(String, nullable=False)  # Hadir / Izin / Sakit

    murid = relationship("Murid", back_populates="kehadiran")


class Guru(Base):
    """Data guru yang menggunakan sistem."""
    __tablename__ = "guru"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True)
    no_hp = Column(String, nullable=True)
    jabatan = Column(String, nullable=True)       # Wali Kelas, Guru Bantu, dll
    kelas_ajar = Column(String, nullable=True)    # TK A / TK B / dll
    created_at = Column(String, nullable=False)


class Kelas(Base):
    """Data kelas yang tersedia di sekolah."""
    __tablename__ = "kelas"

    id = Column(Integer, primary_key=True, index=True)
    nama_kelas = Column(String, nullable=False, unique=True)   # Contoh: TK B - Mawar
    tingkat = Column(String, nullable=False)                   # TK A / TK B
    wali_kelas = Column(String, nullable=True)                 # Nama wali kelas
    tahun_ajaran = Column(String, nullable=True)               # Contoh: 2024/2025
    created_at = Column(String, nullable=False)


class Gallery(Base):
    __tablename__ = "gallery"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    kategori = Column(String, nullable=False, default="Kegiatan")
    image_path = Column(String, nullable=False)
    upload_date = Column(String, nullable=False)


class StoryLearning(Base):
    """
    Catatan perkembangan anak per sesi.
    7 aspek sesuai PDF: Agama & Moral, Kognitif, Bahasa, Motorik Kasar,
    Motorik Halus, Sosial Emosional, Seni.
    """
    __tablename__ = "story_learning"

    id = Column(Integer, primary_key=True, index=True)
    nama_anak = Column(String, nullable=False)
    date = Column(String, nullable=False)
    catatan_agama_moral = Column(Text, nullable=False)       # Aspek Agama & Moral
    catatan_kognitif = Column(Text, nullable=False)
    catatan_bahasa = Column(Text, nullable=False)
    catatan_motorik_kasar = Column(Text, nullable=False)
    catatan_motorik_halus = Column(Text, nullable=False)
    catatan_sosial_emosional = Column(Text, nullable=False)
    catatan_seni = Column(Text, nullable=False)
    foto_path = Column(String, nullable=True)
    created_at = Column(String, nullable=False)


class ReportPerkembangan(Base):
    """
    Laporan perkembangan anak dengan metode Weighted Score.
    Bobot sesuai PDF: NAM 20%, SE 20%, KOG 15%, BHS 15%, MOH 10%, MOK 10%, SNI 10%.
    Threshold: BB<2.0, MB 2.0-2.9, BSH 3.0-3.4, BSB>=3.5
    """
    __tablename__ = "report_perkembangan"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("murid.id"), nullable=False)
    periode = Column(String, nullable=False)

    # 7 Aspek penilaian (BB=1, MB=2, BSH=3, BSB=4)
    skor_nam = Column(Integer, nullable=False)   # Nilai Agama & Moral
    skor_mok = Column(Integer, nullable=False)   # Motorik Kasar
    skor_moh = Column(Integer, nullable=False)   # Motorik Halus
    skor_kog = Column(Integer, nullable=False)   # Kognitif
    skor_bhs = Column(Integer, nullable=False)   # Bahasa
    skor_se = Column(Integer, nullable=False)    # Sosial Emosional
    skor_sni = Column(Integer, nullable=False)   # Seni

    skor_total = Column(Float, nullable=False)
    persentase = Column(Float, nullable=False)
    status_akhir = Column(String, nullable=False)

    catatan_tambahan = Column(Text, nullable=True)
    created_at = Column(String, nullable=False)


class RPP(Base):
    """RPP Mingguan."""
    __tablename__ = "rpp"

    id = Column(Integer, primary_key=True, index=True)
    tanggal_mulai = Column(String, nullable=False)
    tanggal_selesai = Column(String, nullable=False)
    tema = Column(String, nullable=False)
    sub_tema = Column(String, nullable=False)
    karakter = Column(String, nullable=True)
    kegiatan_pembuka = Column(Text, nullable=False)
    kegiatan_inti = Column(Text, nullable=False)
    kegiatan_penutup = Column(Text, nullable=False)
    created_at = Column(String, nullable=False)
