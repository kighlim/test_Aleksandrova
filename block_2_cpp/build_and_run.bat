@echo off
rem Сборка и запуск всех лабораторных работ Блока 2 (Visual Studio C++ / MSVC x64).
rem Запускать из папки block_2_cpp: build_and_run.bat
setlocal
cd /d "%~dp0"
set VCVARS=C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat
if not exist "%VCVARS%" (
  echo Не найден vcvars64.bat. Измените путь в переменной VCVARS.
  exit /b 1
)
call "%VCVARS%" >nul
for %%L in (lab2 lab3 lab4 lab5 lab6) do (
  echo =====================================================
  echo Сборка %%L...
  cl /nologo /EHsc /std:c++17 /utf-8 /Fe:%%L.exe /Fo:%%L.obj %%L\main.cpp || exit /b 1
  echo Запуск %%L...
  .\%%L.exe || exit /b 1
)
echo.
echo Все лабораторные собраны и тесты пройдены.
endlocal
