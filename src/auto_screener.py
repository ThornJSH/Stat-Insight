import pandas as pd
import numpy as np
import pingouin as pg

def run_auto_screening(df, var_classes):
    """
    변수 분류 정보를 바탕으로 가능한 통계 분석 조합을 전수조사하고 유의미한(p<0.05) 결과만 반환합니다.
    수백 개의 차트를 그리지 않도록 p-value와 효과크기 계산에만 집중하여 속도를 최적화합니다.
    """
    continuous_vars = var_classes.get('연속형 (수치형)', [])
    categorical_vars = var_classes.get('범주형 (명목/순서/이분)', [])
    
    significant_results = []
    total_tests = 0
    
    # 1. 연속형 vs 연속형 (상관 분석)
    if len(continuous_vars) >= 2:
        for i in range(len(continuous_vars)):
            for j in range(i + 1, len(continuous_vars)):
                var1 = continuous_vars[i]
                var2 = continuous_vars[j]
                
                df_clean = df[[var1, var2]].dropna()
                if len(df_clean) < 5: continue
                
                total_tests += 1
                try:
                    res = pg.corr(df_clean[var1], df_clean[var2], method='pearson')
                    p_val = res['p_val'].iloc[0]
                    if p_val < 0.05:
                        r_val = res['r'].iloc[0]
                        significant_results.append({
                            '분석 유형': '상관 분석',
                            '변수 1 (X)': var1,
                            '변수 2 (Y)': var2,
                            '검정 기법': 'Pearson Correlation',
                            '통계량': f"r = {r_val:.3f}",
                            'p-value': p_val,
                            '효과 크기 (절대값)': abs(r_val)
                        })
                except:
                    pass
                    
                # 연속형 vs 연속형: 평균 차이 검증 (대응표본 t-test)
                # 아무 변수나 짝지어 대응표본 검정을 하는 것은 통계적으로 부적절하므로, 
                # 변수명에 '사전/사후', 'pre/post', '1차/2차' 등 쌍을 이루는 키워드가 있을 때만 시도합니다.
                is_pair = False
                pair_keywords = [('사전', '사후'), ('pre', 'post'), ('1차', '2차'), ('base', 'follow')]
                v1_lower, v2_lower = var1.lower(), var2.lower()
                for k1, k2 in pair_keywords:
                    if (k1 in v1_lower and k2 in v2_lower) or (k1 in v2_lower and k2 in v1_lower):
                        is_pair = True
                        break
                
                if is_pair:
                    total_tests += 1
                    try:
                        res_paired = pg.ttest(df_clean[var1], df_clean[var2], paired=True)
                        p_val_paired = res_paired['p_val'].iloc[0]
                        if p_val_paired < 0.05:
                            d_val = res_paired['cohen_d'].iloc[0]
                            significant_results.append({
                                '분석 유형': '대응표본 차이',
                                '변수 1 (X)': var1,
                                '변수 2 (Y)': var2,
                                '검정 기법': 'Paired t-test',
                                '통계량': f"t = {res_paired['T'].iloc[0]:.3f}",
                                'p-value': p_val_paired,
                                '효과 크기 (절대값)': abs(d_val)
                            })
                    except:
                        pass

    # 2. 범주형 vs 연속형 (집단 차이 분석)
    for cat_var in categorical_vars:
        for cont_var in continuous_vars:
            df_clean = df[[cat_var, cont_var]].dropna()
            if len(df_clean) < 5: continue
            
            groups = df_clean[cat_var].unique()
            n_groups = len(groups)
            
            # 그룹이 1개이거나 10개 초과(사실상 ID에 가까움)면 생략
            if n_groups < 2 or n_groups > 10:
                continue
                
            try:
                if n_groups == 2:
                    g1 = df_clean[df_clean[cat_var] == groups[0]][cont_var]
                    g2 = df_clean[df_clean[cat_var] == groups[1]][cont_var]
                    if len(g1) < 2 or len(g2) < 2: continue
                    
                    total_tests += 1
                    # 스크리닝 목적이므로 보수적이고 강건한 Welch's t-test를 기본 사용
                    res = pg.ttest(g1, g2, correction=True)
                    p_val = res['p_val'].iloc[0]
                    
                    if p_val < 0.05:
                        d_val = res['cohen_d'].iloc[0]
                        significant_results.append({
                            '분석 유형': '집단 차이',
                            '변수 1 (X)': cat_var,
                            '변수 2 (Y)': cont_var,
                            '검정 기법': "Welch's t-test",
                            '통계량': f"t = {res['T'].iloc[0]:.3f}",
                            'p-value': p_val,
                            '효과 크기 (절대값)': abs(d_val)
                        })
                else: # 3개 이상 그룹
                    total_tests += 1
                    res = pg.welch_anova(data=df_clean, dv=cont_var, between=cat_var)
                    p_val = res['p_unc'].iloc[0]
                    
                    if p_val < 0.05:
                        eta_val = res['np2'].iloc[0]
                        significant_results.append({
                            '분석 유형': '집단 차이',
                            '변수 1 (X)': cat_var,
                            '변수 2 (Y)': cont_var,
                            '검정 기법': "Welch's ANOVA",
                            '통계량': f"F = {res['F'].iloc[0]:.3f}",
                            'p-value': p_val,
                            '효과 크기 (절대값)': abs(eta_val)
                        })
            except:
                pass
                
    df_results = pd.DataFrame(significant_results)
    if not df_results.empty:
        # 효과 크기(절대값) 내림차순, 그 다음 p-value 오름차순 정렬
        df_results = df_results.sort_values(by=['효과 크기 (절대값)', 'p-value'], ascending=[False, True]).reset_index(drop=True)
        # 포맷팅
        df_results['p-value'] = df_results['p-value'].apply(lambda x: "< .001" if x < 0.001 else f"{x:.3f}")
        df_results['효과 크기 (절대값)'] = df_results['효과 크기 (절대값)'].round(3)
        
    return df_results, total_tests
