@echo off
cd /d D:\ML_Project\Python
py -m uvicorn app.main:app --reload
pause
