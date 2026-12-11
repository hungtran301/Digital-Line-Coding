@echo off
setlocal EnableExtensions
chcp 65001 >nul 2>&1

set "SCRIPT_DIR=%~dp0"
pushd "%SCRIPT_DIR%" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Failed to switch to project directory: "%SCRIPT_DIR%"
    exit /b 1
)

set "VENV_PY=%CD%\.venv\Scripts\python.exe"

if not exist "%VENV_PY%" (
    echo [ERROR] Local virtual environment not found: "%VENV_PY%"
    echo         Please run "setup.bat" first to install dependencies.
    popd
    exit /b 1
)

"%VENV_PY%" -c "import linecoding, streamlit" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Application dependencies are not properly installed in ".venv".
    echo         Please run "setup.bat" to complete installation.
    popd
    exit /b 1
)

echo ============================================================================
echo Starting Digital Line Coding ^& Signal Visualizer v1.0.0
echo Local URL: http://127.0.0.1:8501
echo Press Ctrl+C in this window to stop the server.
echo ============================================================================

"%VENV_PY%" -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
set "APP_EXIT=%ERRORLEVEL%"

if not "%APP_EXIT%"=="0" (
    echo [ERROR] Application exited with code %APP_EXIT%.
    echo         If port 8501 is already occupied by another process, stop that process
    echo         or run Streamlit manually on another port, e.g.:
    echo         ".venv\Scripts\python.exe" -m streamlit run app.py --server.address 127.0.0.1 --server.port 8502
)

popd
exit /b %APP_EXIT%
