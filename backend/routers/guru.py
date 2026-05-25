from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from database import get_db
import models, schemas

router = APIRouter(prefix="/api/guru", tags=["guru"])


@router.get("/", response_model=list[schemas.GuruOut])
def get_guru(db: Session = Depends(get_db)):
    return db.query(models.Guru).order_by(models.Guru.name).all()


@router.get("/{guru_id}", response_model=schemas.GuruOut)
def get_guru_by_id(guru_id: int, db: Session = Depends(get_db)):
    guru = db.query(models.Guru).filter(models.Guru.id == guru_id).first()
    if not guru:
        raise HTTPException(status_code=404, detail="Guru tidak ditemukan")
    return guru


@router.post("/", response_model=schemas.GuruOut, status_code=201)
def create_guru(guru: schemas.GuruCreate, db: Session = Depends(get_db)):
    existing = db.query(models.Guru).filter(models.Guru.email == guru.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email guru sudah terdaftar")
    db_guru = models.Guru(
        **guru.model_dump(),
        created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    db.add(db_guru)
    db.commit()
    db.refresh(db_guru)
    return db_guru


@router.put("/{guru_id}", response_model=schemas.GuruOut)
def update_guru(guru_id: int, guru: schemas.GuruUpdate, db: Session = Depends(get_db)):
    db_guru = db.query(models.Guru).filter(models.Guru.id == guru_id).first()
    if not db_guru:
        raise HTTPException(status_code=404, detail="Guru tidak ditemukan")
    # Cek duplikat email jika berubah
    if guru.email != db_guru.email:
        existing = db.query(models.Guru).filter(models.Guru.email == guru.email).first()
        if existing:
            raise HTTPException(status_code=400, detail="Email sudah digunakan guru lain")
    for key, value in guru.model_dump().items():
        setattr(db_guru, key, value)
    db.commit()
    db.refresh(db_guru)
    return db_guru


@router.delete("/{guru_id}", status_code=204)
def delete_guru(guru_id: int, db: Session = Depends(get_db)):
    db_guru = db.query(models.Guru).filter(models.Guru.id == guru_id).first()
    if not db_guru:
        raise HTTPException(status_code=404, detail="Guru tidak ditemukan")
    db.delete(db_guru)
    db.commit()
