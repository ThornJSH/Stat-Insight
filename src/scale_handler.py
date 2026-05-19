import pandas as pd
import numpy as np
import pingouin as pg

def detect_reverse_items(df, scale_items):
    """
    주어진 척도 문항들 간의 상관관계 행렬을 분석하여,
    나머지 문항들과 전반적으로 강한 음(-)의 상관을 보이는 문항을 역문항(Reverse-coded) 후보로 탐지합니다.
    """
    if len(scale_items) < 2:
        return {item: False for item in scale_items}
        
    df_clean = df[scale_items].copy().dropna()
    if len(df_clean) < 3:
        return {item: False for item in scale_items}
        
    # 문자열/범주형 데이터를 숫자형 코드로 변환
    for col in df_clean.columns:
        if not pd.api.types.is_numeric_dtype(df_clean[col]):
            df_clean[col] = df_clean[col].astype('category').cat.codes
        
    # 상관관계 행렬 계산
    corr_matrix = df_clean.corr()
    
    reverse_candidates = {}
    
    for item in scale_items:
        # 자기 자신을 제외한 다른 문항들과의 상관계수 평균
        other_items = [i for i in scale_items if i != item]
        avg_corr = corr_matrix.loc[item, other_items].mean()
        
        # 다른 문항들과 평균적으로 음수 상관관계를 가지면 역문항으로 강력히 의심
        if avg_corr < -0.1:
            reverse_candidates[item] = True
        else:
            reverse_candidates[item] = False
            
    return reverse_candidates

def calculate_reliability_and_transform(df, scale_items, reverse_info, method='mean'):
    """
    역문항 처리를 적용한 뒤 Cronbach's Alpha를 계산하고, 평균 또는 합계 점수를 산출합니다.
    reverse_info: {변수명: 역채점_여부(True/False)}
    method: 'mean' 또는 'sum'
    """
    df_scale = df[scale_items].copy()
    
    # 척도 통합을 위해 모든 문항을 숫자형으로 변환
    for col in df_scale.columns:
        if not pd.api.types.is_numeric_dtype(df_scale[col]):
            # pandas category dtype일 경우 SPSS 등에서 지정한 순서를 따르며, object일 경우 알파벳/가나다 순서로 코딩됨
            df_scale[col] = df_scale[col].astype('category').cat.codes
            
    for item, is_reverse in reverse_info.items():
        if is_reverse:
            # 역채점: (최대값 + 최소값) - 원래값
            # 주의: 데이터에 있는 최대/최소값이 아니라 척도의 이론적 최대/최소가 원칙이나,
            # 자동화를 위해 데이터의 최대/최소를 사용합니다. 극단치가 없다면 대체로 잘 작동합니다.
            col_max = df_scale[item].max()
            col_min = df_scale[item].min()
            df_scale[item] = (col_max + col_min) - df_scale[item]
            
    # 결측치가 하나라도 있는 행은 제외하고 신뢰도 계산 (Listwise deletion)
    df_clean = df_scale.dropna()
    
    alpha_val = 0.0
    if len(df_clean) > 3 and len(scale_items) >= 2:
        try:
            alpha_tuple = pg.cronbach_alpha(data=df_clean)
            alpha_val = alpha_tuple[0]
        except:
            pass
            
    # 파생 변수 계산 (결측치는 무시하고 계산할지, NaN으로 둘지 결정)
    # 여기서는 결측치가 있는 행의 파생변수는 NaN으로 두는 것이 안전함 (skipna=False)
    if method == 'sum':
        combined_score = df_scale.sum(axis=1, skipna=False)
    else:
        combined_score = df_scale.mean(axis=1, skipna=False)
        
    return combined_score, alpha_val
