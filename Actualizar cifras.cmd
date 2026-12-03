@echo off
chcp 65001 >nul
title Actualizar cifras - Foco PDD
rem Doble clic: enciende el ejecutor de GitHub en este PC (si no está encendido)
rem y lanza la búsqueda de cortes nuevos en la SDP.

set "EJECUTOR=C:\actions-runner"
set "REPO=adrianfelipe812/eficiencia-riesgo-pdd-bogota"
set "PATH=C:\Program Files\Git\bin;%PATH%"

if not exist "%EJECUTOR%\run.cmd" (
  echo No se encontró el ejecutor en %EJECUTOR%.
  echo Revise docs\ACTUALIZACION_AUTOMATICA.md para instalarlo.
  pause
  exit /b 1
)

tasklist /FI "IMAGENAME eq Runner.Listener.exe" | find /I "Runner.Listener.exe" >nul
if errorlevel 1 (
  echo Encendiendo el ejecutor en una ventana aparte. No la cierre mientras quiera actualizaciones.
  start "Ejecutor GitHub - no cerrar" /D "%EJECUTOR%" cmd /k "set PATH=C:\Program Files\Git\bin;%%PATH%% && run.cmd"
  timeout /t 15 /nobreak >nul
) else (
  echo El ejecutor ya está encendido.
)

where gh >nul 2>nul
if errorlevel 1 (
  echo.
  echo No está instalado GitHub CLI: abra el botón «Actualizar cifras» del README y pulse Run workflow.
  start "" "https://github.com/%REPO%/actions/workflows/actualizar_sdp.yml"
  pause
  exit /b 0
)

echo Lanzando la búsqueda en la SDP...
gh workflow run actualizar_sdp.yml -R %REPO%
if errorlevel 1 (
  echo No se pudo lanzar. Use el botón «Actualizar cifras» del README.
) else (
  echo Listo. Si hay un corte nuevo, en unos minutos aparecerá un pull request para revisar.
)
start "" "https://github.com/%REPO%/actions/workflows/actualizar_sdp.yml"
timeout /t 10
