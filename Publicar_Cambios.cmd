@echo off
setlocal
cd /d "%~dp0"

set "GIT_EXE=C:\Program Files\Git\cmd\git.exe"
if not exist "%GIT_EXE%" set "GIT_EXE=git"

echo ==================================================
echo   Publicando cambios del Observatorio de Madrid
echo ==================================================
echo.

"%GIT_EXE%" add -A
"%GIT_EXE%" diff --cached --quiet
if %errorlevel%==0 (
    echo No hay cambios nuevos para publicar.
    echo.
    pause
    exit /b 0
)

for /f "tokens=1-3 delims=/ " %%a in ("%date%") do set "FECHA=%%a-%%b-%%c"
"%GIT_EXE%" commit -m "Actualizacion Observatorio %FECHA% %time:~0,5%"
if errorlevel 1 (
    echo Error al crear el commit.
    pause
    exit /b 1
)

echo Subiendo cambios a GitHub...
"%GIT_EXE%" push origin main
if errorlevel 1 (
    echo.
    echo No se pudo subir automaticamente. Verifica tu sesion de GitHub en la ventana emergente.
    pause
    exit /b 1
)

echo.
echo Listo! Cambios publicados en GitHub.
echo En ~30 segundos se actualizara la web de Hugo en Streamlit Cloud.
echo.
pause
