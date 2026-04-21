@echo off
title TK App - Starter
color 0A

echo ============================================
echo   TK App - Aplikasi Manajemen Sekolah TK
echo ============================================
echo.
echo [1/2] Menjalankan Backend (FastAPI)...
start "TK App - Backend" cmd /k "cd /d %~dp0backend && python -m uvicorn main:app --reload --port 8000"

timeout /t 3 /nobreak >nul

echo [2/2] Menjalankan Frontend (Vue)...
start "TK App - Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

timeout /t 4 /nobreak >nul

echo.
echo ============================================
echo   Aplikasi siap digunakan!
echo   Buka browser: http://localhost:5173
echo ============================================
echo.
echo Tekan sembarang tombol untuk membuka browser...
pause >nul
start http://localhost:5173
