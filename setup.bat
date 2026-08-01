@echo off
REM ============================================================
REM  QAI AppBuilder 一键环境安装
REM  调用官方 qaimodelbuilder 安装器（适配 Windows on Snapdragon ARM64）
REM  用法：双击本文件即可
REM ============================================================
setlocal
cd /d "%~dp0"

echo ============================================================
echo           QAI AppBuilder 环境安装
echo ============================================================
echo 即将运行官方安装器：tools\qaimodelbuilder\Setup.bat
echo 首次安装需联网下载依赖，请耐心等待（可能十几分钟）
echo.

if not exist "tools\qaimodelbuilder\Setup.bat" (
    echo [错误] 未找到 tools\qaimodelbuilder\Setup.bat
    echo         请确认本脚本位于 qai-appbuilder 仓库根目录。
    pause
    exit /b 1
)

call "tools\qaimodelbuilder\Setup.bat"
pause
