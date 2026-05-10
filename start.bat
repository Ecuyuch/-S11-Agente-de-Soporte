@echo off
echo ========================================
echo   Iniciando Agente de Soporte Web RAG
echo ========================================
echo.

cd /d "%~dp0"
call venv\Scripts\activate.bat

echo [1/2] Reconstruyendo base de conocimiento...
cd backend
python -m app.ingest
if %errorlevel% neq 0 (
    echo ERROR: No se pudo construir la base vectorial.
    pause
    exit /b 1
)
echo Base de conocimiento actualizada correctamente.
echo.

echo [2/2] Iniciando servidor...
echo Abre http://127.0.0.1:8000/static/index.html en tu navegador
echo Presiona Ctrl+C para detener el servidor
echo.
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
pause
