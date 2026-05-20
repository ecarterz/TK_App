from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from database import get_db
import models, schemas

router = APIRouter(prefix="/api/reports", tags=["reports"])

# Bobot SAW
BOBOT = {
    "nam": 0.20,
    "se":  0.20,
    "kog": 0.18,
    "bhs": 0.17,
    "moh": 0.10,
    "mok": 0.10,
    "sni": 0.05,
}

def hitung_saw(skor_nam, skor_mok, skor_moh, skor_kog, skor_bhs, skor_se, skor_sni):
    """Hitung skor total SAW dan status akhir."""
    skor_total = (
        skor_nam * BOBOT["nam"] +
        skor_se  * BOBOT["se"] +
        skor_kog * BOBOT["kog"] +
        skor_bhs * BOBOT["bhs"] +
        skor_moh * BOBOT["moh"] +
        skor_mok * BOBOT["mok"] +
        skor_sni * BOBOT["sni"]
    )
    persentase = round((skor_total / 4.0) * 100, 2)

    if skor_total >= 3.5:
        status = "BSB"
    elif skor_total >= 2.5:
        status = "BSH"
    elif skor_total >= 1.5:
        status = "MB"
    else:
        status = "BB"

    return round(skor_total, 4), persentase, status


def enrich_report(r, db):
    """Tambahkan data murid ke dalam report."""
    murid = db.query(models.Murid).filter(models.Murid.id == r.student_id).first()
    out = schemas.ReportOut.model_validate(r)
    if murid:
        out.murid_name = murid.name
        out.murid_birth_date = murid.birth_date
        out.murid_kelas = murid.kelas
    return out


@router.get("/", response_model=list[schemas.ReportOut])
def get_reports(student_id: int = None, db: Session = Depends(get_db)):
    query = db.query(models.ReportPerkembangan)
    if student_id:
        query = query.filter(models.ReportPerkembangan.student_id == student_id)
    reports = query.order_by(models.ReportPerkembangan.created_at.desc()).all()
    return [enrich_report(r, db) for r in reports]


@router.get("/{report_id}", response_model=schemas.ReportOut)
def get_report(report_id: int, db: Session = Depends(get_db)):
    r = db.query(models.ReportPerkembangan).filter(models.ReportPerkembangan.id == report_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Report tidak ditemukan")
    return enrich_report(r, db)


@router.post("/", response_model=schemas.ReportOut, status_code=201)
def create_report(report: schemas.ReportCreate, db: Session = Depends(get_db)):
    # Validasi student
    murid = db.query(models.Murid).filter(models.Murid.id == report.student_id).first()
    if not murid:
        raise HTTPException(status_code=404, detail="Siswa tidak ditemukan")

    # Validasi skor (1-4)
    for field in ["skor_nam", "skor_mok", "skor_moh", "skor_kog", "skor_bhs", "skor_se", "skor_sni"]:
        val = getattr(report, field)
        if val not in [1, 2, 3, 4]:
            raise HTTPException(status_code=400, detail=f"{field} harus bernilai 1 (BB), 2 (MB), 3 (BSH), atau 4 (BSB)")

    skor_total, persentase, status_akhir = hitung_saw(
        report.skor_nam, report.skor_mok, report.skor_moh,
        report.skor_kog, report.skor_bhs, report.skor_se, report.skor_sni
    )

    db_report = models.ReportPerkembangan(
        **report.model_dump(),
        skor_total=skor_total,
        persentase=persentase,
        status_akhir=status_akhir,
        created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    db.add(db_report)
    db.commit()
    db.refresh(db_report)
    return enrich_report(db_report, db)


@router.put("/{report_id}", response_model=schemas.ReportOut)
def update_report(report_id: int, report: schemas.ReportCreate, db: Session = Depends(get_db)):
    db_report = db.query(models.ReportPerkembangan).filter(models.ReportPerkembangan.id == report_id).first()
    if not db_report:
        raise HTTPException(status_code=404, detail="Report tidak ditemukan")

    for field in ["skor_nam", "skor_mok", "skor_moh", "skor_kog", "skor_bhs", "skor_se", "skor_sni"]:
        val = getattr(report, field)
        if val not in [1, 2, 3, 4]:
            raise HTTPException(status_code=400, detail=f"{field} harus bernilai 1-4")

    skor_total, persentase, status_akhir = hitung_saw(
        report.skor_nam, report.skor_mok, report.skor_moh,
        report.skor_kog, report.skor_bhs, report.skor_se, report.skor_sni
    )

    for key, value in report.model_dump().items():
        setattr(db_report, key, value)
    db_report.skor_total = skor_total
    db_report.persentase = persentase
    db_report.status_akhir = status_akhir
    db.commit()
    db.refresh(db_report)
    return enrich_report(db_report, db)


@router.delete("/{report_id}", status_code=204)
def delete_report(report_id: int, db: Session = Depends(get_db)):
    db_report = db.query(models.ReportPerkembangan).filter(models.ReportPerkembangan.id == report_id).first()
    if not db_report:
        raise HTTPException(status_code=404, detail="Report tidak ditemukan")
    db.delete(db_report)
    db.commit()
