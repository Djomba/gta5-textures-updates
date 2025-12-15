@echo off
chcp 65001 > nul
title Адвокат Хелпер - Установка
echo ========================================
echo   Адвокат Хелпер - Установка
echo   Версия 1.0
echo ========================================
echo.
echo Проверка Python...
python --version
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ОШИБКА: Python не найден!
    echo.
    echo Пожалуйста, установите Python с https://python.org/downloads/
    echo Не забудьте отметить галочку "Add Python to PATH"!
    echo.
    pause
    exit /b 1
)

echo.
echo Python найден!
echo.
echo Установка зависимостей...
echo.

python -m pip install --upgrade pip
pip install -r requirements.txt

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ========================================
    echo   УСТАНОВКА ЗАВЕРШЕНА!
    echo ========================================
    echo.
    echo Теперь вы можете запустить:
    echo - run.bat - Основное приложение
    echo - run_admin.bat - Админ-панель
    echo.
) else (
    echo.
    echo ========================================
    echo   ОШИБКА УСТАНОВКИ!
    echo ========================================
    echo.
    echo Попробуйте выполнить вручную:
    echo pip install PyQt5
    echo.
)

pause
