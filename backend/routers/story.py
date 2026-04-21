from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from database import get_db
import models, schemas

router = APIRouter(prefix="/api/story", tags=["story"])

KATEGORI_LIST = ["Kognitif", "Bahasa", "Motorik", "Sosial-Emosional", "Seni"]


@router.get("/stats", response_model=schemas.StoryStatsOut)
def get_story_stats(db: Session = Depends(get_db)):
    stories = db.query(models.StoryLearning).all()
    total = len(stories)
    frek = {k: 0 for k in KATEGORI_LIST}
    for s in stories:
        if s.kategori in frek:
            frek[s.kategori] += 1
    stats = []
    for k, v in frek.items():
        persen = round((v / total * 100), 1) if total > 0 else 0.0
        stats.append(schemas.KategoriStat(kategori=k, frekuensi=v, persen=persen))
    # Urutkan dari frekuensi tertinggi
    stats.sort(key=lambda x: x.frekuensi, reverse=True)
    kategori_dominan = stats[0].kategori if total > 0 and stats[0].frekuensi > 0 else None
    return schemas.StoryStatsOut(total=total, stats=stats, kategori_dominan=kategori_dominan)


@router.get("/", response_model=list[schemas.StoryOut])
def get_stories(kategori: str = None, db: Session = Depends(get_db)):
    query = db.query(models.StoryLearning)
    if kategori:
        query = query.filter(models.StoryLearning.kategori == kategori)
    return query.order_by(models.StoryLearning.date.desc(), models.StoryLearning.id.desc()).all()


@router.get("/{story_id}", response_model=schemas.StoryOut)
def get_story(story_id: int, db: Session = Depends(get_db)):
    story = db.query(models.StoryLearning).filter(models.StoryLearning.id == story_id).first()
    if not story:
        raise HTTPException(status_code=404, detail="Story tidak ditemukan")
    return story


@router.post("/", response_model=schemas.StoryOut, status_code=201)
def create_story(story: schemas.StoryCreate, db: Session = Depends(get_db)):
    if story.kategori not in KATEGORI_LIST:
        raise HTTPException(status_code=400, detail=f"Kategori tidak valid. Pilihan: {KATEGORI_LIST}")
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
    if story.kategori not in KATEGORI_LIST:
        raise HTTPException(status_code=400, detail=f"Kategori tidak valid. Pilihan: {KATEGORI_LIST}")
    for key, value in story.model_dump().items():
        setattr(db_story, key, value)
    db.commit()
    db.refresh(db_story)
    return db_story


@router.delete("/{story_id}", status_code=204)
def delete_story(story_id: int, db: Session = Depends(get_db)):
    db_story = db.query(models.StoryLearning).filter(models.StoryLearning.id == story_id).first()
    if not db_story:
        raise HTTPException(status_code=404, detail="Story tidak ditemukan")
    db.delete(db_story)
    db.commit()
