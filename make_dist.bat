@echo off
set DIST_FOLDER=StatAgent_v1.1

echo [1] Initializing distribution folder...
if not exist %DIST_FOLDER% mkdir %DIST_FOLDER%
if not exist %DIST_FOLDER%\src mkdir %DIST_FOLDER%\src
if not exist %DIST_FOLDER%\data\sessions mkdir %DIST_FOLDER%\data\sessions

if not exist %DIST_FOLDER%\python_env (
    echo [3] Setting up NEW Portable Python - Embeddable environment...
    mkdir %DIST_FOLDER%\python_env
    
    echo Downloading Python 3.12 Embeddable package...
    curl -L https://www.python.org/ftp/python/3.12.9/python-3.12.9-embed-amd64.zip -o python_embed.zip
    
    echo Extracting Python...
    tar -xf python_embed.zip -C %DIST_FOLDER%\python_env
    del python_embed.zip

    echo Configuring python312._pth for site-packages...
    echo python312.zip > %DIST_FOLDER%\python_env\python312._pth
    echo . >> %DIST_FOLDER%\python_env\python312._pth
    echo Lib\site-packages >> %DIST_FOLDER%\python_env\python312._pth
    echo import site >> %DIST_FOLDER%\python_env\python312._pth

    echo Installing pip...
    curl -L https://bootstrap.pypa.io/get-pip.py -o %DIST_FOLDER%\python_env\get-pip.py
    %DIST_FOLDER%\python_env\python.exe %DIST_FOLDER%\python_env\get-pip.py --no-warn-script-location
    del %DIST_FOLDER%\python_env\get-pip.py

    echo Installing required packages...
    %DIST_FOLDER%\python_env\python.exe -m pip install pandas numpy pingouin plotly scipy semopy stepmix factor_analyzer linearmodels lifelines networkx google-genai streamlit --no-warn-script-location
) else (
    echo [3] Portable Python environment already exists. Skipping full install...
    echo - If you need to update libraries, delete %DIST_FOLDER%\python_env and run again
)

echo [2] Copying/Updating source codes...
copy /Y app.py %DIST_FOLDER%\
copy /Y USER_GUIDE.md %DIST_FOLDER%\
copy /Y test_data.csv %DIST_FOLDER%\
xcopy /E /I /Y src %DIST_FOLDER%\src

echo [4] Creating launcher...
echo @echo off > %DIST_FOLDER%\Start_StatAgent.bat
echo cd /d "%%~dp0" >> %DIST_FOLDER%\Start_StatAgent.bat
echo echo StatAgent AI is starting... >> %DIST_FOLDER%\Start_StatAgent.bat
echo .\python_env\python.exe -m streamlit run app.py --browser.gatherUsageStats False >> %DIST_FOLDER%\Start_StatAgent.bat
copy /Y dist\Stat-Insight.exe %DIST_FOLDER%\

echo --------------------------------------------------
echo Done! [ %DIST_FOLDER% ] folder is ready.
echo Please ZIP this folder and distribute it.
pause
