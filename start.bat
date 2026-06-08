@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   CodingNote - 技术笔记网站
echo ========================================
echo.
echo [1/2] 启动后端服务...
cd /d D:\my\CodingNoteWeb\backend
set PYTHONIOENCODING=utf-8
start "CodingNote Backend" "C:\Users\1093\.workbuddy\binaries\python\envs\default\Scripts\python" app.py
echo 后端服务已启动 ^(http://localhost:5000^)
echo.
echo 请在浏览器中访问: http://localhost:5000
echo.
echo 按任意键退出...
pause >nul
taskkill /f /fi "WINDOWTITLE eq CodingNote Backend" >nul 2>&1
