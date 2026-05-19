import streamlit as st

def render_report_step():
    if 'report_data' not in st.session_state or not st.session_state.report_data:
        st.markdown("""
        <div class='empty-state'>
            <div class='icon'>📝</div>
            <h3>아직 보고서에 추가된 분석 결과가 없습니다</h3>
            <p>'수동 심층 분석' 탭에서 분석을 실행한 뒤 '보고서에 추가' 버튼을 눌러주세요.</p>
        </div>
        """, unsafe_allow_html=True)
        return

    # 수집된 분석 수 메트릭
    n_reports = len(st.session_state.report_data)
    methods = set(d['method'] for d in st.session_state.report_data)
    
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='card-accent accent-blue'></div>
            <div class='card-icon icon-blue'>📄</div>
            <div class='metric-title'>수집된 분석</div>
            <div class='metric-value'>{n_reports}<span class='metric-sub'> 건</span></div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='card-accent accent-purple'></div>
            <div class='card-icon icon-purple'>🧪</div>
            <div class='metric-title'>분석 기법 수</div>
            <div class='metric-value'>{len(methods)}<span class='metric-sub'> 종류</span></div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # 개별 분석 결과
    for i, data in enumerate(st.session_state.report_data):
        with st.expander(f"📊 분석 {i+1}: {data['method']} ({data['vars']})", expanded=True):
            st.markdown(f"""
            <div style='background: #F8FAFC; padding: 1rem; border-radius: 0.5rem; border-left: 3px solid #3B82F6; margin-bottom: 1rem;'>
                <strong>통계 결과</strong>
                <pre style='margin: 0.5rem 0 0 0; font-size: 0.8rem; color: #334155; white-space: pre-wrap;'>{data['result']}</pre>
            </div>
            """, unsafe_allow_html=True)
            st.markdown(f"**AI 해석**\n{data['ai_report']}")
            
            # 버튼 영역 (재시도 및 삭제)
            b_col1, b_col2, _ = st.columns([1.5, 1.5, 7])
            with b_col1:
                if st.button("🔄 AI 해석 재시도", key=f"retry_{i}"):
                    if not st.session_state.get('api_key'):
                        st.error("Gemini API Key가 필요합니다.")
                    else:
                        with st.spinner("AI 해석 다시 생성 중..."):
                            from src.ai_agent import generate_insights
                            context = f"분석 유형: {data['method']}\n변수: {data['vars']}\n결과:\n{data['result']}"
                            prompt = f"[{data['method']}] 통계 결과를 바탕으로 학술적 해석을 제공하세요."
                            new_report = generate_insights(prompt, context)
                            st.session_state.report_data[i]['ai_report'] = new_report
                            st.rerun()
            with b_col2:
                if st.button("🗑️ 삭제", key=f"del_{i}"):
                    st.session_state.report_data.pop(i)
                    st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    
    # 종합 결론
    st.markdown("<div class='section-card'><h3>🏁 종합 결론 및 제언 (AI Synthesis)</h3></div>", unsafe_allow_html=True)
    if st.button("🤖 전체 결과 종합 브리핑 생성", type="primary", use_container_width=True):
        if not st.session_state.get('api_key'):
            st.error("Gemini API Key가 필요합니다.")
        else:
            with st.spinner("모든 데이터를 종합하여 결론 도출 중..."):
                from src.ai_agent import generate_insights
                all_results = "\n\n".join([f"분석: {d['method']}\n결과: {d['result']}\n해석: {d['ai_report']}" for d in st.session_state.report_data])
                prompt = """위 모든 분석 결과를 종합하여, 연구 전체의 핵심 결론과 학술적/실천적 제언을 작성해 주세요. 
                논문의 '결론 및 제언' 파트처럼 전문적으로 작성해야 합니다."""
                synthesis = generate_insights(prompt, all_results)
                st.markdown(f"<div class='ai-box'>{synthesis}</div>", unsafe_allow_html=True)
                
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🗑️ 보고서 초기화 (전체 삭제)", type="secondary"):
        st.session_state.report_data = []
        st.rerun()
