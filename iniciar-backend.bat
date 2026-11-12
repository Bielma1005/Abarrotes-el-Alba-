@echo off
title El Alba - Backend
cd /d "%~dp0backend"

if not exist venv (
    echo Creando entorno virtual por primera vez...
    python -m venv venv
)

call venv\Scripts\activate
pip install -q -r requirements.txt

echo.
echo  Backend listo en http://127.0.0.1:8000
echo  Documentacion de la API: http://127.0.0.1:8000/docs
echo  Para detenerlo presiona Ctrl + C
echo.
uvicorn app.main:app --reload
pause
