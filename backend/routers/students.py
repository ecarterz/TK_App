from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from database import get_db
import models, schemas

router = APIRouter(prefix="/api/students", tags=["students"])


@router.get("/", response_model=list[schemas.MuridOut])
def get_students(db: Session = Depends(get_db)):
    return db.query(models.Murid).all()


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
