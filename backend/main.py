import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from database import engine
import models
from routers import students, attendance, story, rpp, gallery, reports, guru, kelas

# Buat tabel jika belum ada
models.Base.metadata.create_all(bind=engine)

# Buat folder uploads jika belum ada
os.makedirs("uploads", exist_ok=True)
os.makedirs("uploads/story", exist_ok=True)

app = FastAPI(
    title="TK App API",
    description="API untuk Aplikasi Manajemen Sekolah Taman Kanak-Kanak",
    version="4.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(students.router)
app.include_router(attendance.router)
app.include_router(story.router)
app.include_router(rpp.router)
app.include_router(gallery.router)
app.include_router(reports.router)
app.include_router(guru.router)
app.include_router(kelas.router)

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


@app.get("/")
def root():
    return {"message": "TK App API v4.0 berjalan", "docs": "/docs"}
