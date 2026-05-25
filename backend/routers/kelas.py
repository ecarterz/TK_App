from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from database import get_db
import models, schemas

router = APIRouter(prefix="/api/kelas", tags=["kelas"])


@router.get("/", response_model=list[schemas.KelasOut])
def get_kelas(db: Session = Depends(get_db)):
    kelas_list = db.query(models.Kelas).order_by(models.Kelas.tingkat, models.Kelas.nama_kelas).all()
    result = []
    for k in kelas_list:
        out = schemas.KelasOut.model_validate(k)
        out.jumlah_siswa = db.query(models.Murid).filter(models.Murid.kelas == k.nama_kelas).count()
        result.append(out)
    return result


@router.get("/{kelas_id}", response_model=schemas.KelasOut)
def get_kelas_by_id(kelas_id: int, db: Session = Depends(get_db)):
    k = db.query(models.Kelas).filter(models.Kelas.id == kelas_id).first()
    if not k:
        raise HTTPException(status_code=404, detail="Kelas tidak ditemukan")
    out = schemas.KelasOut.model_validate(k)
    out.jumlah_siswa = db.query(models.Murid).filter(models.Murid.kelas == k.nama_kelas).count()
    return out


@router.post("/", response_model=schemas.KelasOut, status_code=201)
def create_kelas(kelas: schemas.KelasCreate, db: Session = Depends(get_db)):
    existing = db.query(models.Kelas).filter(models.Kelas.nama_kelas == kelas.nama_kelas).first()
    if existing:
        raise HTTPException(status_code=400, detail="Nama kelas sudah ada")
    db_kelas = models.Kelas(
        **kelas.model_dump(),
        created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    db.add(db_kelas)
    db.commit()
    db.refresh(db_kelas)
    out = schemas.KelasOut.model_validate(db_kelas)
    out.jumlah_siswa = 0
    return out


@router.put("/{kelas_id}", response_model=schemas.KelasOut)
def update_kelas(kelas_id: int, kelas: schemas.KelasUpdate, db: Session = Depends(get_db)):
    db_kelas = db.query(models.Kelas).filter(models.Kelas.id == kelas_id).first()
    if not db_kelas:
        raise HTTPException(status_code=404, detail="Kelas tidak ditemukan")
    if kelas.nama_kelas != db_kelas.nama_kelas:
        existing = db.query(models.Kelas).filter(models.Kelas.nama_kelas == kelas.nama_kelas).first()
        if existing:
            raise HTTPException(status_code=400, detail="Nama kelas sudah digunakan")
    for key, value in kelas.model_dump().items():
        setattr(db_kelas, key, value)
    db.commit()
    db.refresh(db_kelas)
    out = schemas.KelasOut.model_validate(db_kelas)
    out.jumlah_siswa = db.query(models.Murid).filter(models.Murid.kelas == db_kelas.nama_kelas).count()
    return out


@router.delete("/{kelas_id}", status_code=204)
def delete_kelas(kelas_id: int, db: Session = Depends(get_db)):
    db_kelas = db.query(models.Kelas).filter(models.Kelas.id == kelas_id).first()
    if not db_kelas:
        raise HTTPException(status_code=404, detail="Kelas tidak ditemukan")
    db.delete(db_kelas)
    db.commit()
