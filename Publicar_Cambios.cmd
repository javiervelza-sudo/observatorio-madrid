@echo off
setlocal
cd /d "%~dp0"

set "GIT_EXE=C:\Program Files\Git\cmd\git.exe"
if not exist "%GIT_EXE%" set "GIT_EXE=git"

echo ==================================================
echo   Publicando Observatorio de Madrid en GitHub
echo ==================================================
echo.

"%GIT_EXE%" add -A
"%GIT_EXE%" diff --cached --quiet
if not %errorlevel%==0 (
    for /f "tokens=1-3 delims=/ " %%a in ("%date%") do set "FECHA=%%a-%%b-%%c"
    "%GIT_EXE%" commit -m "Actualizacion Observatorio %FECHA% %time:~0,5%"
    if errorlevel 1 (
        echo Error al crear el commit.
        pause
        exit /b 1
    )
) else (
    echo Sin cambios locales nuevos. Verificando subida pendiente a GitHub...
)

echo.
echo Subiendo a GitHub (si aparece la ventana de GitHub, haz clic en "Sign in with your browser")...
"%GIT_EXE%" push -u origin main
if errorlevel 1 (
    echo.
    echo No se pudo subir automaticamente. Intenta de nuevo o verifica tu sesion de GitHub.
    pause
    exit /b 1
)

echo.
echo ==================================================
echo   Listo! Tu proyecto ya esta en GitHub.
echo   Streamlit Cloud actualizara la web de Hugo en ~30s.
echo ==================================================
echo.
pause
