import streamlit as st
import pandas as pd
import os
import sys

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "src")))

from src.ui.upload_step import render_upload_step
from src.ui.diagnosis_step import render_diagnosis_step
from src.ui.scaling_step import render_scaling_step
from src.ui.classification_step import render_classification_step
from src.ui.screening_step import render_screening_step
from src.ui.analysis_step import render_analysis_step
from src.ui.report_step import render_report_step
from src.session_manager import save_session, load_session, list_sessions, delete_session

st.set_page_config(page_title="Stat-Insight AI 통계분석", layout="wide", initial_sidebar_state="expanded")

# --- Premium Dashboard CSS ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* ===== 전역 스타일 ===== */
    .stApp {
        background-color: #F0F2F5;
        color: #1F2937;
        font-family: 'Inter', 'Pretendard', -apple-system, sans-serif;
    }
    header[data-testid="stHeader"] { background: transparent; }

    /* ===== 사이드바 ===== */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0F172A 0%, #1E293B 100%);
        border-right: none;
        box-shadow: 4px 0 24px rgba(0,0,0,0.15);
    }
    section[data-testid="stSidebar"] * {
        color: #CBD5E1 !important;
    }
    section[data-testid="stSidebar"] .stMarkdown h1 {
        color: #FFFFFF !important;
        font-weight: 800 !important;
    }
    section[data-testid="stSidebar"] .stMarkdown h1 span {
        color: #60A5FA !important;
    }
    section[data-testid="stSidebar"] hr {
        border-color: rgba(255,255,255,0.1) !important;
    }
    section[data-testid="stSidebar"] .stButton > button {
        background-color: transparent !important;
        border: none !important;
        color: #94A3B8 !important;
        text-align: left !important;
        padding: 0.65rem 1rem !important;
        border-radius: 0.75rem !important;
        font-size: 0.9rem !important;
        font-weight: 500 !important;
        transition: all 0.2s ease !important;
        margin-bottom: 2px !important;
    }
    section[data-testid="stSidebar"] .stButton > button:hover {
        background-color: rgba(96, 165, 250, 0.15) !important;
        color: #E2E8F0 !important;
    }
    section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #3B82F6 0%, #2563EB 100%) !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.35) !important;
    }
    section[data-testid="stSidebar"] .stTextInput > div > div {
        background-color: rgba(255,255,255,0.08) !important;
        border: 1px solid rgba(255,255,255,0.15) !important;
        border-radius: 0.6rem !important;
    }
    section[data-testid="stSidebar"] .stTextInput input {
        color: #E2E8F0 !important;
    }
    section[data-testid="stSidebar"] .stTextInput label {
        color: #94A3B8 !important;
        font-weight: 500 !important;
        font-size: 0.8rem !important;
    }

    /* ===== 메인 컨텐츠 ===== */
    .main .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 2rem !important;
        max-width: 1400px;
    }

    /* ===== 인사 배너 ===== */
    .greeting-banner {
        background: linear-gradient(135deg, #1E40AF 0%, #3B82F6 50%, #60A5FA 100%);
        color: white;
        padding: 1.5rem 2rem;
        border-radius: 1rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 8px 32px rgba(59, 130, 246, 0.25);
        position: relative;
        overflow: hidden;
    }
    .greeting-banner::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -10%;
        width: 300px;
        height: 300px;
        background: rgba(255,255,255,0.08);
        border-radius: 50%;
    }
    .greeting-banner h2 {
        margin: 0 0 0.25rem 0;
        font-size: 1.15rem;
        font-weight: 700;
        color: white !important;
    }
    .greeting-banner p {
        margin: 0;
        font-size: 0.85rem;
        color: rgba(255,255,255,0.85);
    }

    /* ===== 메트릭 카드 ===== */
    .metric-card {
        background: #FFFFFF;
        border-radius: 1rem;
        padding: 1.25rem 1.5rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06), 0 4px 12px rgba(0,0,0,0.04);
        border: 1px solid rgba(0,0,0,0.04);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
        position: relative;
        overflow: hidden;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 16px rgba(0,0,0,0.1);
    }
    .metric-card .card-accent {
        position: absolute;
        top: 0; left: 0;
        width: 4px; height: 100%;
        border-radius: 1rem 0 0 1rem;
    }
    .metric-card .card-icon {
        width: 42px; height: 42px;
        border-radius: 0.75rem;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.25rem;
        margin-bottom: 0.75rem;
    }
    .metric-title {
        font-size: 0.75rem;
        color: #64748B;
        text-transform: uppercase;
        font-weight: 600;
        letter-spacing: 0.04em;
        margin-bottom: 0.35rem;
    }
    .metric-value {
        font-size: 1.75rem;
        font-weight: 700;
        color: #0F172A;
        line-height: 1.2;
    }
    .metric-sub {
        font-size: 0.7rem;
        color: #94A3B8;
        font-weight: 500;
        margin-top: 0.15rem;
    }

    /* 악센트 색상별 */
    .accent-blue { background: #3B82F6; }
    .accent-green { background: #10B981; }
    .accent-orange { background: #F59E0B; }
    .accent-red { background: #EF4444; }
    .accent-purple { background: #8B5CF6; }
    .icon-blue { background: rgba(59,130,246,0.1); color: #3B82F6; }
    .icon-green { background: rgba(16,185,129,0.1); color: #10B981; }
    .icon-orange { background: rgba(245,158,11,0.1); color: #F59E0B; }
    .icon-red { background: rgba(239,68,68,0.1); color: #EF4444; }
    .icon-purple { background: rgba(139,92,246,0.1); color: #8B5CF6; }

    /* ===== 섹션 카드 ===== */
    .section-card {
        background: #FFFFFF;
        border-radius: 1rem;
        padding: 1.5rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06), 0 4px 12px rgba(0,0,0,0.04);
        border: 1px solid rgba(0,0,0,0.04);
        margin-bottom: 1rem;
    }
    .section-card h3 {
        font-size: 1rem;
        font-weight: 700;
        color: #0F172A;
        margin: 0 0 1rem 0;
    }

    /* ===== AI 박스 ===== */
    .ai-box {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
        color: #E2E8F0;
        padding: 1.5rem;
        border-radius: 1rem;
        box-shadow: 0 8px 24px rgba(15, 23, 42, 0.2);
        border: 1px solid rgba(255,255,255,0.06);
        line-height: 1.7;
        font-size: 0.92rem;
    }
    .ai-box strong, .ai-box b { color: #60A5FA; }

    /* ===== 빠른 작업 버튼 ===== */
    .quick-action {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 0.75rem;
        padding: 0.6rem 1rem;
        font-size: 0.85rem;
        font-weight: 500;
        color: #475569;
        cursor: pointer;
        transition: all 0.2s ease;
    }
    .quick-action:hover {
        background: #EFF6FF;
        border-color: #93C5FD;
        color: #2563EB;
    }

    /* ===== 상태 뱃지 ===== */
    .status-badge {
        display: inline-block;
        padding: 0.2rem 0.6rem;
        border-radius: 999px;
        font-size: 0.7rem;
        font-weight: 600;
    }
    .badge-success { background: #ECFDF5; color: #059669; }
    .badge-warning { background: #FFFBEB; color: #D97706; }
    .badge-danger { background: #FEF2F2; color: #DC2626; }
    .badge-info { background: #EFF6FF; color: #2563EB; }

    /* ===== 데이터 에디터/테이블 ===== */
    .stDataFrame, .stDataEditor {
        border-radius: 0.75rem !important;
        overflow: hidden;
    }

    /* ===== 버튼 스타일 (메인영역) ===== */
    .main .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #3B82F6 0%, #2563EB 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 0.75rem !important;
        font-weight: 600 !important;
        padding: 0.65rem 1.5rem !important;
        box-shadow: 0 4px 14px rgba(59, 130, 246, 0.3) !important;
        transition: all 0.2s ease !important;
    }
    .main .stButton > button[kind="primary"]:hover {
        box-shadow: 0 6px 20px rgba(59, 130, 246, 0.4) !important;
        transform: translateY(-1px);
    }
    .main .stButton > button[kind="secondary"] {
        background: #FFFFFF !important;
        color: #374151 !important;
        border: 1px solid #D1D5DB !important;
        border-radius: 0.75rem !important;
        font-weight: 500 !important;
        transition: all 0.2s ease !important;
    }
    .main .stButton > button[kind="secondary"]:hover {
        background: #F9FAFB !important;
        border-color: #93C5FD !important;
        color: #2563EB !important;
    }

    /* ===== 파일 업로더 ===== */
    .stFileUploader > div {
        border: 2px dashed #CBD5E1 !important;
        border-radius: 1rem !important;
        background: #FAFBFC !important;
        transition: all 0.3s ease;
    }
    .stFileUploader > div:hover {
        border-color: #93C5FD !important;
        background: #EFF6FF !important;
    }

    /* ===== Text Input (메인) ===== */
    .main .stTextInput > div > div {
        border: 1px solid #D1D5DB !important;
        border-radius: 0.6rem !important;
    }
    .main .stTextInput label {
        font-weight: 600 !important;
        color: #374151 !important;
        margin-bottom: 0.5rem !important;
    }

    /* ===== Expander ===== */
    .streamlit-expanderHeader {
        background: #F8FAFC !important;
        border-radius: 0.75rem !important;
        font-weight: 600 !important;
    }

    /* ===== 스크롤바 ===== */
    ::-webkit-scrollbar { width: 6px; height: 6px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: #CBD5E1; border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: #94A3B8; }

    /* ===== 라디오 버튼 ===== */
    div[data-testid="stRadio"] > div {
        max-height: 280px;
        overflow-y: auto;
        padding: 10px;
        border: 1px solid #E2E8F0;
        border-radius: 0.75rem;
        background-color: #FAFBFC;
    }

    /* ===== APA 테이블 ===== */
    .apa-container { overflow-x: auto; margin: 1.5rem 0; }
    .apa-table { border-collapse: collapse; width: 100%; font-family: 'Times New Roman', Times, serif; font-size: 0.95rem; color: #111; }
    .apa-table th { border-top: 2px solid black; border-bottom: 1px solid black; padding: 10px 5px; text-align: center; font-weight: bold; }
    .apa-table td { padding: 8px 5px; text-align: center; border: none; }
    .apa-table tr:last-child td { border-bottom: 2px solid black; }

    /* ===== 안내 워닝 ===== */
    .empty-state {
        text-align: center;
        padding: 3rem 2rem;
        color: #94A3B8;
    }
    .empty-state .icon { font-size: 3rem; margin-bottom: 1rem; }
    .empty-state h3 { color: #64748B; font-weight: 600; margin-bottom: 0.5rem; }
    .empty-state p { font-size: 0.9rem; }
</style>
""", unsafe_allow_html=True)

# --- Session State Initialization ---
import json
CONFIG_FILE = ".statagent_config.json"

def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                return json.load(f)
        except: return {}
    return {}

def save_config(config):
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f)

config = load_config()

states = {
    'data': None, 'step': 'upload', 'diagnosis': None, 'var_classes': None, 
    'filename': None, 'screening_results': None, 're_screen': True,
    'api_key': config.get('api_key'), 'run_analysis': False, 'x_var': None, 'y_var': None, 'm_var': None
}
for key, val in states.items():
    if key not in st.session_state:
        st.session_state[key] = val

# --- Sidebar Navigation ---
with st.sidebar:
    st.markdown("""
    <div style='padding: 0.5rem 0 1rem 0; text-align: center;'>
        <h1 style='font-size: 1.4rem; font-weight: 800; margin: 0; letter-spacing: -0.02em;'>
            📊 <span style='color: #60A5FA !important;'>Stat</span>-Insight
        </h1>
        <p style='font-size: 0.7rem; color: #64748B !important; margin: 0.25rem 0 0 0; letter-spacing: 0.05em;'>
            AI 기반 통계분석 플랫폼
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    menus = {
        'upload': '📤  데이터 업로드',
        'diagnosis': '🔍  데이터 진단',
        'scaling': '📦  척도 묶기 (역문항)',
        'classification': '🗄️  변수 역할 분류',
        'screening': '💡  AI 자동 스크리닝',
        'analysis': '📊  수동 심층 분석',
        'report': '🧠  인사이트 보고서'
    }
    
    for key, label in menus.items():
        is_active = (st.session_state.step == key)
        if st.button(label, use_container_width=True, type="primary" if is_active else "secondary"):
            st.session_state.step = key
            st.rerun()
            
    st.markdown("---")
    api_key_input = st.text_input("🔑 Gemini API Key", value=st.session_state.get('api_key', ''), type="password")
    if api_key_input and api_key_input != st.session_state.api_key:
        st.session_state.api_key = api_key_input
        save_config({'api_key': api_key_input})
        st.success("✅ API Key가 저장되었습니다.")
        st.rerun()
        
    st.markdown("---")
    with st.expander("💾 세션 저장/불러오기", expanded=False):
        st.caption("현재 분석 상태를 저장하거나 이전 작업을 불러옵니다.")
        
        # 저장 영역
        new_session_name = st.text_input("새 저장명 (선택)", placeholder="예: 24년_만족도조사_분석중")
        if st.button("현재 작업 저장하기", type="primary", use_container_width=True):
            s_name = new_session_name if new_session_name else None
            success, msg = save_session(s_name)
            if success:
                st.success(f"✅ '{msg}'(으)로 저장되었습니다!")
            else:
                st.error(msg)
                
        st.divider()
        
        # 불러오기 영역
        sessions = list_sessions()
        if not sessions:
            st.info("저장된 세션이 없습니다.")
        else:
            session_options = {s['name']: f"{s['name']} ({s['saved_at']})" for s in sessions}
            selected_session = st.selectbox("불러올 세션 선택", options=list(session_options.keys()), format_func=lambda x: session_options[x])
            
            c1, c2 = st.columns(2)
            with c1:
                if st.button("📂 불러오기", use_container_width=True):
                    with st.spinner("세션을 복원 중..."):
                        success, msg = load_session(selected_session)
                        if success:
                            st.success("✅ 불러오기 완료!")
                            st.rerun()
                        else:
                            st.error(msg)
            with c2:
                if st.button("🗑️ 삭제", use_container_width=True):
                    if delete_session(selected_session):
                        st.success("삭제되었습니다.")
                        st.rerun()
                    else:
                        st.error("삭제 실패")
    
    # 사이드바 하단 사용자 정보
    st.markdown("---")
    data_status = "데이터 로드됨" if st.session_state.data is not None else "대기 중"
    data_badge_class = "badge-success" if st.session_state.data is not None else "badge-warning"
    rows_info = f" · {len(st.session_state.data)}행" if st.session_state.data is not None else ""
    st.markdown(f"""
    <div style='padding: 0.75rem; background: rgba(255,255,255,0.05); border-radius: 0.75rem; border: 1px solid rgba(255,255,255,0.08);'>
        <div style='display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem;'>
            <div style='width: 32px; height: 32px; border-radius: 50%; background: linear-gradient(135deg, #3B82F6, #8B5CF6); display: flex; align-items: center; justify-content: center; font-size: 0.85rem; color: white !important;'>🔬</div>
            <div>
                <div style='font-size: 0.8rem; font-weight: 600; color: #E2E8F0 !important;'>연구자</div>
                <div style='font-size: 0.65rem; color: #64748B !important;'>Stat-Insight v1.1</div>
            </div>
        </div>
        <div style='font-size: 0.7rem;'>
            <span class='status-badge {data_badge_class}'>{data_status}{rows_info}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

# --- Greeting Banner ---
step_titles = {
    'upload': ('데이터 업로드', '분석할 데이터를 업로드하고 초기 설정을 진행합니다.'),
    'diagnosis': ('데이터 진단 대시보드', '데이터의 무결성과 탐색적 요인을 진단합니다.'),
    'scaling': ('척도 묶기 · 역문항 처리', '설문 다중 문항을 하나의 점수로 통합합니다.'),
    'classification': ('변수 역할 분류', '각 변수의 유형을 분류하고 최적화합니다.'),
    'screening': ('AI 자동 스크리닝', '모든 변수 조합을 탐색하여 유의미한 결과를 추려냅니다.'),
    'analysis': ('수동 심층 분석', '선택한 변수에 대해 상세 통계 분석을 수행합니다.'),
    'report': ('인사이트 보고서', '분석 결과를 종합하여 학술적 결론을 도출합니다.')
}

title, desc = step_titles.get(st.session_state.step, ('Stat-Insight', ''))
file_info = f" · <strong>{st.session_state.filename}</strong>" if st.session_state.filename else ""
st.markdown(f"""
<div class='greeting-banner'>
    <h2>🎯 {title}</h2>
    <p>{desc}{file_info}</p>
</div>
""", unsafe_allow_html=True)

# --- Main Render Logic ---
step_renderer = {
    'upload': render_upload_step,
    'diagnosis': render_diagnosis_step,
    'scaling': render_scaling_step,
    'classification': render_classification_step,
    'screening': render_screening_step,
    'analysis': render_analysis_step,
    'report': render_report_step
}

if st.session_state.step in step_renderer:
    step_renderer[st.session_state.step]()
