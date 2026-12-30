@echo off
cd /d "%~dp0"
echo Installing Smart University Assistant. First installation requires internet.
where py >nul 2>&1
if %errorlevel% equ 0 (
  py -3 -m venv .venv
) else (
  python -m venv .venv
)
if errorlevel 1 goto error
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
if errorlevel 1 goto error
python -m pip install "torch>=2.6,<3" --index-url https://download.pytorch.org/whl/cpu
if errorlevel 1 goto error
python -m pip install -r requirements.txt
if errorlevel 1 goto error
python setup_models.py
if errorlevel 1 goto error
echo Setup complete. Run START_WINDOWS.bat.
pause
exit /b 0
:error
echo Setup failed. Check the error above, internet, and Python version 3.10-3.12.
pause
exit /b 1
