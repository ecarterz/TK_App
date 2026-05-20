import os
import shutil
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from datetime import datetime
from database import get_db
import models, schemas

router = APIRouter(prefix="/api/story", tags=["story"])

UPLOAD_DIR = "uploads/story"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.get("/", response_model=list[schemas.StoryOut])
def get_stories(nama_anak: str = None, db: Session = Depends(get_db)):
    query = db.query(models.StoryLearning)
    if nama_anak:
        query = query.filter(models.StoryLearning.nama_anak.ilike(f"%{nama_anak}%"))
    return query.order_by(models.StoryLearning.date.desc(), models.StoryLearning.id.desc()).all()


@router.get("/{story_id}", response_model=schemas.StoryOut)
def get_story(story_id: int, db: Session = Depends(get_db)):
    story = db.query(models.StoryLearning).filter(models.StoryLearning.id == story_id).first()
    if not story:
        raise HTTPException(status_code=404, detail="Story tidak ditemukan")
    return story


@router.post("/", response_model=schemas.StoryOut, status_code=201)
def create_story(story: schemas.StoryCreate, db: Session = Depends(get_db)):
    db_story = models.StoryLearning(
        **story.model_dump(),
        created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    db.add(db_story)
    db.commit()
    db.refresh(db_story)
    return db_story


@router.put("/{story_id}", response_model=schemas.StoryOut)
def update_story(story_id: int, story: schemas.StoryUpdate, db: Session = Depends(get_db)):
    db_story = db.query(models.StoryLearning).filter(models.StoryLearning.id == story_id).first()
    if not db_story:
        raise HTTPException(status_code=404, detail="Story tidak ditemukan")
    for key, value in story.model_dump().items():
        setattr(db_story, key, value)
    db.commit()
    db.refresh(db_story)
    return db_story


@router.post("/{story_id}/upload-foto", response_model=schemas.StoryOut)
async def upload_foto(story_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    db_story = db.query(models.StoryLearning).filter(models.StoryLearning.id == story_id).first()
    if not db_story:
        raise HTTPException(status_code=404, detail="Story tidak ditemukan")

    # Hapus foto lama jika ada
    if db_story.foto_path:
        old_path = db_story.foto_path.lstrip("/")
        if os.path.exists(old_path):
            os.remove(old_path)

    # Simpan foto baru
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in [".jpg", ".jpeg", ".png", ".webp", ".gif"]:
        raise HTTPException(status_code=400, detail="Format file tidak didukung")

    filename = f"story_{story_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}{ext}"
    file_path = os.path.join(UPLOAD_DIR, filename)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    db_story.foto_path = f"/{file_path.replace(os.sep, '/')}"
    db.commit()
    db.refresh(db_story)
    return db_story


@router.delete("/{story_id}", status_code=204)
def delete_story(story_id: int, db: Session = Depends(get_db)):
    db_story = db.query(models.StoryLearning).filter(models.StoryLearning.id == story_id).first()
    if not db_story:
        raise HTTPException(status_code=404, detail="Story tidak ditemukan")
    # Hapus foto jika ada
    if db_story.foto_path:
        old_path = db_story.foto_path.lstrip("/")
        if os.path.exists(old_path):
            os.remove(old_path)
    db.delete(db_story)
    db.commit()
