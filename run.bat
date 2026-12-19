@echo off
setlocal
rem Start the player from this checkout with an activated venv or Conda environment
rem (other than base); else the Conda environment named FLIR when Conda is on PATH;
rem else the python on PATH.
if defined VIRTUAL_ENV goto :run
if defined CONDA_DEFAULT_ENV if /I not "%CONDA_DEFAULT_ENV%"=="base" goto :run
where activate.bat >nul 2>nul
if not errorlevel 1 call activate.bat FLIR
:run
python "%~dp0flir_player_app.py" %*
if errorlevel 1 pause
endlocal
