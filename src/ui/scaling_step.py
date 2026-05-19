import streamlit as st
from src.ai_agent import suggest_scale_grouping
from src.scale_handler import detect_reverse_items, calculate_reliability_and_transform

def render_scaling_step():
    if st.session_state.data is None:
        st.markdown("""
        <div class='empty-state'>
            <div class='icon'>📂</div>
            <h3>데이터가 로드되지 않았습니다</h3>
            <p>먼저 '데이터 업로드' 탭에서 분석할 데이터를 로드해 주세요.</p>
        </div>
        """, unsafe_allow_html=True)
        return

    if 'scale_suggestions' not in st.session_state:
        st.session_state.scale_suggestions = None

    # 상단 안내 + AI 제안 버튼
    col_info, col_btn = st.columns([3, 1])
    with col_info:
        st.markdown("""
        <div class='section-card'>
            <h3>📦 척도 자동화 안내</h3>
            <p style='color: #475569; font-size: 0.85rem; margin: 0;'>
                설문 데이터의 다중 문항들을 하나의 점수로 통합하여 이후 분석을 용이하게 만듭니다.<br>
                AI가 변수명을 분석하여 같은 측정도구로 의심되는 문항들을 자동으로 묶어 제안합니다.
            </p>
        </div>
        """, unsafe_allow_html=True)
    with col_btn:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🤖 AI 척도 제안 받기", use_container_width=True, type="primary"):
            if not st.session_state.get('api_key'):
                st.error("사이드바에 Gemini API Key를 먼저 입력해주세요.")
            else:
                with st.spinner("변수명 의미 분석 중..."):
                    cols = list(st.session_state.data.columns)
                    groups, msg = suggest_scale_grouping(cols, st.session_state.api_key)
                    if groups is not None:
                        st.session_state.scale_suggestions = groups
                        st.success("✅ 제안 생성 완료!")
                    else:
                        st.error(msg)

    # AI 제안 결과
    if st.session_state.scale_suggestions is not None:
        st.markdown("<br>", unsafe_allow_html=True)
        groups = st.session_state.scale_suggestions
        
        if not groups:
            st.markdown("""
            <div class='section-card' style='border-left: 4px solid #F59E0B;'>
                <h3>ℹ️ 묶을 만한 유사 문항이 발견되지 않았습니다</h3>
                <p style='color: #475569; font-size: 0.85rem; margin: 0;'>원하신다면 바로 다음 단계로 넘어가세요.</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("<div class='section-card'><h3>✨ AI 척도 그룹핑 제안</h3></div>", unsafe_allow_html=True)
            
            for scale_name, items in groups.items():
                valid_items = [i for i in items if i in st.session_state.data.columns]
                if len(valid_items) < 2: continue
                    
                with st.expander(f"📌 {scale_name} (문항 수: {len(valid_items)}개)", expanded=True):
                    st.markdown(f"""
                    <div style='background: #F8FAFC; padding: 0.75rem 1rem; border-radius: 0.5rem; border-left: 3px solid #3B82F6; margin-bottom: 1rem;'>
                        <span style='font-size: 0.85rem; color: #334155;'><strong>포함 문항:</strong> {', '.join(valid_items)}</span>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    rev_candidates = detect_reverse_items(st.session_state.data, valid_items)
                    
                    st.markdown("**역문항 설정** <span style='color: #64748B; font-size: 0.8rem;'>(사용자가 직접 역문항으로 지정 가능)</span>", unsafe_allow_html=True)
                    user_rev_info = {}
                    for item in valid_items:
                        is_suspected = rev_candidates.get(item, False)
                        label = f"[{item}] 역채점 처리"
                        if is_suspected: label += " ⚠️ (의심됨)"
                        user_rev_info[item] = st.checkbox(label, value=is_suspected, key=f"rev_{scale_name}_{item}")
                        
                    method = st.radio("통합 방식", ["평균 (Mean)", "합계 (Sum)"], key=f"method_{scale_name}", horizontal=True)
                    
                    if st.button(f"✅ [{scale_name}] 파생 변수 생성 승인", key=f"btn_{scale_name}", type="primary"):
                        calc_method = 'mean' if '평균' in method else 'sum'
                        new_series, alpha = calculate_reliability_and_transform(
                            st.session_state.data, valid_items, user_rev_info, calc_method
                        )
                        new_col_name = f"{scale_name}_{'평균' if calc_method=='mean' else '합계'}"
                        st.session_state.data[new_col_name] = new_series
                        st.session_state.re_screen = True
                        st.session_state.var_classes = None 
                        st.success(f"✅ '{new_col_name}' 변수가 추가되었습니다! (Cronbach's α = {alpha:.3f})")
                        
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("다음: 변수 역할 분류로 ➡️", type="primary", use_container_width=True):
        st.session_state.step = 'classification'
        st.rerun()
