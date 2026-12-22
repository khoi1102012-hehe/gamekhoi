@echo off
REM ==========================================================================
REM  Dong goi game "Sinh nhat thu 18" thanh 1 file SinhNhat18.exe (Windows).
REM  Cach dung: bam dup vao file nay. Can cai Python 3.10+ truoc
REM  (https://www.python.org, nho tick "Add python.exe to PATH" khi cai).
REM  Xong se co file:  dist\SinhNhat18.exe  -> gui file do cho ban be la choi.
REM ==========================================================================
setlocal
cd /d "%~dp0"

set PY=
where py >nul 2>nul && set PY=py -3
if not defined PY (
    where python >nul 2>nul && set PY=python
)
if not defined PY (
    echo [LOI] Khong tim thay Python. Hay cai Python 3 tu python.org roi chay lai.
    pause
    exit /b 1
)

echo === 1/3  Cai thu vien (pygame-ce, numpy, pyinstaller) ===
%PY% -m pip install --upgrade pip
%PY% -m pip install --upgrade pygame-ce numpy pyinstaller
if errorlevel 1 (
    echo [LOI] Cai thu vien that bai. Kiem tra mang Internet roi chay lai.
    pause
    exit /b 1
)

echo === 2/3  Dong goi (mat vai phut) ===
if exist build rmdir /s /q build
if exist SinhNhat18.spec del /q SinhNhat18.spec
%PY% -m PyInstaller --noconfirm --clean --onefile --noconsole --name SinhNhat18 sinhnhat18.py
if errorlevel 1 (
    echo [LOI] Dong goi that bai, xem dong bao loi o tren.
    pause
    exit /b 1
)

echo === 3/3  Xong! ===
echo File game: %cd%\dist\SinhNhat18.exe
echo (File luu game sinhnhat18_save.json se tu tao ben canh file .exe khi choi.)
explorer "%cd%\dist"
pause
