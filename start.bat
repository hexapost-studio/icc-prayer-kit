@echo off
cd /d "%~dp0"
title ICC Prayer Kit

where node >nul 2>&1
if errorlevel 1 (
    echo  Node.js est requis. Telechargez-le sur https://nodejs.org
    start "" "https://nodejs.org"
    pause & exit /b 1
)

if not exist "node_modules" (
    echo  Installation des dependances (une seule fois)...
    call npm install --silent
)

if "%ANTHROPIC_API_KEY%"=="" (
    echo.
    echo  Cle API manquante.
    echo  Definis ANTHROPIC_API_KEY dans les variables d'environnement Windows
    echo  ou dans un fichier .env (ex: ANTHROPIC_API_KEY=sk-ant-...)
    echo.
)

echo.
echo  ICC Prayer Kit
echo  --------------------------------
echo  Dashboard  -^> http://localhost:3000/
echo  --------------------------------
echo.

start "" "http://localhost:3000"
node server.js
pause
