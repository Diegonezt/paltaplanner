@echo off
cd /d %~dp0\..
py -3 -m venv .venv-build
call .venv-build\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements-build.txt
python build.py
echo Aplicacion creada en dist\PaltaPlanner\
