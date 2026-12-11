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
    echo         Please run "setup.bat" first before running tests.
    popd
    exit /b 1
)

set "OVERALL_EXIT=0"

echo ============================================================================
echo Digital Line Coding ^& Signal Visualizer v1.0.0 - Quality Gates
echo Project directory: "%CD%"
echo ============================================================================

echo [1/4] Running pytest...
"%VENV_PY%" -m pytest -q
if errorlevel 1 (
    echo [FAIL] pytest failed.
    set "OVERALL_EXIT=1"
)

echo [2/4] Running ruff check...
"%VENV_PY%" -m ruff check .
if errorlevel 1 (
    echo [FAIL] ruff check failed.
    set "OVERALL_EXIT=1"
)

echo [3/4] Running ruff format --check...
"%VENV_PY%" -m ruff format --check .
if errorlevel 1 (
    echo [FAIL] ruff format --check failed.
    set "OVERALL_EXIT=1"
)

echo [4/4] Running pip check...
"%VENV_PY%" -m pip check
if errorlevel 1 (
    echo [FAIL] pip check failed.
    set "OVERALL_EXIT=1"
)

echo ============================================================================
if "%OVERALL_EXIT%"=="0" (
    echo [PASS] All four quality gates passed!
) else (
    echo [FAIL] One or more quality gates failed. See output above.
)
echo ============================================================================

popd
exit /b %OVERALL_EXIT%
