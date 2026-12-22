#!/usr/bin/env bash
# Dong goi game "Sinh nhat thu 18" thanh 1 file chay duoc (Mac / Linux).
# Cach dung:  bash dong_goi.sh      -> ra file dist/SinhNhat18
# Luu y: PyInstaller chi dong goi cho dung he dieu hanh dang chay.
# Muon ra .exe cho Windows thi chay dong_goi.bat tren may Windows.
set -e
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
command -v "$PY" >/dev/null || { echo "[LOI] Khong tim thay python3"; exit 1; }

echo "=== 1/3  Cai thu vien ==="
"$PY" -m pip install --upgrade pygame-ce numpy pyinstaller

echo "=== 2/3  Dong goi ==="
rm -rf build SinhNhat18.spec
"$PY" -m PyInstaller --noconfirm --clean --onefile --windowed --name SinhNhat18 sinhnhat18.py

echo "=== 3/3  Xong: $(pwd)/dist/ ==="
ls -la dist
