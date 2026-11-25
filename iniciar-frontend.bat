@echo off
title El Alba - Frontend
cd /d "%~dp0frontend"

if not exist node_modules (
    echo Instalando dependencias por primera vez, puede tardar unos minutos...
    call npm install
)

echo.
echo  Abriendo la app en http://localhost:4200
echo  Para telefonos en la misma red, abre la app con la IP de esta computadora y permite el puerto 4200 en el firewall.
echo  Para detenerla presiona Ctrl + C
echo.
call npx ng serve --host 0.0.0.0 --open
pause
