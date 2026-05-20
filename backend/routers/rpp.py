from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from database import get_db
import models, schemas

router = APIRouter(prefix="/api/rpp", tags=["rpp"])


@router.get("/", response_model=list[schemas.RPPOut])
def get_rpp(db: Session = Depends(get_db)):
    return db.query(models.RPP).order_by(models.RPP.tanggal_mulai.desc()).all()


@router.get("/{rpp_id}", response_model=schemas.RPPOut)
def get_rpp_by_id(rpp_id: int, db: Session = Depends(get_db)):
    rpp = db.query(models.RPP).filter(models.RPP.id == rpp_id).first()
    if not rpp:
        raise HTTPException(status_code=404, detail="RPP tidak ditemukan")
    return rpp


@router.post("/", response_model=schemas.RPPOut, status_code=201)
def create_rpp(rpp: schemas.RPPCreate, db: Session = Depends(get_db)):
    # Cek apakah sudah ada RPP untuk minggu yang sama (tumpang tindih tanggal_mulai)
    existing = db.query(models.RPP).filter(
        models.RPP.tanggal_mulai == rpp.tanggal_mulai
    ).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail="RPP untuk minggu ini sudah ada. Gunakan PUT untuk update."
        )
    db_rpp = models.RPP(
        **rpp.model_dump(),
        created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    db.add(db_rpp)
    db.commit()
    db.refresh(db_rpp)
    return db_rpp


@router.put("/{rpp_id}", response_model=schemas.RPPOut)
def update_rpp(rpp_id: int, rpp: schemas.RPPUpdate, db: Session = Depends(get_db)):
    db_rpp = db.query(models.RPP).filter(models.RPP.id == rpp_id).first()
    if not db_rpp:
        raise HTTPException(status_code=404, detail="RPP tidak ditemukan")
    for key, value in rpp.model_dump().items():
        setattr(db_rpp, key, value)
    db.commit()
    db.refresh(db_rpp)
    return db_rpp


@router.delete("/{rpp_id}", status_code=204)
def delete_rpp(rpp_id: int, db: Session = Depends(get_db)):
    db_rpp = db.query(models.RPP).filter(models.RPP.id == rpp_id).first()
    if not db_rpp:
        raise HTTPException(status_code=404, detail="RPP tidak ditemukan")
    db.delete(db_rpp)
    db.commit()
