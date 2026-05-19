import streamlit as st
import pandas as pd
from src.auto_screener import run_auto_screening
from src.ai_agent import generate_insights

def render_screening_step():
    if st.session_state.data is None:
        st.markdown("""
        <div class='empty-state'>
            <div class='icon'>📂</div>
            <h3>데이터가 로드되지 않았습니다</h3>
            <p>먼저 '데이터 업로드' 탭에서 분석할 데이터를 로드해 주세요.</p>
        </div>
        """, unsafe_allow_html=True)
        return

    with st.spinner("수십~수백 개의 가설을 탐색 중..."):
        if st.session_state.screening_results is None or st.session_state.re_screen:
            df_res, t_tests = run_auto_screening(st.session_state.data, st.session_state.var_classes)
            st.session_state.screening_results = df_res
            st.session_state.screening_total_tests = t_tests
            st.session_state.re_screen = False
            
    df_results = st.session_state.screening_results
    total_tests = st.session_state.get('screening_total_tests', len(df_results))
    
    # 결과 요약 메트릭
    n_total = total_tests
    n_sig = len(df_results) if not df_results.empty else 0
    
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='card-accent accent-blue'></div>
            <div class='card-icon icon-blue'>🔬</div>
            <div class='metric-title'>분석된 조합</div>
            <div class='metric-value'>{n_total}<span class='metric-sub'> 개</span></div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='card-accent accent-green'></div>
            <div class='card-icon icon-green'>✅</div>
            <div class='metric-title'>유의미한 발견</div>
            <div class='metric-value' style='color: #10B981;'>{n_sig}<span class='metric-sub'> 개</span></div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        rate = (n_sig / n_total * 100) if n_total > 0 else 0
        st.markdown(f"""
        <div class='metric-card'>
            <div class='card-accent accent-purple'></div>
            <div class='card-icon icon-purple'>📊</div>
            <div class='metric-title'>유의성 비율</div>
            <div class='metric-value'>{rate:.1f}<span class='metric-sub'> %</span></div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    
    # 결과 테이블
    col_main, col_ai = st.columns([2, 1], gap="large")
    
    with col_main:
        st.markdown("<div class='section-card'><h3>🏆 유의성 발견 목록 (효과 크기순)</h3></div>", unsafe_allow_html=True)
        
        if df_results.empty:
            st.markdown("""
            <div class='section-card' style='border-left: 4px solid #F59E0B;'>
                <p style='color: #92400E; font-size: 0.9rem; margin: 0;'>⚠️ 유의미한 관계가 발견되지 않았습니다. 변수 분류를 확인해주세요.</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.dataframe(df_results.head(20), use_container_width=True, hide_index=True)
            st.markdown("<p style='font-size: 0.75rem; color: #94A3B8;'>※ 효과 크기가 클수록 관계가 뚜렷함을 의미합니다.</p>", unsafe_allow_html=True)
    
    with col_ai:
        st.markdown("<div class='section-card'><h3>🤖 AI 연구 가설 브리핑</h3></div>", unsafe_allow_html=True)
        
        if df_results.empty:
            st.info("데이터가 없어 브리핑을 생성할 수 없습니다.")
        elif not st.session_state.get('api_key'):
            st.markdown("""
            <div class='section-card' style='border-left: 4px solid #3B82F6;'>
                <p style='color: #1E40AF; font-size: 0.85rem; margin: 0;'>🔑 Gemini API Key를 입력하시면 AI 가설 브리핑이 제공됩니다.</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            with st.spinner("인사이트 생성 중..."):
                top_10_str = df_results.head(10).to_string()
                prompt = "스크리닝 결과 Top 10을 바탕으로 핵심 연구 가설 3가지를 도출하고 제안해 주세요."
                ai_briefing = generate_insights(prompt, f"결과:\n{top_10_str}")
                st.markdown(f"<div class='ai-box'>{ai_briefing}</div>", unsafe_allow_html=True)
                
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("탐색된 가설을 바탕으로 수동 심층 분석하러 가기 ➡️", type="primary", use_container_width=True):
        st.session_state.step = 'analysis'
        st.rerun()
