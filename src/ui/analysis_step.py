import streamlit as st
import pandas as pd
import plotly.express as px
from src.analyzer import (
    run_correlation, run_group_difference, run_linear_regression, 
    run_ipa, run_logistic_regression, run_mediation, run_moderation
)
from src.ai_agent import generate_insights

def render_analysis_step():
    if st.session_state.data is None:
        st.markdown("""
        <div class='empty-state'>
            <div class='icon'>📂</div>
            <h3>데이터가 로드되지 않았습니다</h3>
            <p>먼저 '데이터 업로드' 탭에서 분석할 데이터를 로드해 주세요.</p>
        </div>
        """, unsafe_allow_html=True)
        return

    col1, col2 = st.columns([1.2, 2], gap="large")
    
    with col1:
        st.markdown("<div class='section-card'><h3>🧪 분석 프레임워크</h3></div>", unsafe_allow_html=True)
        analysis_type = st.radio(
            "유형 선택",
            options=[
                "집단 차이 (t-test/ANOVA)", 
                "인과/관계 (Correlation/Regression)", 
                "고급 분석 (IPA/Mediation/Logistic)",
                "잠재 변수/집단 분석 (SEM/LCA/EFA)",
                "시계열/종단 및 관계망 분석 (Panel/Survival/SNA)",
                "분포 특성 (Descriptive)"
            ],
            label_visibility="collapsed"
        )
        
        st.markdown("<div class='section-card' style='margin-top: 1rem;'><h3>🔗 변수 매핑</h3></div>", unsafe_allow_html=True)
        cols = st.session_state.data.columns.tolist()
        x_var, y_var, m_var = None, None, None
        
        if "고급 분석" in analysis_type:
            adv_method = st.selectbox("세부 기법", ["IPA (중요도-실행도)", "로지스틱 회귀분석", "매개효과 분석", "조절효과 분석"])
            if adv_method == "IPA (중요도-실행도)":
                x_var = st.multiselect("중요도 문항들 (Importance)", options=cols)
                y_var = st.multiselect("실행도 문항들 (Performance)", options=cols)
            elif adv_method == "로지스틱 회귀분석":
                x_var = st.multiselect("독립변수들 (X)", options=cols)
                y_var = st.selectbox("종속변수 (Y: 이분형)", ["선택하세요"] + cols)
            elif adv_method == "매개효과 분석":
                x_var = st.selectbox("독립변수 (X)", ["선택하세요"] + cols)
                m_var = st.selectbox("매개변수 (M)", ["선택하세요"] + cols)
                y_var = st.selectbox("종속변수 (Y)", ["선택하세요"] + cols)
            elif adv_method == "조절효과 분석":
                x_var = st.selectbox("독립변수 (X)", ["선택하세요"] + cols)
                m_var = st.selectbox("조절변수 (W)", ["선택하세요"] + cols)
                y_var = st.selectbox("종속변수 (Y)", ["선택하세요"] + cols)
        elif "잠재 변수" in analysis_type:
            latent_method = st.selectbox("세부 기법", ["탐색적 요인분석 (EFA)", "잠재계층분석 (LCA)", "구조방정식 (SEM)"])
            if latent_method == "탐색적 요인분석 (EFA)":
                x_var = st.multiselect("분석 문항들", options=cols)
                y_var = "EFA_Analysis"
            elif latent_method == "잠재계층분석 (LCA)":
                x_var = st.multiselect("분류 기준 문항들", options=cols)
                st.session_state.n_classes = st.slider("집단 수 (Classes)", 2, 5, 2)
                y_var = "LCA_Analysis"
            elif latent_method == "구조방정식 (SEM)":
                st.info("AI가 모델 명세 작성을 도와드릴 수 있습니다.")
                x_var = st.multiselect("포함할 모든 변수", options=cols)
                y_var = "SEM_Analysis"
                
                if st.button("🤖 AI 모델 초안 작성 요청"):
                    with st.spinner("가장 적절한 모델 구조 설계 중..."):
                        prompt = f"다음 변수들을 사용하여 semopy 형식의 SEM 모델 명세를 작성해줘. 측정 모델과 구조 모델을 포함해. 변수: {', '.join(x_var)}"
                        model_draft = generate_insights(prompt, "SEM 모델링 가이드")
                        st.session_state.sem_model = model_draft
                
                model_spec = st.text_area("SEM 모델 명세 (semopy syntax)", value=st.session_state.get('sem_model', ''), height=150)
                st.session_state.sem_model = model_spec
        elif "시계열" in analysis_type:
            ts_method = st.selectbox("세부 기법", ["패널 데이터 분석", "생존 분석 (EHA)", "사회연결망 분석 (SNA)"])
            if ts_method == "패널 데이터 분석":
                x_var = st.multiselect("독립변수들 (X)", options=cols)
                y_var = st.selectbox("종속변수 (Y)", ["선택하세요"] + cols)
                st.session_state.id_col = st.selectbox("개체 ID 변수", ["선택하세요"] + cols)
                st.session_state.time_col = st.selectbox("시간/시점 변수", ["선택하세요"] + cols)
            elif ts_method == "생존 분석 (EHA)":
                x_var = st.selectbox("시간 변수 (Duration)", ["선택하세요"] + cols)
                y_var = st.selectbox("사건 발생 여부 (Event)", ["선택하세요"] + cols)
                st.session_state.m_var = st.selectbox("집단 구분 (Option)", ["없음"] + cols)
            elif ts_method == "사회연결망 분석 (SNA)":
                x_var = st.selectbox("출발 노드 (Source)", ["선택하세요"] + cols)
                y_var = st.selectbox("도착 노드 (Target)", ["선택하세요"] + cols)
        else:
            m_col1, m_col2 = st.columns(2)
            with m_col1:
                st.caption("독립변수 (X)")
                x_var = st.radio("Independent (X)", options=cols, label_visibility="collapsed", key="radio_x")
            with m_col2:
                st.caption("종속변수 (Y)")
                y_var = st.radio("Dependent (Y)", options=cols, label_visibility="collapsed", key="radio_y")
        
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("▶️ 통계 분석 실행", type="primary", use_container_width=True):
            if x_var and y_var:
                st.session_state.x_var = x_var
                st.session_state.y_var = y_var
                st.session_state.m_var = m_var
                st.session_state.analysis_type = analysis_type
                if "고급 분석" in analysis_type:
                    st.session_state.adv_method = adv_method
                if "잠재 변수" in analysis_type:
                    st.session_state.latent_method = latent_method
                if "시계열" in analysis_type:
                    st.session_state.ts_method = ts_method
                st.session_state.run_analysis = True
                st.rerun()
                
    with col2:
        st.markdown("<div class='section-card'><h3>📈 분석 결과</h3></div>", unsafe_allow_html=True)
        if st.session_state.get('run_analysis'):
            x_v, y_v = st.session_state.x_var, st.session_state.y_var
            df = st.session_state.data
            assm, res, fig = None, None, None
            
            x_type, y_type = None, None
            for k, v in st.session_state.var_classes.items():
                if isinstance(x_v, str) and x_v in v: x_type = k
                if isinstance(y_v, str) and y_v in v: y_type = k

            try:
                if "집단 차이" in st.session_state.analysis_type:
                    assm, res, fig = run_group_difference(df, x_v, y_v)
                elif "인과/관계" in st.session_state.analysis_type:
                    if "연속형" in str(x_type) and "연속형" in str(y_type):
                        assm, res, fig = run_correlation(df, x_v, y_v)
                    else:
                        assm, res, fig = run_linear_regression(df, x_v, y_v)
                elif "고급 분석" in st.session_state.analysis_type:
                    method = st.session_state.adv_method
                    if "IPA" in method: assm, res, fig = run_ipa(df, x_v, y_v)
                    elif "로지스틱" in method: assm, res, fig = run_logistic_regression(df, x_v, y_v)
                    elif "매개효과" in method: assm, res, fig = run_mediation(df, x_v, st.session_state.m_var, y_v)
                    elif "조절효과" in method: assm, res, fig = run_moderation(df, x_v, st.session_state.m_var, y_v)
                elif "잠재 변수" in st.session_state.analysis_type:
                    l_method = st.session_state.latent_method
                    if "EFA" in l_method: assm, res, fig = run_efa(df, x_v)
                    elif "LCA" in l_method: assm, res, fig = run_lca(df, x_v, n_classes=st.session_state.get('n_classes', 2))
                    elif "SEM" in l_method: assm, res, fig = run_sem(df, st.session_state.get('sem_model', ''))
                elif "시계열" in st.session_state.analysis_type:
                    t_method = st.session_state.ts_method
                    if "패널" in t_method:
                        assm, res, fig = run_panel_analysis(df, st.session_state.id_col, st.session_state.time_col, y_v, x_v)
                    elif "생존" in t_method:
                        g_col = None if st.session_state.m_var == "없음" else st.session_state.m_var
                        assm, res, fig = run_survival_analysis(df, x_v, y_v, group_col=g_col)
                    elif "SNA" in t_method:
                        assm, res, fig = run_sna_analysis(df, x_v, y_v)
            except Exception as e:
                st.error(f"분석 오류: {str(e)}")
            
            if assm and 'normality' in assm:
                st.markdown("<div class='section-card'><h3>🛠️ 통계적 가정 검증</h3></div>", unsafe_allow_html=True)
                st.caption("1) 정규성 검정 (Normality)")
                st.dataframe(assm['normality'], use_container_width=True, hide_index=True)
                if assm.get('levene_p') is not None:
                    st.caption(f"2) 등분산성 검정 (Levene's Test) - p-value: {assm['levene_p']:.4f}")
            
            if fig: st.plotly_chart(fig, use_container_width=True, key="main_chart")
            if res is not None:
                res_disp = res.copy()
                p_cols = [c for c in res_disp.columns if c.lower() in ['p-val', 'p-unc', 'p_val']]
                for pc in p_cols:
                    res_disp[pc] = res_disp[pc].apply(lambda x: f"{x:.4f}" if pd.notnull(x) else x)
                
                # APA Style Table (HTML)
                apa_html = f"""
                <div class='section-card'>
                    <h3>📊 APA 형식 결과 테이블</h3>
                    <div class='apa-container'>
                        <table class='apa-table'>
                            <thead><tr>{''.join(f'<th>{c}</th>' for c in res_disp.columns)}</tr></thead>
                            <tbody>
                                {''.join(f"<tr>{''.join(f'<td>{v}</td>' for v in row)}</tr>" for row in res_disp.values)}
                            </tbody>
                        </table>
                    </div>
                </div>
                """
                st.markdown(apa_html, unsafe_allow_html=True)
                
                # Copy/Export Tools
                c_col1, c_col2 = st.columns(2)
                with c_col1:
                    with st.expander("📋 텍스트 결과 복사"):
                        st.code(res_disp.to_string(index=False), language="text")
                with c_col2:
                    st.download_button("📥 CSV 내보내기", res_disp.to_csv(index=False), f"result_{st.session_state.step}.csv", "text/csv", use_container_width=True)

            # --- Additional Visualization ---
            st.markdown("<div class='section-card' style='margin-top: 1rem;'><h3>📈 추가 시각화</h3></div>", unsafe_allow_html=True)
            viz_type = st.selectbox("차트 유형 선택", ["기본 추천 차트", "Box Plot", "Violin Plot", "Scatter Plot", "Histogram"], label_visibility="collapsed")
            
            if viz_type == "기본 추천 차트":
                if fig: st.plotly_chart(fig, use_container_width=True, key="viz_rec_chart")
            else:
                try:
                    if isinstance(x_v, str) and isinstance(y_v, str):
                        if viz_type == "Box Plot":
                            new_fig = px.box(df, x=x_v, y=y_v, color=x_v, points="all")
                        elif viz_type == "Violin Plot":
                            new_fig = px.violin(df, x=x_v, y=y_v, color=x_v, box=True, points="all")
                        elif viz_type == "Scatter Plot":
                            new_fig = px.scatter(df, x=x_v, y=y_v, trendline="ols")
                        elif viz_type == "Histogram":
                            new_fig = px.histogram(df, x=y_v, color=x_v, barmode="overlay", marginal="box")
                        
                        new_fig.update_layout(template="plotly_white")
                        st.plotly_chart(new_fig, use_container_width=True, key=f"viz_custom_{viz_type}")
                    else:
                        st.info("이 차트 유형은 단일 변수 조합에서만 지원됩니다.")
                except Exception as e:
                    st.error(f"시각화 오류: {str(e)}")
                
            # AI Interpretation
            st.markdown("<div class='section-card' style='margin-top: 1rem;'><h3>🤖 AI 해석 보고</h3></div>", unsafe_allow_html=True)
            if res is not None and st.session_state.get('api_key'):
                with st.spinner("해석 중..."):
                    method_name = st.session_state.adv_method if "고급 분석" in st.session_state.analysis_type else st.session_state.analysis_type
                    context = f"분석 유형: {method_name}\n독립: {x_v}, 종속: {y_v}\n결과:\n{res.to_string()}"
                    prompt = f"[{method_name}] 통계 결과를 바탕으로 학술적 해석을 제공하세요."
                    ai_report = generate_insights(prompt, context)
                    st.markdown(f"<div class='ai-box'>{ai_report}</div>", unsafe_allow_html=True)
                    
                    if st.button("📄 이 결과를 보고서에 추가", type="primary"):
                        if 'report_data' not in st.session_state:
                            st.session_state.report_data = []
                        st.session_state.report_data.append({
                            'method': method_name,
                            'vars': f"X: {x_v}, Y: {y_v}",
                            'result': res.to_string(),
                            'ai_report': ai_report
                        })
                        st.success("✅ 보고서에 추가되었습니다!")
        else:
            st.markdown("""
            <div class='empty-state'>
                <div class='icon'>📊</div>
                <h3>분석 결과가 여기에 표시됩니다</h3>
                <p>왼쪽에서 변수를 매핑하고 분석을 실행하세요.</p>
            </div>
            """, unsafe_allow_html=True)
