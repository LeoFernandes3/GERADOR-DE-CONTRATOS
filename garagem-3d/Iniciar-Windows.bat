@echo off
title Garagem 3D - Servidor
cd /d "%~dp0"
echo.
echo   Iniciando o sistema da Garagem 3D...
echo   Nao feche esta janela enquanto estiver usando o sistema.
echo.
python servidor.py
if errorlevel 1 (
  echo.
  echo   Nao foi possivel iniciar. Verifique se o Python esta instalado:
  echo   https://www.python.org/downloads/  ^(marque "Add Python to PATH"^)
  echo.
  pause
)
