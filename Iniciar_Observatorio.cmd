@echo off
setlocal
cd /d "%~dp0"

set "PORT=8502"
set "URL=http://localhost:%PORT%"
set "PYTHON_APP=%USERPROFILE%\OneDrive\VS_CODE_PYTHON\venv_equipo_nuevo\Scripts\python.exe"

REM Si el servidor ya esta encendido en el puerto 8502, solo abrir el navegador
powershell -NoProfile -Command "$c = New-Object System.Net.Sockets.TcpClient; try { $c.Connect('127.0.0.1', %PORT%); $c.Close(); exit 0 } catch { exit 1 }"
if %errorlevel%==0 (
    echo El Observatorio ya esta corriendo en %URL%. Abriendo navegador...
    start "" "%URL%"
    exit /b 0
)

if not exist "%PYTHON_APP%" (
    echo No se encontro el entorno venv_equipo_nuevo.
    echo Revisa la ruta de PYTHON_APP en este archivo.
    pause
    exit /b 1
)

echo Iniciando Observatorio Territorial de Madrid en %URL% ...
"%PYTHON_APP%" -m streamlit run app.py --server.address localhost --server.port %PORT%
if errorlevel 1 pause
