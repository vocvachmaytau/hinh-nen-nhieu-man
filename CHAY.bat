@echo off
cd /d "%~dp0"
title Hinh Nen Nhieu Man
set "PYW=%~dp0python\pythonw.exe"
if exist "%PYW%" goto run

echo ==============================================
echo   Lan dau chay: dang tai Python portable (~11MB)
echo   Chi can 1 lan, lan sau mo la chay luon.
echo ==============================================
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; [Net.ServicePointManager]::SecurityProtocol='Tls12'; Invoke-WebRequest 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip' -OutFile 'py.zip' -UseBasicParsing; Expand-Archive 'py.zip' -DestinationPath 'python' -Force; Remove-Item 'py.zip'"
if not exist "%PYW%" (
  echo.
  echo Tai Python that bai. Kiem tra mang Internet roi bam CHAY.bat lai.
  pause
  exit /b 1
)

:run
start "" "%PYW%" "%~dp0app\main.py"
exit /b 0
