@echo off
rem Panel en Windows en http://localhost:8503 (puerto en .streamlit\config.toml). La primera vez crea
rem venv-windows\ e instala las dependencias; despues, solo si ha cambiado requirements.txt.
rem El entorno es aparte de venv\, el de Linux: la carpeta puede estar compartida entre los dos.
rem Los mensajes van sin acentos: la consola de Windows no siempre los muestra bien.
setlocal
cd /d "%~dp0"
if not exist requirements.txt goto sin_extraer

set "PY=venv-windows\Scripts\python.exe"
if not exist "%PY%" goto crear
"%PY%" -c "" >nul 2>nul
if not errorlevel 1 goto dependencias

:crear
set "BASE=py -3"
%BASE% -c "import sys; sys.exit(sys.version_info < (3, 12))" >nul 2>nul
if not errorlevel 1 goto crear_venv
set "BASE=python"
%BASE% -c "import sys; sys.exit(sys.version_info < (3, 12))" >nul 2>nul
if errorlevel 1 goto sin_python
:crear_venv
echo Primera vez: preparando la aplicacion. Tarda unos minutos.
%BASE% -m venv --clear venv-windows
if errorlevel 1 goto error

:dependencias
rem La copia de requirements.txt se guarda al terminar: una instalacion cortada se repite.
fc /b requirements.txt venv-windows\requirements-instalado.txt >nul 2>nul
if not errorlevel 1 goto arrancar
echo Instalando dependencias...
"%PY%" -m pip install -q --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto error
copy /y requirements.txt venv-windows\requirements-instalado.txt >nul

:arrancar
echo Para cerrar el panel, cierra esta ventana.
"%PY%" -m streamlit run streamlit_app/app.py --server.headless false --server.showEmailPrompt false %*
if errorlevel 1 goto error
exit /b 0

:sin_extraer
echo Extrae primero el ZIP entero (clic derecho, Extraer todo) y abre start.cmd desde la carpeta extraida.
pause
exit /b 1

:sin_python
echo Hace falta Python 3.12 o superior: https://www.python.org/downloads/
echo Despues de instalarlo, vuelve a abrir start.cmd.
pause
exit /b 1

:error
echo.
echo No se ha podido completar. El motivo esta en los mensajes de arriba.
pause
exit /b 1
