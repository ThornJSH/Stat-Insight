import streamlit as st
import pandas as pd

def render_diagnosis_step():
    if st.session_state.data is None or st.session_state.diagnosis is None:
        st.markdown("""
        <div class='empty-state'>
            <div class='icon'>📂</div>
            <h3>데이터가 로드되지 않았습니다</h3>
            <p>먼저 '데이터 업로드' 탭에서 분석할 데이터를 로드해 주세요.</p>
        </div>
        """, unsafe_allow_html=True)
        return

    diag = st.session_state.diagnosis
    avg_missing = diag['column_info']['결측률(%)'].mean()
    
    # 메트릭 카드 4개
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='card-accent accent-blue'></div>
            <div class='card-icon icon-blue'>📋</div>
            <div class='metric-title'>전체 사례 수</div>
            <div class='metric-value'>{diag['n_rows']:,}<span class='metric-sub'> Rows</span></div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='card-accent accent-green'></div>
            <div class='card-icon icon-green'>📊</div>
            <div class='metric-title'>변수 개수</div>
            <div class='metric-value'>{diag['n_cols']}<span class='metric-sub'> Cols</span></div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        color = "#10B981" if avg_missing < 5 else ("#F59E0B" if avg_missing < 15 else "#EF4444")
        badge = "badge-success" if avg_missing < 5 else ("badge-warning" if avg_missing < 15 else "badge-danger")
        st.markdown(f"""
        <div class='metric-card'>
            <div class='card-accent accent-orange'></div>
            <div class='card-icon icon-orange'>⚠️</div>
            <div class='metric-title'>평균 결측률</div>
            <div class='metric-value' style='color:{color};'>{avg_missing:.2f}<span class='metric-sub'> %</span></div>
            <span class='status-badge {badge}'>{'양호' if avg_missing < 5 else ('주의' if avg_missing < 15 else '경고')}</span>
        </div>
        """, unsafe_allow_html=True)
    with c4:
        dup_color = "#10B981" if diag['n_duplicates'] == 0 else "#EF4444"
        st.markdown(f"""
        <div class='metric-card'>
            <div class='card-accent accent-red'></div>
            <div class='card-icon icon-red'>🔄</div>
            <div class='metric-title'>중복 데이터</div>
            <div class='metric-value' style='color:{dup_color};'>{diag['n_duplicates']}<span class='metric-sub'> Rows</span></div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    
    # 변수별 세부 진단
    col_main, col_side = st.columns([3, 1], gap="large")
    
    with col_main:
        st.markdown("<div class='section-card'><h3>📋 변수별 세부 진단 결과</h3></div>", unsafe_allow_html=True)
        st.dataframe(diag['column_info'], use_container_width=True, hide_index=True)
    
    with col_side:
        # 데이터 품질 요약
        total_cells = diag['n_rows'] * diag['n_cols']
        total_missing = st.session_state.data.isnull().sum().sum()
        completeness = ((total_cells - total_missing) / total_cells * 100) if total_cells > 0 else 100
        
        comp_color = "#10B981" if completeness >= 95 else ("#F59E0B" if completeness >= 80 else "#EF4444")
        st.markdown(f"""
        <div class='section-card'>
            <h3>🏆 데이터 품질 점수</h3>
            <div style='text-align: center; padding: 1rem 0;'>
                <div style='font-size: 2.5rem; font-weight: 800; color: {comp_color};'>{completeness:.1f}%</div>
                <div style='font-size: 0.8rem; color: #64748B; margin-top: 0.25rem;'>전체 완전도</div>
            </div>
            <div style='font-size: 0.8rem; color: #475569; line-height: 1.8;'>
                <div>📦 전체 셀: <strong>{total_cells:,}</strong></div>
                <div>❌ 결측 셀: <strong>{int(total_missing):,}</strong></div>
                <div>🔄 중복 행: <strong>{diag['n_duplicates']}</strong></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class='section-card' style='margin-top: 1rem;'>
            <h3>🚀 빠른 작업</h3>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("다음: AI 척도 묶기 단계로 ➡️", type="primary", use_container_width=True):
            st.session_state.step = 'scaling'
            st.rerun()
