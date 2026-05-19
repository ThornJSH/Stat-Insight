import streamlit as st
from src.data_handler import load_data, diagnose_data

def render_upload_step():
    col_main, col_side = st.columns([2, 1], gap="large")
    
    with col_main:
        st.markdown("""
        <div class='section-card'>
            <h3>📂 파일 업로드</h3>
            <p style='color: #64748B; font-size: 0.85rem; margin-bottom: 1rem;'>
                CSV, Excel(.xlsx/.xls), SPSS(.sav) 파일을 지원합니다.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        uploaded_file = st.file_uploader("분석할 데이터 파일을 선택해 주세요", type=['csv', 'xlsx', 'xls', 'sav'], label_visibility="collapsed")
        
        if uploaded_file is not None:
            if st.session_state.filename != uploaded_file.name:
                with st.spinner("데이터를 불러오는 중..."):
                    df, error = load_data(uploaded_file)
                    if df is not None:
                        st.session_state.data = df
                        st.session_state.filename = uploaded_file.name
                        st.session_state.diagnosis = diagnose_data(df)
                        st.session_state.var_classes = None
                        st.session_state.screening_results = None
                        st.session_state.re_screen = True
                        st.success(f"✅ {uploaded_file.name} 로드 완료!")
                    else:
                        st.error(error)
                        
        if st.session_state.data is not None:
            df = st.session_state.data
            n_rows = len(df)
            n_cols = len(df.columns)
            n_missing = df.isnull().sum().sum()
            missing_pct = (n_missing / (n_rows * n_cols) * 100) if (n_rows * n_cols) > 0 else 0
            
            # 메트릭 카드 행
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                st.markdown(f"""
                <div class='metric-card'>
                    <div class='card-accent accent-blue'></div>
                    <div class='card-icon icon-blue'>📋</div>
                    <div class='metric-title'>전체 사례 수</div>
                    <div class='metric-value'>{n_rows:,}<span class='metric-sub'> Rows</span></div>
                </div>
                """, unsafe_allow_html=True)
            with c2:
                st.markdown(f"""
                <div class='metric-card'>
                    <div class='card-accent accent-green'></div>
                    <div class='card-icon icon-green'>📊</div>
                    <div class='metric-title'>변수 개수</div>
                    <div class='metric-value'>{n_cols}<span class='metric-sub'> Cols</span></div>
                </div>
                """, unsafe_allow_html=True)
            with c3:
                st.markdown(f"""
                <div class='metric-card'>
                    <div class='card-accent accent-orange'></div>
                    <div class='card-icon icon-orange'>⚠️</div>
                    <div class='metric-title'>결측 데이터</div>
                    <div class='metric-value'>{n_missing:,}<span class='metric-sub'> ({missing_pct:.1f}%)</span></div>
                </div>
                """, unsafe_allow_html=True)
            with c4:
                st.markdown(f"""
                <div class='metric-card'>
                    <div class='card-accent accent-purple'></div>
                    <div class='card-icon icon-purple'>📄</div>
                    <div class='metric-title'>파일명</div>
                    <div style='font-size: 0.95rem; font-weight: 600; color: #0F172A; margin-top: 0.25rem; word-break: break-all;'>{st.session_state.filename}</div>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # 데이터 미리보기
            st.markdown("<div class='section-card'><h3>👀 데이터 미리보기 (상위 5행)</h3></div>", unsafe_allow_html=True)
            st.dataframe(df.head(), use_container_width=True, hide_index=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("데이터 진단 시작 ➡️", type="primary", use_container_width=True):
                st.session_state.step = 'diagnosis'
                st.rerun()

    with col_side:
        st.markdown("""
        <div class='section-card'>
            <h3>💡 빠른 가이드</h3>
            <div style='font-size: 0.85rem; color: #475569; line-height: 1.8;'>
                <div style='margin-bottom: 0.75rem;'>
                    <span class='status-badge badge-info'>STEP 1</span><br>
                    데이터 파일을 업로드합니다
                </div>
                <div style='margin-bottom: 0.75rem;'>
                    <span class='status-badge badge-info'>STEP 2</span><br>
                    자동 진단 결과를 확인합니다
                </div>
                <div style='margin-bottom: 0.75rem;'>
                    <span class='status-badge badge-info'>STEP 3</span><br>
                    척도를 묶고 변수를 분류합니다
                </div>
                <div style='margin-bottom: 0.75rem;'>
                    <span class='status-badge badge-info'>STEP 4</span><br>
                    AI가 유의미한 관계를 탐색합니다
                </div>
                <div>
                    <span class='status-badge badge-info'>STEP 5</span><br>
                    심층 분석 및 보고서를 생성합니다
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class='section-card' style='margin-top: 1rem;'>
            <h3>📌 지원 파일 형식</h3>
            <div style='font-size: 0.85rem; color: #475569;'>
                <div style='display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem;'>
                    <span class='status-badge badge-success'>CSV</span>
                    쉼표 구분 파일
                </div>
                <div style='display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem;'>
                    <span class='status-badge badge-success'>XLSX</span>
                    엑셀 스프레드시트
                </div>
                <div style='display: flex; align-items: center; gap: 0.5rem;'>
                    <span class='status-badge badge-success'>SAV</span>
                    SPSS 데이터 파일
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
