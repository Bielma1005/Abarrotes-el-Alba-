@echo off
title El Alba - Frontend
cd /d "%~dp0frontend"

if not exist node_modules (
    echo Instalando dependencias por primera vez, puede tardar unos minutos...
    call npm install
)

echo.
echo  Abriendo la app en http://localhost:4200
echo  Para detenerla presiona Ctrl + C
echo.
call npx ng serve --open
pause
