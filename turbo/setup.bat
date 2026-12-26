@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -3.12 -m venv .venv
if not exist .venv\Scripts\python.exe goto fail
set "PY=.venv\Scripts\python.exe"
%PY% -m pip install --upgrade pip || goto fail
%PY% -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.6.0 torchaudio==2.6.0 || goto fail
%PY% -m pip install chatterbox-tts==0.1.7 soundfile==0.14.0 || goto fail
%PY% -m pip check || goto fail
%PY% fetch.py || goto fail
echo Ready. Edit script.txt and run speak.bat.
pause
exit /b 0
:fail
echo Setup failed. Check the message above and Python 3.12 x64.
pause
exit /b 1
