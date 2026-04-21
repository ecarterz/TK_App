from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models, schemas

router = APIRouter(prefix="/api/attendance", tags=["attendance"])


@router.get("/stats-all", response_model=schemas.AttendanceStatsOut)
def get_stats_all(db: Session = Depends(get_db)):
    students = db.query(models.Murid).all()
    result = []
    for student in students:
        records = db.query(models.Kehadiran).filter(models.Kehadiran.student_id == student.id).all()
        total = len(records)
        hadir = sum(1 for r in records if r.status == "Hadir")
        izin = sum(1 for r in records if r.status == "Izin")
        sakit = sum(1 for r in records if r.status == "Sakit")
        persen_hadir = round((hadir / total * 100), 1) if total > 0 else 0.0
        result.append(schemas.AttendanceStatStudent(
            student_id=student.id,
            murid_name=student.name,
            total=total,
            hadir=hadir,
            izin=izin,
            sakit=sakit,
            persen_hadir=persen_hadir
        ))
    return schemas.AttendanceStatsOut(students=result)


@router.get("/stats/{student_id}", response_model=schemas.AttendanceStatStudent)
def get_stats_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(models.Murid).filter(models.Murid.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Siswa tidak ditemukan")
    records = db.query(models.Kehadiran).filter(models.Kehadiran.student_id == student_id).all()
    total = len(records)
    hadir = sum(1 for r in records if r.status == "Hadir")
    izin = sum(1 for r in records if r.status == "Izin")
    sakit = sum(1 for r in records if r.status == "Sakit")
    persen_hadir = round((hadir / total * 100), 1) if total > 0 else 0.0
    return schemas.AttendanceStatStudent(
        student_id=student.id,
        murid_name=student.name,
        total=total,
        hadir=hadir,
        izin=izin,
        sakit=sakit,
        persen_hadir=persen_hadir
    )


@router.get("/", response_model=list[schemas.KehadiranOut])
def get_attendance(date: str = None, db: Session = Depends(get_db)):
    query = db.query(models.Kehadiran)
    if date:
        query = query.filter(models.Kehadiran.date == date)
    records = query.all()
    result = []
    for r in records:
        out = schemas.KehadiranOut(
            id=r.id,
            student_id=r.student_id,
            date=r.date,
            status=r.status,
            murid_name=r.murid.name if r.murid else None
        )
        result.append(out)
    return result


@router.post("/", response_model=schemas.KehadiranOut, status_code=201)
def create_attendance(attendance: schemas.KehadiranCreate, db: Session = Depends(get_db)):
    student = db.query(models.Murid).filter(models.Murid.id == attendance.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Siswa tidak ditemukan")
    existing = db.query(models.Kehadiran).filter(
        models.Kehadiran.student_id == attendance.student_id,
        models.Kehadiran.date == attendance.date
    ).first()
    if existing:
        existing.status = attendance.status
        db.commit()
        db.refresh(existing)
        return schemas.KehadiranOut(
            id=existing.id,
            student_id=existing.student_id,
            date=existing.date,
            status=existing.status,
            murid_name=student.name
        )
    db_attendance = models.Kehadiran(**attendance.model_dump())
    db.add(db_attendance)
    db.commit()
    db.refresh(db_attendance)
    return schemas.KehadiranOut(
        id=db_attendance.id,
        student_id=db_attendance.student_id,
        date=db_attendance.date,
        status=db_attendance.status,
        murid_name=student.name
    )
