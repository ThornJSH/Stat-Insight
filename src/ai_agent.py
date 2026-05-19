import os
import json
from google import genai
from google.genai import types

def get_client(api_key=None):
    key = api_key
    if not key:
        try:
            import streamlit as st
            key = st.session_state.get('api_key')
        except:
            pass
    if not key:
        key = os.getenv("GEMINI_API_KEY")
        
    if not key:
        raise ValueError("Gemini API 키가 설정되지 않았습니다.")
    return genai.Client(api_key=key)

def init_gemini(api_key=None):
    """Gemini API 초기화 및 검증"""
    try:
        client = get_client(api_key)
        # 가벼운 모델 호출로 검증
        client.models.generate_content(model='gemini-2.5-flash', contents='test')
        return True, "API 연결 성공"
    except Exception as e:
        return False, str(e)

def generate_insights(prompt, data_context=""):
    """Gemini 모델을 사용해 인사이트 생성"""
    try:
        client = get_client()
        full_prompt = f"""
당신은 전문적인 통계 분석가이자 데이터 사이언티스트입니다.
아래 주어진 데이터 맥락(Context)을 바탕으로, 통계적으로 엄밀하고 논리적인 해석을 한국어로 제공해 주세요.
결과는 가독성이 좋은 마크다운 형식으로 작성해야 합니다.

[Data Context]
{data_context}

[Request]
{prompt}
"""
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=full_prompt
        )
        return response.text
    except Exception as e:
        error_msg = str(e).lower()
        if "429" in error_msg or "resourceexhausted" in error_msg or "quota" in error_msg:
            return "⚠️ **API 할당량(Quota) 초과 안내**\n\nGemini API의 무료 할당량을 모두 소진하셨거나, 너무 짧은 시간에 많은 요청이 발생했습니다. 잠시 대기 후 다시 시도해 보시거나, 청구(Billing)가 설정된 다른 API 키를 등록해 주세요."
        elif "api_key" in error_msg or "unauthenticated" in error_msg or "valueerror" in error_msg:
            return "⚠️ **API 키 오류**\n\n유효하지 않은 API 키이거나 설정되지 않았습니다. 좌측 사이드바에서 정확한 Gemini API 키를 다시 입력해 주세요."
        return f"인사이트 생성 중 오류가 발생했습니다: {str(e)}"

def suggest_scale_grouping(columns, api_key=None):
    """변수명 목록을 받아 의미론적으로 묶일 수 있는 척도 그룹을 JSON으로 반환합니다."""
    try:
        client = get_client(api_key)
        prompt = f"""
당신은 설문조사 및 데이터 전처리 전문가입니다.
아래의 데이터 컬럼명 리스트를 보고, 동일한 심리검사나 설문척도(Scale)의 하위 문항들로 강하게 의심되는 항목들을 찾아 그룹으로 묶어주세요.

[규칙]
1. 접두사/접미사가 유사하거나(예: Q1_1, Q1_2 / 우울1, 우울2) 의미상 명백히 같은 척도인 경우에만 묶으세요.
2. 묶을 항목이 없다면 빈 JSON {{}} 을 반환하세요.
3. 오직 파싱 가능한 순수한 JSON 문자열만 반환하세요. (```json 같은 마크다운 블록 제외)

[변수명 리스트]
{columns}

[출력 예시]
{{
  "우울감": ["우울1", "우울2", "우울3"],
  "직무만족": ["만족_급여", "만족_업무"]
}}
"""
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        text = response.text.strip()
        if text.startswith('```json'):
            text = text[7:]
        if text.startswith('```'):
            text = text[3:]
        if text.endswith('```'):
            text = text[:-3]
            
        groups = json.loads(text.strip())
        return groups, "성공"
    except Exception as e:
        return None, f"그룹핑 제안 실패: {str(e)}"
