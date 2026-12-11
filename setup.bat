@echo off
setlocal EnableExtensions
chcp 65001 >nul 2>&1

set "SCRIPT_DIR=%~dp0"
pushd "%SCRIPT_DIR%" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Failed to switch to project directory: "%SCRIPT_DIR%"
    exit /b 1
)

echo ============================================================================
echo Digital Line Coding ^& Signal Visualizer v1.0.0 - Windows Setup
echo Project directory: "%CD%"
echo ============================================================================

set "VENV_DIR=%CD%\.venv"
set "VENV_PY=%VENV_DIR%\Scripts\python.exe"
set "PY312_CMD="

rem --- 1. Detect Python 3.12 ---
where py >nul 2>&1
if errorlevel 1 goto :check_python312
py -3.12 -c "import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 12) else 1)" >nul 2>&1
if not errorlevel 1 (
    set "PY312_CMD=py -3.12"
    goto :py_found
)

:check_python312
where python3.12 >nul 2>&1
if errorlevel 1 goto :check_python
python3.12 -c "import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 12) else 1)" >nul 2>&1
if not errorlevel 1 (
    set "PY312_CMD=python3.12"
    goto :py_found
)

:check_python
where python >nul 2>&1
if errorlevel 1 goto :py_missing
python -c "import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 12) else 1)" >nul 2>&1
if not errorlevel 1 (
    set "PY312_CMD=python"
    goto :py_found
)

:py_missing
echo [ERROR] Python 3.12 was not found on this machine.
echo         Please install Python 3.12 from https://www.python.org/downloads/
echo         Enable the Python Launcher "py" or add Python 3.12 to PATH,
echo         then re-run setup.bat.
popd
exit /b 1

:py_found
echo [1/6] Detected Python 3.12 command: %PY312_CMD%
%PY312_CMD% --version

rem --- 2. Verify existing .venv or create a new project-local .venv ---
if not exist "%VENV_DIR%" goto :create_venv

echo [2/6] Existing .venv detected. Verifying environment before reuse...
if not exist "%VENV_PY%" (
    echo [ERROR] Existing .venv is incomplete: missing "%VENV_PY%".
    echo         Setup will NOT silently delete ".venv".
    echo         Please inspect or remove ".venv" manually, then re-run setup.bat.
    popd
    exit /b 1
)

"%VENV_PY%" -c "import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 12) else 1)" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Existing .venv does not use Python 3.12 or cannot be executed.
    echo         Setup will NOT silently delete ".venv".
    echo         Please inspect or remove ".venv" manually, then re-run setup.bat.
    popd
    exit /b 1
)

"%VENV_PY%" -m pip --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Existing .venv is missing a working pip module.
    echo         Setup will NOT silently delete ".venv".
    echo         Please inspect or remove ".venv" manually, then re-run setup.bat.
    popd
    exit /b 1
)

echo       Existing Python 3.12 virtual environment verified.
goto :install_deps

:create_venv
echo [2/6] Creating project-local Python 3.12 virtual environment in ".venv"...
%PY312_CMD% -m venv "%VENV_DIR%"
if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment in "%VENV_DIR%".
    popd
    exit /b 1
)

:install_deps
rem --- 3. Install locked dependencies ---
if not exist "%CD%\requirements-lock.txt" (
    echo [ERROR] Missing "requirements-lock.txt" in "%CD%".
    popd
    exit /b 1
)

echo [3/6] Installing locked dependencies from requirements-lock.txt...
"%VENV_PY%" -m pip install -r "requirements-lock.txt"
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies from requirements-lock.txt.
    echo         Initial installation may require an active internet connection.
    popd
    exit /b 1
)

rem --- 4. Install local project without altering locked dependencies ---
echo [4/6] Installing local package line-coding-visualizer with --no-deps...
"%VENV_PY%" -m pip install --no-deps -e .
if errorlevel 1 (
    echo [ERROR] Failed to install local project package.
    popd
    exit /b 1
)

rem --- 5. Run pip check ---
echo [5/6] Checking dependency consistency via pip check...
"%VENV_PY%" -m pip check
if errorlevel 1 (
    echo [ERROR] pip check reported broken or incompatible dependencies.
    popd
    exit /b 1
)

rem --- 6. Verify package imports and packaged 8B6T codebook ---
echo [6/6] Verifying package imports and packaged 8B6T codebook...
"%VENV_PY%" -c "import linecoding, numpy, matplotlib, pandas, streamlit; cb = linecoding.load_8b6t_codebook(); assert cb.shape == (256, 6), cb.shape; print('Verified linecoding', linecoding.__version__, '| 8B6T codebook:', cb.shape)"
if errorlevel 1 (
    echo [ERROR] Package import or 8B6T codebook verification failed.
    popd
    exit /b 1
)

echo ============================================================================
echo [SUCCESS] Setup completed successfully!
echo           Run "run.bat" to launch the dashboard at http://127.0.0.1:8501
echo           Run "test.bat" to execute all automated quality gates.
echo ============================================================================
popd
exit /b 0
