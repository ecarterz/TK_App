from sqlalchemy import Column, Integer, String, ForeignKey, Text, Boolean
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
    __tablename__ = "story_learning"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(String, nullable=False)
    judul = Column(String, nullable=False)
    isi = Column(Text, nullable=False)
    kategori = Column(String, nullable=False)  # Kognitif/Bahasa/Motorik/Sosial-Emosional/Seni
    created_at = Column(String, nullable=False)


class RPP(Base):
    __tablename__ = "rpp"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(String, nullable=False, unique=True)
    tema = Column(String, nullable=False)
    sub_tema = Column(String, nullable=False)
    kegiatan_pembuka = Column(Text, nullable=False)
    kegiatan_inti = Column(Text, nullable=False)
    kegiatan_penutup = Column(Text, nullable=False)
    created_at = Column(String, nullable=False)


