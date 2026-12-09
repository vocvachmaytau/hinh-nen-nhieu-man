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
rem Tao loi tat co icon (file .bat khong gan icon duoc) o thu muc app va ngoai Desktop
set "LNK=%~dp0Hinh Nen Nhieu Man.lnk"
set "APPDIR=%~dp0app"
if not exist "%LNK%" powershell -NoProfile -ExecutionPolicy Bypass -Command "$w=New-Object -ComObject WScript.Shell; $d=[Environment]::GetFolderPath('Desktop'); foreach($p in @($env:LNK, (Join-Path $d 'Hinh Nen Nhieu Man.lnk'))){ $s=$w.CreateShortcut($p); $s.TargetPath=$env:PYW; $s.Arguments=[char]34+(Join-Path $env:APPDIR 'main.py')+[char]34; $s.WorkingDirectory=$env:APPDIR; $s.IconLocation=(Join-Path $env:APPDIR 'ui\icon.ico')+',0'; $s.Description='Hinh Nen Nhieu Man'; $s.Save() }"
start "" "%PYW%" "%~dp0app\main.py"
exit /b 0
