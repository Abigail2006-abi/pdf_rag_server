@echo off
echo Creating Virtual Environment...
python -m venv .venv
echo Installing Dependencies...
.venv\Scripts\pip install -r requirements.txt
echo Setup Complete! To run the server, type: .venv\Scripts\uvicorn app:app --reload
pause