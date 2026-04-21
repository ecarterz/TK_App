import os
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from datetime import datetime
import aiofiles
from database import get_db
import models, schemas

router = APIRouter(prefix="/api/gallery", tags=["gallery"])

UPLOAD_DIR = "uploads"
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}
KATEGORI_LIST = ["Kegiatan", "Prestasi", "Acara", "Outing", "Lainnya"]


@router.get("/stats", response_model=schemas.GalleryStatsOut)
def get_gallery_stats(db: Session = Depends(get_db)):
    items = db.query(models.Gallery).all()
    total = len(items)
    by_kategori = {k: 0 for k in KATEGORI_LIST}
    for item in items:
        if item.kategori in by_kategori:
            by_kategori[item.kategori] += 1
    return schemas.GalleryStatsOut(total=total, by_kategori=by_kategori)


@router.get("/", response_model=list[schemas.GalleryOut])
def get_gallery(kategori: str = None, db: Session = Depends(get_db)):
    query = db.query(models.Gallery)
    if kategori:
        query = query.filter(models.Gallery.kategori == kategori)
    return query.order_by(models.Gallery.upload_date.desc(), models.Gallery.id.desc()).all()


@router.post("/", response_model=schemas.GalleryOut, status_code=201)
async def upload_photo(
    title: str = Form(...),
    description: str = Form(""),
    kategori: str = Form("Kegiatan"),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="File harus berupa gambar (JPG, PNG, GIF, WEBP)")
    if kategori not in KATEGORI_LIST:
        raise HTTPException(status_code=400, detail=f"Kategori tidak valid. Pilihan: {KATEGORI_LIST}")

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    ext = file.filename.rsplit(".", 1)[-1] if "." in file.filename else "jpg"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    filename = f"gallery_{timestamp}.{ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)

    async with aiofiles.open(filepath, "wb") as out:
        content = await file.read()
        await out.write(content)

    db_item = models.Gallery(
        title=title,
        description=description or None,
        kategori=kategori,
        image_path=filename,
        upload_date=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


@router.put("/{gallery_id}", response_model=schemas.GalleryOut)
async def update_gallery(
    gallery_id: int,
    title: str = Form(...),
    description: str = Form(""),
    kategori: str = Form("Kegiatan"),
    db: Session = Depends(get_db)
):
    item = db.query(models.Gallery).filter(models.Gallery.id == gallery_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Foto tidak ditemukan")
    item.title = title
    item.description = description or None
    item.kategori = kategori
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{gallery_id}", status_code=204)
def delete_photo(gallery_id: int, db: Session = Depends(get_db)):
    item = db.query(models.Gallery).filter(models.Gallery.id == gallery_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Foto tidak ditemukan")
    filepath = os.path.join(UPLOAD_DIR, item.image_path)
    if os.path.exists(filepath):
        os.remove(filepath)
    db.delete(item)
    db.commit()
