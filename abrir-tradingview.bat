@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo.
echo  ============================================
echo   TradingView + OpenCode
echo  ============================================
echo.
echo  Detectando o servidor do OpenCode...
node oc-detect.js
if errorlevel 1 (
  echo.
  echo  Nao foi possivel falar com o OpenCode.
  echo  Abra o OpenCode Desktop e rode este atalho de novo.
  echo.
  pause
  exit /b 1
)

echo.
echo  Servindo esta pasta em: http://localhost:8000
echo  Pagina: http://localhost:8000/tradingview.html
echo.
echo  Deixe esta janela aberta enquanto usa a pagina.
echo  Feche esta janela para parar o servidor.
echo.

start "" http://localhost:8000/tradingview.html
python -m http.server 8000
pause
