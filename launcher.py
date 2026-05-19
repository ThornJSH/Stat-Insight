import subprocess
import os
import sys
import ctypes

def main():
    # 실행 파일이 위치한 디렉토리 기준
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 포터블 파이썬 인터프리터 경로
    python_path = os.path.join(base_dir, 'python_env', 'python.exe')
    app_path = os.path.join(base_dir, 'app.py')
    
    if not os.path.exists(python_path):
        # 환경이 없으면 에러 메시지 팝업
        ctypes.windll.user32.MessageBoxW(0, 
            f"Portable Python 환경을 찾을 수 없습니다.\n경로: {python_path}\nmake_dist.bat 스크립트가 정상 완료되었는지 확인하세요.", 
            "Stat-Insight 실행 오류", 16)
        return

    cmd = [
        python_path,
        '-m', 'streamlit', 'run',
        app_path,
        '--browser.gatherUsageStats', 'False',
        '--server.headless', 'False'
    ]
    
    # 윈도우에서 검은색 터미널 창을 숨기기 위한 플래그
    creationflags = 0
    if os.name == 'nt':
        creationflags = subprocess.CREATE_NO_WINDOW
        
    try:
        # 백그라운드로 프로세스 실행 (창 숨김)
        subprocess.Popen(cmd, cwd=base_dir, creationflags=creationflags)
    except Exception as e:
        ctypes.windll.user32.MessageBoxW(0, f"실행 중 오류가 발생했습니다: {str(e)}", "Stat-Insight 실행 오류", 16)

if __name__ == "__main__":
    main()
