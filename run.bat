@echo off
chcp 65001 > nul
title Адвокат Хелпер - Запуск
echo ========================================
echo   Адвокат Хелпер для GTA 5 RP
echo   Версия 1.0
echo ========================================
echo.
echo Запуск программы...
echo.

python main.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ========================================
    echo   ОШИБКА!
    echo ========================================
    echo.
    echo Возможные причины:
    echo 1. Python не установлен
    echo 2. Не установлены зависимости
    echo.
    echo Решение:
    echo 1. Установите Python с python.org
    echo 2. Выполните: pip install -r requirements.txt
    echo.
    pause
)
