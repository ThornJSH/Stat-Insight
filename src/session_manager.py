"""
세션 상태 영속화 관리자
- 분석 진행 상황을 data/sessions/ 폴더에 자동 저장
- 이전 세션을 불러와 이어서 작업 가능
"""
import os
import json
import pandas as pd
import streamlit as st
from datetime import datetime

SESSIONS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "sessions")


def _ensure_dir(path):
    """디렉토리가 없으면 생성"""
    os.makedirs(path, exist_ok=True)


def _get_session_dir(session_name):
    """세션 저장 디렉토리 경로 반환"""
    safe_name = session_name.replace(" ", "_").replace(".", "_")
    path = os.path.join(SESSIONS_DIR, safe_name)
    _ensure_dir(path)
    return path


def save_session(session_name=None):
    """현재 세션 상태를 파일로 저장
    
    저장 구조:
        data/sessions/{session_name}/
        ├── meta.json          # 메타 정보 (단계, 파일명, 저장시각)
        ├── data.csv           # 원본+가공 데이터
        ├── diagnosis.json     # 진단 결과 (column_info 제외)
        ├── diagnosis_cols.csv # 진단 - 변수별 정보
        ├── var_classes.json   # 변수 분류
        ├── screening.csv      # 스크리닝 결과
        ├── scale_suggestions.json  # 척도 제안
        └── report_data.json   # 보고서 데이터
    """
    if st.session_state.data is None:
        return False, "저장할 데이터가 없습니다. 먼저 데이터를 로드해 주세요."
    
    if session_name is None:
        # 파일명 기반 자동 세션명
        base = st.session_state.get('filename', 'unnamed')
        session_name = os.path.splitext(base)[0]
    
    session_dir = _get_session_dir(session_name)
    
    try:
        # 1) 메타 정보
        meta = {
            'filename': st.session_state.get('filename'),
            'step': st.session_state.get('step', 'upload'),
            'saved_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'n_rows': len(st.session_state.data),
            'n_cols': len(st.session_state.data.columns),
        }
        with open(os.path.join(session_dir, 'meta.json'), 'w', encoding='utf-8') as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
        
        # 2) 데이터 (원본 + 파생 변수 포함)
        st.session_state.data.to_csv(
            os.path.join(session_dir, 'data.csv'), index=False, encoding='utf-8-sig'
        )
        
        # 3) 진단 결과
        diag = st.session_state.get('diagnosis')
        if diag is not None:
            diag_meta = {k: v for k, v in diag.items() if k != 'column_info'}
            with open(os.path.join(session_dir, 'diagnosis.json'), 'w', encoding='utf-8') as f:
                json.dump(diag_meta, f, ensure_ascii=False, indent=2)
            if 'column_info' in diag and diag['column_info'] is not None:
                diag['column_info'].to_csv(
                    os.path.join(session_dir, 'diagnosis_cols.csv'), index=False, encoding='utf-8-sig'
                )
        
        # 4) 변수 분류
        var_classes = st.session_state.get('var_classes')
        if var_classes is not None:
            with open(os.path.join(session_dir, 'var_classes.json'), 'w', encoding='utf-8') as f:
                json.dump(var_classes, f, ensure_ascii=False, indent=2)
        
        # 5) 스크리닝 결과
        screening = st.session_state.get('screening_results')
        if screening is not None and not screening.empty:
            screening.to_csv(
                os.path.join(session_dir, 'screening.csv'), index=False, encoding='utf-8-sig'
            )
        
        # 6) 척도 제안
        scale_sug = st.session_state.get('scale_suggestions')
        if scale_sug is not None:
            with open(os.path.join(session_dir, 'scale_suggestions.json'), 'w', encoding='utf-8') as f:
                json.dump(scale_sug, f, ensure_ascii=False, indent=2)
        
        # 7) 보고서 데이터
        report_data = st.session_state.get('report_data')
        if report_data:
            with open(os.path.join(session_dir, 'report_data.json'), 'w', encoding='utf-8') as f:
                json.dump(report_data, f, ensure_ascii=False, indent=2)
        
        return True, session_name
        
    except Exception as e:
        return False, f"저장 오류: {str(e)}"


def load_session(session_name):
    """저장된 세션을 불러와 session_state에 복원"""
    session_dir = _get_session_dir(session_name)
    
    try:
        # 1) 메타 정보
        meta_path = os.path.join(session_dir, 'meta.json')
        if not os.path.exists(meta_path):
            return False, "세션 메타 정보를 찾을 수 없습니다."
        
        with open(meta_path, 'r', encoding='utf-8') as f:
            meta = json.load(f)
        
        # 2) 데이터
        data_path = os.path.join(session_dir, 'data.csv')
        if not os.path.exists(data_path):
            return False, "데이터 파일을 찾을 수 없습니다."
        
        st.session_state.data = pd.read_csv(data_path, encoding='utf-8-sig')
        st.session_state.filename = meta.get('filename')
        st.session_state.step = meta.get('step', 'upload')
        
        # 3) 진단 결과
        diag_path = os.path.join(session_dir, 'diagnosis.json')
        diag_cols_path = os.path.join(session_dir, 'diagnosis_cols.csv')
        if os.path.exists(diag_path):
            with open(diag_path, 'r', encoding='utf-8') as f:
                diag = json.load(f)
            if os.path.exists(diag_cols_path):
                diag['column_info'] = pd.read_csv(diag_cols_path, encoding='utf-8-sig')
            st.session_state.diagnosis = diag
        
        # 4) 변수 분류
        vc_path = os.path.join(session_dir, 'var_classes.json')
        if os.path.exists(vc_path):
            with open(vc_path, 'r', encoding='utf-8') as f:
                st.session_state.var_classes = json.load(f)
        
        # 5) 스크리닝 결과
        scr_path = os.path.join(session_dir, 'screening.csv')
        if os.path.exists(scr_path):
            st.session_state.screening_results = pd.read_csv(scr_path, encoding='utf-8-sig')
            st.session_state.re_screen = False
        
        # 6) 척도 제안
        scale_path = os.path.join(session_dir, 'scale_suggestions.json')
        if os.path.exists(scale_path):
            with open(scale_path, 'r', encoding='utf-8') as f:
                st.session_state.scale_suggestions = json.load(f)
        
        # 7) 보고서 데이터
        report_path = os.path.join(session_dir, 'report_data.json')
        if os.path.exists(report_path):
            with open(report_path, 'r', encoding='utf-8') as f:
                st.session_state.report_data = json.load(f)
        
        return True, meta.get('saved_at', '알 수 없음')
        
    except Exception as e:
        return False, f"불러오기 오류: {str(e)}"


def list_sessions():
    """저장된 세션 목록 반환 (최신순)"""
    _ensure_dir(SESSIONS_DIR)
    sessions = []
    
    for name in os.listdir(SESSIONS_DIR):
        meta_path = os.path.join(SESSIONS_DIR, name, 'meta.json')
        if os.path.exists(meta_path):
            try:
                with open(meta_path, 'r', encoding='utf-8') as f:
                    meta = json.load(f)
                sessions.append({
                    'name': name,
                    'filename': meta.get('filename', '알 수 없음'),
                    'step': meta.get('step', '-'),
                    'saved_at': meta.get('saved_at', '-'),
                    'n_rows': meta.get('n_rows', 0),
                    'n_cols': meta.get('n_cols', 0),
                })
            except:
                pass
    
    # 최신순 정렬
    sessions.sort(key=lambda x: x['saved_at'], reverse=True)
    return sessions


def delete_session(session_name):
    """세션 삭제"""
    import shutil
    session_dir = _get_session_dir(session_name)
    if os.path.exists(session_dir):
        shutil.rmtree(session_dir)
        return True
    return False
