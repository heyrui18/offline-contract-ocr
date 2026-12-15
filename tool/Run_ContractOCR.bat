@echo off
setlocal
title Contract OCR (offline)

REM ===================================================================
REM  Contract OCR - scanned PDF contracts to searchable Word (.docx)
REM  Runs fully offline with MinerU. Double-click to run.
REM
REM  1. Put scanned PDFs in the "input" folder.
REM  2. Double-click this file.
REM  3. Word files appear in the "output" folder.
REM
REM  Contracts already processed are skipped. To redo one, delete its
REM  .zip and .docx from "output" and run again.
REM ===================================================================

REM ---- Settings -----------------------------------------------------
REM  Quality tier: advanced (best for poor scans and handwriting, slower)
REM                standard (faster)
set "TIER=advanced"
REM -------------------------------------------------------------------

set "BASE=%~dp0"
set "IN=%BASE%input"
set "OUT=%BASE%output"
set "MINERU=%BASE%.venv\Scripts\mineru-kit.exe"
set "PY=%BASE%.venv\Scripts\python.exe"

REM ---- Offline / privacy settings (do not remove) -------------------
set "MINERU_MODEL_SOURCE=local"
set "HF_HUB_OFFLINE=1"
set "HF_HUB_DISABLE_TELEMETRY=1"
set "MINERU_TELEMETRY_DISABLED=1"

REM ---- Checks -------------------------------------------------------
if not exist "%MINERU%" (
    echo [ERROR] MinerU not found at "%MINERU%".
    echo         This file must sit in the ContractOCR folder next to .venv.
    goto :end
)
if not exist "%BASE%to_docx.py" (
    echo [ERROR] to_docx.py not found in "%BASE%".
    goto :end
)
if not exist "%IN%" mkdir "%IN%"
if not exist "%OUT%" mkdir "%OUT%"
if not exist "%IN%\*.pdf" (
    echo No PDF files found in "%IN%".
    goto :end
)

echo.
echo Contract OCR - offline mode, tier: %TIER%
echo Input : %IN%
echo Output: %OUT%
echo.

set /a DONE=0
set /a SKIPPED=0
set /a FAILED=0

REM ---- Step 1: OCR each new PDF -------------------------------------
for %%F in ("%IN%\*.pdf") do call :process "%%~fF"

echo.
echo OCR finished: %DONE% processed, %SKIPPED% already done, %FAILED% failed.
echo.

REM ---- Step 2: convert results to Word ------------------------------
echo Converting to Word...
"%PY%" "%BASE%to_docx.py" "%OUT%"

REM ---- Step 3: remove any temporary contract copies left by a crash -
for /d %%D in ("%TEMP%\docvortex-render-*") do rd /s /q "%%D" 2>nul

echo.
echo All done. Word files are in: %OUT%
if %FAILED% GTR 0 echo [WARNING] %FAILED% file(s) failed - see messages above.

:end
echo.
pause
endlocal
exit /b


REM ===================================================================
:process
REM  %1 = full path of one PDF
if exist "%OUT%\%~n1.zip" (
    echo [SKIP] %~nx1 - already processed
    set /a SKIPPED+=1
    exit /b
)
echo [OCR ] %~nx1
"%MINERU%" parse "%~1" -o "%OUT%\%~n1.zip" --tier %TIER% --ocr-mode ocr -f zip
if errorlevel 1 (
    echo [FAIL] %~nx1
    if exist "%OUT%\%~n1.zip" del "%OUT%\%~n1.zip" 2>nul
    set /a FAILED+=1
) else (
    set /a DONE+=1
)
exit /b
