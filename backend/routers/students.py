from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from database import get_db
import models, schemas

router = APIRouter(prefix="/api/students", tags=["students"])


@router.get("/", response_model=list[schemas.MuridOut])
def get_students(db: Session = Depends(get_db)):
    return db.query(models.Murid).all()


@router.get("/inklusi", response_model=list[schemas.MuridOut])
def get_students_inklusi(db: Session = Depends(get_db)):
    """Hanya menampilkan siswa yang berstatus inklusi/ABK."""
    return db.query(models.Murid).filter(models.Murid.is_inklusi == True).all()


@router.get("/inklusi/stats")
def get_inklusi_stats(db: Session = Depends(get_db)):
    """Statistik ringkasan siswa inklusi per jenis kebutuhan."""
    total = db.query(models.Murid).count()
    inklusi = db.query(models.Murid).filter(models.Murid.is_inklusi == True).all()
    total_inklusi = len(inklusi)

    by_jenis = {}
    for s in inklusi:
        k = s.jenis_kebutuhan or "Tidak Diketahui"
        by_jenis[k] = by_jenis.get(k, 0) + 1

    return {
        "total_siswa": total,
        "total_inklusi": total_inklusi,
        "total_reguler": total - total_inklusi,
        "by_jenis_kebutuhan": by_jenis,
    }


@router.post("/", response_model=schemas.MuridOut, status_code=201)
def create_student(student: schemas.MuridCreate, db: Session = Depends(get_db)):
    db_student = models.Murid(
        **student.model_dump(),
        created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student


@router.put("/{student_id}", response_model=schemas.MuridOut)
def update_student(student_id: int, student: schemas.MuridUpdate, db: Session = Depends(get_db)):
    db_student = db.query(models.Murid).filter(models.Murid.id == student_id).first()
    if not db_student:
        raise HTTPException(status_code=404, detail="Siswa tidak ditemukan")
    for key, value in student.model_dump().items():
        setattr(db_student, key, value)
    db.commit()
    db.refresh(db_student)
    return db_student


@router.delete("/{student_id}", status_code=204)
def delete_student(student_id: int, db: Session = Depends(get_db)):
    db_student = db.query(models.Murid).filter(models.Murid.id == student_id).first()
    if not db_student:
        raise HTTPException(status_code=404, detail="Siswa tidak ditemukan")
    db.delete(db_student)
    db.commit()
