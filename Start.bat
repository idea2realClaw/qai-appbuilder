@echo off
title QAI Appbuilder
REM ============================================================
REM  QAI AppBuilder 启动菜单
REM  调用官方 qaimodelbuilder 启动器
REM ============================================================
setlocal
cd /d "%~dp0"

echo ============================================================
echo           QAI AppBuilder 启动菜单
echo ============================================================
echo   1. 启动 QAIModelBuilder 服务（Web，端口 4099，浏览器自动打开）
echo   2. 打开环境控制台（Console，可手动运行 qai 命令）
echo   3. 退出
echo ============================================================
set /p CHOICE=请选择 [1-3]：

if "%CHOICE%"=="1" (
    call "tools\qaimodelbuilder\Start.bat"
    goto end
)
if "%CHOICE%"=="2" (
    call "tools\qaimodelbuilder\Console.bat"
    goto end
)
if "%CHOICE%"=="3" goto end

echo 无效选择，请重新运行。
pause
exit /b 1

:end
pause
