import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from database import engine
import models
from routers import students, attendance, story, rpp, gallery, reports

# Buat tabel jika belum ada
models.Base.metadata.create_all(bind=engine)

# Buat folder uploads jika belum ada
os.makedirs("uploads", exist_ok=True)
os.makedirs("uploads/story", exist_ok=True)

app = FastAPI(
    title="TK App API",
    description="API untuk Aplikasi Manajemen Sekolah Taman Kanak-Kanak",
    version="3.0.0"
)

# CORS untuk Vue frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(students.router)
app.include_router(attendance.router)
app.include_router(story.router)
app.include_router(rpp.router)
app.include_router(gallery.router)
app.include_router(reports.router)

# Serve uploaded images as static files
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


@app.get("/")
def root():
    return {"message": "TK App API v3.0 berjalan", "docs": "/docs"}
