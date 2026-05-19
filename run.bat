@echo off
cd /d "%~dp0"
if not exist "venv\Scripts\activate.bat" (
    echo [오류] 가상환경이 설치되지 않았습니다.
    pause
    exit /b
)

echo Stat-Insight 통계분석 에이전트를 시작합니다...
call venv\Scripts\activate.bat
streamlit run app.py
pause
