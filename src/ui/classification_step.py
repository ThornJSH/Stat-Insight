import streamlit as st
import pandas as pd
from src.data_handler import classify_variables

def render_classification_step():
    if st.session_state.data is None:
        st.markdown("""
        <div class='empty-state'>
            <div class='icon'>📂</div>
            <h3>데이터가 로드되지 않았습니다</h3>
            <p>먼저 '데이터 업로드' 탭에서 분석할 데이터를 로드해 주세요.</p>
        </div>
        """, unsafe_allow_html=True)
        return

    col1, col2 = st.columns([1, 2], gap="large")
    
    with col1:
        st.markdown("""
        <div class='section-card'>
            <h3>💡 분류 가이드</h3>
            <p style='font-size: 0.85rem; color: #475569; line-height: 1.7;'>
                AI가 자동으로 분류한 변수 유형이 정확한지 확인해 주세요.<br><br>
                유형이 정확해야만 이후 자동 스크리닝과 심층 분석에서 
                <strong>올바른 통계 기법</strong>이 적용됩니다.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class='section-card' style='margin-top: 1rem;'>
            <h3>🔬 추천 연구 질문</h3>
        </div>
        """, unsafe_allow_html=True)
        
        questions = [
            ("📊", "집단 간 평균 차이가 유의미한가?", "t-test / ANOVA"),
            ("🔗", "주요 변수 사이에 상관 관계가 존재하는가?", "Correlation"),
            ("📈", "변수들 간의 인과적 영향력이 존재하는가?", "Regression")
        ]
        for icon, q, method in questions:
            st.markdown(f"""
            <div style='background: #EFF6FF; border: 1px solid #BFDBFE; border-radius: 0.75rem; padding: 0.75rem 1rem; margin-bottom: 0.5rem;'>
                <div style='font-size: 0.85rem; color: #1E40AF; font-weight: 500;'>{icon} {q}</div>
                <div style='font-size: 0.7rem; color: #60A5FA; margin-top: 0.2rem;'>{method}</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🚀 전체 스크리닝 자동 탐색 시작", use_container_width=True, type="primary"):
            st.session_state.step = 'screening'
            st.session_state.re_screen = True
            st.rerun()
            
    with col2:
        n_vars = len(st.session_state.data.columns)
        st.markdown(f"<div class='section-card'><h3>🗄️ 변수 역할 및 유형 최적화 <span style='font-size: 0.75rem; color: #64748B; font-weight: 400;'>총 {n_vars}개 변수</span></h3></div>", unsafe_allow_html=True)
        
        if st.session_state.get('var_classes') is None:
            st.session_state.var_classes = classify_variables(st.session_state.data)
            
        var_list = []
        for v_type, cols in st.session_state.var_classes.items():
            for col in cols:
                var_list.append({"변수명": col, "유형": v_type})
        
        df_vars = pd.DataFrame(var_list)
        edited_df = st.data_editor(
            df_vars,
            use_container_width=True,
            hide_index=True,
            column_config={
                "유형": st.column_config.SelectboxColumn(
                    "유형",
                    options=[
                        '연속형 (수치형)', '범주형 (명목/순서/이분)', 
                        '텍스트형 (기타)', '날짜/시간형', 'ID/상수형 (분석제외)'
                    ],
                    required=True,
                )
            }
        )
        
        if st.button("💾 분류 결과 저장", use_container_width=True, type="primary"):
            new_classes = {k: [] for k in st.session_state.var_classes.keys()}
            for _, row in edited_df.iterrows():
                new_classes[row['유형']].append(row['변수명'])
            st.session_state.var_classes = new_classes
            st.session_state.re_screen = True
            st.success("✅ 변수 분류가 업데이트되었습니다.")
