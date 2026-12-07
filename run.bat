@echo off
setlocal

where python >nul 2>nul
if %errorlevel%==0 (
    set "PY=python"
) else (
    where py >nul 2>nul
    if %errorlevel%==0 (
        set "PY=py"
    ) else (
        echo Python bulunamadi.
        echo https://www.python.org/downloads/ adresinden Python'i kurun.
        echo Kurulum ekraninda "Add python.exe to PATH" kutusunu mutlaka isaretleyin.
        pause
        exit /b 1
    )
)

echo Gerekli paketler kuruluyor (ilk calistirmada biraz surebilir)...
%PY% -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Paket kurulumu basarisiz oldu.
    pause
    exit /b 1
)

%PY% main.py
pause
