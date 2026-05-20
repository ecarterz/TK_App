from sqlalchemy import Column, Integer, String, ForeignKey, Text, Boolean, Float
from sqlalchemy.orm import relationship
from database import Base


class Murid(Base):
    __tablename__ = "murid"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    birth_date = Column(String, nullable=False)
    kelas = Column(String, nullable=False)
    created_at = Column(String, nullable=False)

    # Inklusi / ABK
    is_inklusi = Column(Boolean, default=False, nullable=False)
    jenis_kebutuhan = Column(String, nullable=True)   # Kategori hambatan
    catatan_inklusi = Column(Text, nullable=True)      # Catatan penanganan khusus

    kehadiran = relationship("Kehadiran", back_populates="murid", cascade="all, delete")


class Kehadiran(Base):
    __tablename__ = "kehadiran"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("murid.id"), nullable=False)
    date = Column(String, nullable=False)
    status = Column(String, nullable=False)  # Hadir / Izin / Sakit

    murid = relationship("Murid", back_populates="kehadiran")


class Gallery(Base):
    __tablename__ = "gallery"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    kategori = Column(String, nullable=False, default="Kegiatan")  # Kegiatan/Prestasi/Acara/Outing
    image_path = Column(String, nullable=False)
    upload_date = Column(String, nullable=False)


class StoryLearning(Base):
    """
    Catatan perkembangan anak per sesi.
    Semua 5 aspek wajib diisi. Judul & kategori dihapus.
    """
    __tablename__ = "story_learning"

    id = Column(Integer, primary_key=True, index=True)
    nama_anak = Column(String, nullable=False)          # Nama anak yang diamati
    date = Column(String, nullable=False)               # Tanggal pengamatan
    catatan_kognitif = Column(Text, nullable=False)     # Aspek Kognitif
    catatan_bahasa = Column(Text, nullable=False)       # Aspek Bahasa
    catatan_motorik_kasar = Column(Text, nullable=False)   # Aspek Motorik Kasar
    catatan_motorik_halus = Column(Text, nullable=False)   # Aspek Motorik Halus
    catatan_sosial_emosional = Column(Text, nullable=False)  # Aspek Sosial Emosional
    catatan_seni = Column(Text, nullable=False)         # Aspek Seni
    foto_path = Column(String, nullable=True)           # Opsional foto kegiatan
    created_at = Column(String, nullable=False)


class ReportPerkembangan(Base):
    """
    Laporan perkembangan anak per periode menggunakan metode SAW.
    Skor: BB=1, MB=2, BSH=3, BSB=4 untuk setiap dari 7 aspek.
    """
    __tablename__ = "report_perkembangan"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("murid.id"), nullable=False)
    periode = Column(String, nullable=False)            # Contoh: "Mei 2025" atau tanggal

    # 7 Aspek penilaian (BB/MB/BSH/BSB)
    skor_nam = Column(Integer, nullable=False)          # Nilai Agama & Moral
    skor_mok = Column(Integer, nullable=False)          # Motorik Kasar
    skor_moh = Column(Integer, nullable=False)          # Motorik Halus
    skor_kog = Column(Integer, nullable=False)          # Kognitif
    skor_bhs = Column(Integer, nullable=False)          # Bahasa
    skor_se = Column(Integer, nullable=False)           # Sosial Emosional
    skor_sni = Column(Integer, nullable=False)          # Seni

    # Hasil kalkulasi SAW (disimpan agar tidak perlu hitung ulang)
    skor_total = Column(Float, nullable=False)
    persentase = Column(Float, nullable=False)
    status_akhir = Column(String, nullable=False)       # BB / MB / BSH / BSB

    catatan_tambahan = Column(Text, nullable=True)
    created_at = Column(String, nullable=False)


class RPP(Base):
    """RPP Mingguan — mencakup rentang tanggal seminggu."""
    __tablename__ = "rpp"

    id = Column(Integer, primary_key=True, index=True)
    tanggal_mulai = Column(String, nullable=False)      # Senin minggu tsb
    tanggal_selesai = Column(String, nullable=False)    # Jumat/Sabtu minggu tsb
    tema = Column(String, nullable=False)
    sub_tema = Column(String, nullable=False)
    karakter = Column(String, nullable=True)            # Nilai karakter minggu ini
    kegiatan_pembuka = Column(Text, nullable=False)
    kegiatan_inti = Column(Text, nullable=False)
    kegiatan_penutup = Column(Text, nullable=False)
    created_at = Column(String, nullable=False)
