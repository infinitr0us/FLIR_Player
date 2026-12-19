@echo off
setlocal
rem Start the player from this checkout. When Conda is on PATH, the environment
rem named FLIR is activated first; otherwise the python on PATH is used.
where activate.bat >nul 2>nul
if not errorlevel 1 call activate.bat FLIR
python "%~dp0flir_player_app.py" %*
if errorlevel 1 pause
endlocal
