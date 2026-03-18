@echo off
echo =========================================
echo KHỞI ĐỘNG BACKEND - SMART VOUCHER AGENT
echo =========================================
cd backend

echo Dang cai dat thu vien neu chua co...
pip install -r requirements.txt >nul 2>&1

echo Khoi dong Server API (FastAPI) tren port 8000...
uvicorn main:app --reload --host 127.0.0.1 --port 8000
pause
