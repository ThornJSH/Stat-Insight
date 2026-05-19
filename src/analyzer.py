import pandas as pd
import numpy as np
import pingouin as pg
import plotly.express as px
from scipy import stats

def check_assumptions(df, var_x, var_y, paired=False):
    """
    정규성 및 등분산성 가정 검정
    var_x: 집단 변수 (paired=True일 경우 pre_var)
    var_y: 수치형 변수 (paired=True일 경우 post_var)
    """
    df_clean = df[[var_x, var_y]].dropna()
    
    # 1. Normality Check
    if paired:
        diff = df_clean[var_y] - df_clean[var_x]
        data_to_check = {'Difference (Post-Pre)': diff}
    else:
        groups = df_clean[var_x].unique()
        data_to_check = {str(g): df_clean[df_clean[var_x] == g][var_y] for g in groups}
        
    normality_results = []
    is_normal_assumed = True
    
    for g_name, v in data_to_check.items():
        if len(v) < 3:
            continue
            
        skew = v.skew()
        kurt = v.kurtosis()
        stat_sw, p_sw = stats.shapiro(v)
        stat_jb, p_jb = stats.jarque_bera(v)
        
        # Kolmogorov-Smirnov (K-S) test against normal distribution
        # scipy.stats.kstest with estimated params is conservative, but commonly used as a proxy
        # for SPSS-like K-S test when lilliefors isn't explicitly requested, but let's use kstest
        stat_ks, p_ks = stats.kstest(v, 'norm', args=(np.mean(v), np.std(v, ddof=1)))
        
        clt_pass = len(v) >= 30
        skew_kurt_pass = abs(skew) < 2 and abs(kurt) < 7
        stat_pass = p_sw >= 0.05 or p_jb >= 0.05 or p_ks >= 0.05
        
        passed = stat_pass or skew_kurt_pass or clt_pass
        if not passed:
            is_normal_assumed = False
            
        if stat_pass or skew_kurt_pass:
            assum_str = "충족"
        elif clt_pass:
            assum_str = "모수검정 가능(CLT)"
        else:
            assum_str = "위배"
            
        normality_results.append({
            '집단/변수': g_name,
            'N': len(v),
            '왜도(Skew)': round(skew, 3),
            '첨도(Kurt)': round(kurt, 3),
            'K-S p': f"{p_ks:.4f}",
            'Shapiro p': f"{p_sw:.4f}",
            'J-B p': f"{p_jb:.4f}",
            '정규성 가정': assum_str
        })
        
    # 2. Homogeneity of Variance Check (Levene's test)
    is_equal_var = True
    levene_p = None
    if not paired and len(data_to_check) >= 2:
        arrays = [v for v in data_to_check.values()]
        try:
            stat_lev, p_lev = stats.levene(*arrays)
            levene_p = p_lev
            if p_lev < 0.05:
                is_equal_var = False
        except:
            pass

    # Recommendation
    recommendation = ""
    if paired:
        recommendation = "대응표본 t-test" if is_normal_assumed else "Wilcoxon Signed-Rank Test (비모수)"
    else:
        n_groups = len(data_to_check)
        if n_groups == 2:
            if not is_normal_assumed:
                recommendation = "Mann-Whitney U Test (비모수)"
            elif not is_equal_var:
                recommendation = "Welch's t-test (이분산)"
            else:
                recommendation = "Independent t-test (등분산)"
        elif n_groups >= 3:
            if not is_normal_assumed:
                recommendation = "Kruskal-Wallis H Test (비모수)"
            elif not is_equal_var:
                recommendation = "Welch's ANOVA (이분산)"
            else:
                recommendation = "Standard ANOVA (등분산)"
                
    return {
        'normality': pd.DataFrame(normality_results),
        'levene_p': levene_p,
        'is_normal': is_normal_assumed,
        'is_equal_var': is_equal_var,
        'recommended_test': recommendation
    }

def run_group_difference(df, var_x, var_y, paired=False):
    """
    가정 검정 결과에 따라 적절한 검정을 자동으로 수행합니다.
    """
    assumptions = check_assumptions(df, var_x, var_y, paired=paired)
    rec_test = assumptions['recommended_test']
    
    df_clean = df[[var_x, var_y]].dropna()
    res = None
    
    if paired:
        if "Wilcoxon" in rec_test:
            res = pg.wilcoxon(df_clean[var_x], df_clean[var_y])
        else:
            res = pg.ttest(df_clean[var_x], df_clean[var_y], paired=True)
            
        df_melt = df_clean.melt(value_vars=[var_x, var_y], var_name='시점', value_name='값')
        fig = px.box(df_melt, x='시점', y='값', color='시점', title=f"{rec_test} - {var_x} vs {var_y}")
        
    else:
        groups = df_clean[var_x].unique()
        n_groups = len(groups)
        
        if n_groups == 2:
            g1 = df_clean[df_clean[var_x] == groups[0]][var_y]
            g2 = df_clean[df_clean[var_x] == groups[1]][var_y]
            
            if "Mann-Whitney" in rec_test:
                res = pg.mwu(g1, g2)
            elif "Welch" in rec_test:
                res = pg.ttest(g1, g2, correction=True)
            else:
                res = pg.ttest(g1, g2, correction=False)
                
        elif n_groups >= 3:
            if "Kruskal-Wallis" in rec_test:
                res = pg.kruskal(data=df_clean, dv=var_y, between=var_x)
            elif "Welch" in rec_test:
                res = pg.welch_anova(data=df_clean, dv=var_y, between=var_x)
            else:
                res = pg.anova(data=df_clean, dv=var_y, between=var_x)
                
        fig = px.box(df_clean, x=var_x, y=var_y, color=var_x, title=f"{rec_test} - {var_y} by {var_x}")
        
    fig.update_layout(template="plotly_white", margin=dict(l=20, r=20, t=40, b=20))
    return assumptions, res, fig

def run_correlation(df, x_var, y_var):
    df_clean = df[[x_var, y_var]].dropna()
    if len(df_clean) < 3:
        return None, None, "데이터가 부족합니다."
        
    # 상관분석도 정규성에 따라 Pearson/Spearman 분기 가능
    stat_x_sw, px_sw = stats.shapiro(df_clean[x_var])
    stat_y_sw, py_sw = stats.shapiro(df_clean[y_var])
    
    method = 'pearson'
    if px_sw < 0.05 or py_sw < 0.05:
        if len(df_clean) < 30: # n<30이고 정규성 위배 시 spearman
            method = 'spearman'
            
    res = pg.corr(df_clean[x_var], df_clean[y_var], method=method)
    
    fig = px.scatter(df_clean, x=x_var, y=y_var, trendline="ols", 
                     title=f"Correlation ({method}): {x_var} vs {y_var}")
    fig.update_layout(template="plotly_white", margin=dict(l=20, r=20, t=40, b=20))
    
    return {'recommended_test': f"Correlation ({method})"}, res, fig

def run_linear_regression(df, x_vars, y_var):
    if isinstance(x_vars, str):
        x_vars = [x_vars]
    cols = x_vars + [y_var]
    df_clean = df[cols].dropna()
    if len(df_clean) < len(x_vars) + 2:
        return None, None, "데이터가 부족합니다."
        
    res = pg.linear_regression(df_clean[x_vars], df_clean[y_var])
    
    fig = None
    if len(x_vars) == 1:
        fig = px.scatter(df_clean, x=x_vars[0], y=y_var, trendline="ols",
                         title=f"Linear Regression: {x_vars[0]} -> {y_var}")
        fig.update_layout(template="plotly_white", margin=dict(l=20, r=20, t=40, b=20))
        
    return {'recommended_test': "Linear Regression"}, res, fig

def run_ipa(df, var_imp, var_perf):
    """
    IPA (Importance-Performance Analysis) 수행 및 4분면 시각화
    var_imp: 중요도 변수 목록 (혹은 단일 변수)
    var_perf: 실행도(성공도) 변수 목록 (혹은 단일 변수)
    """
    if isinstance(var_imp, str): var_imp = [var_imp]
    if isinstance(var_perf, str): var_perf = [var_perf]
    
    # 여러 문항일 경우 각각의 평균 계산
    results = []
    for i, p in zip(var_imp, var_perf):
        imp_mean = df[i].mean()
        perf_mean = df[p].mean()
        # 라벨 생성 (공통 접두어 제거 등 시도 가능하나 일단 변수명 사용)
        label = i.replace("중요도", "").strip("_ ")
        results.append({'문항': label, '중요도': imp_mean, '실행도': perf_mean})
        
    df_ipa = pd.DataFrame(results)
    
    # 전체 평균 (4분면 기준선)
    total_imp_mean = df_ipa['중요도'].mean()
    total_perf_mean = df_ipa['실행도'].mean()
    
    fig = px.scatter(df_ipa, x='실행도', y='중요도', text='문항', 
                     title="IPA (Importance-Performance Analysis) Matrix")
    
    # 4분면 기준선 추가
    fig.add_hline(y=total_imp_mean, line_dash="dash", line_color="red", annotation_text="중요도 평균")
    fig.add_vline(x=total_perf_mean, line_dash="dash", line_color="blue", annotation_text="실행도 평균")
    
    fig.update_traces(textposition='top center', marker=dict(size=12, color='#2563eb'))
    fig.update_layout(template="plotly_white", margin=dict(l=40, r=40, t=60, b=40))
    
    return {'recommended_test': "IPA Analysis", 'total_imp_avg': total_imp_mean, 'total_perf_avg': total_perf_mean}, df_ipa, fig

def run_logistic_regression(df, x_vars, y_var):
    """
    이분형 로지스틱 회귀분석 수행
    """
    if isinstance(x_vars, str): x_vars = [x_vars]
    df_clean = df[x_vars + [y_var]].dropna()
    
    # 종속변수가 0과 1로 구성되어 있는지 확인 및 변환
    if df_clean[y_var].nunique() != 2:
        return None, None, "로지스틱 회귀분석을 위해 종속변수는 반드시 2개의 고유값(0, 1 등)만 가져야 합니다."
    
    # 문자열일 경우 0, 1로 인코딩
    if not pd.api.types.is_numeric_dtype(df_clean[y_var]):
        df_clean[y_var] = pd.Categorical(df_clean[y_var]).codes
        
    # pingouin의 logistic_regression 사용
    res = pg.logistic_regression(df_clean[x_vars], df_clean[y_var])
    
    # Odds Ratio (Exp(B)) 추가
    res['OR (Odds Ratio)'] = np.exp(res['coef'])
    
    return {'recommended_test': "Logistic Regression (Binary)"}, res, None

def run_mediation(df, x, m, y):
    """
    매개효과 분석 수행 (Bootstrapping 지원)
    """
    df_clean = df[[x, m, y]].dropna()
    # pingouin.mediation_analysis 사용 (부트스트래핑 500회)
    res = pg.mediation_analysis(data=df_clean, x=x, m=m, y=y, alpha=0.05, n_boot=500)
    
    return {'recommended_test': "Mediation Analysis (Bootstrap)"}, res, None

def run_moderation(df, x, w, y):
    """
    조절효과 분석 수행 (독립변수 x 조절변수의 상호작용)
    """
    df_clean = df[[x, w, y]].dropna()
    # 상호작용항 생성 (X * W)
    df_clean['interaction'] = df_clean[x] * df_clean[w]
    res = pg.linear_regression(df_clean[[x, w, 'interaction']], df_clean[y])
    
    # 조절효과 시각화 (조절변수 수준에 따른 회귀선 차이 확인용)
    fig = px.scatter(df_clean, x=x, y=y, color=w, trendline="ols",
                     title=f"Moderation Analysis: {x} * {w} -> {y}")
    fig.update_layout(template="plotly_white")
    
    return {'recommended_test': "Moderation Analysis (Interaction)"}, res, fig

def run_efa(df, items):
    """
    탐색적 요인분석 (EFA) 수행
    """
    from factor_analyzer import FactorAnalyzer
    from factor_analyzer.factor_analyzer import calculate_bartlett_sphericity, calculate_kmo
    
    df_clean = df[items].dropna()
    if len(df_clean) < 10:
        return None, None, "요인분석을 위한 데이터가 충분하지 않습니다."
        
    # KMO 및 Bartlett 검정 (요인분석 적합성)
    _, p_bartlett = calculate_bartlett_sphericity(df_clean)
    _, kmo_model = calculate_kmo(df_clean)
    
    # 요인 수 결정 (고유값 1 이상 기준 - Kaiser Criterion)
    fa_temp = FactorAnalyzer(rotation=None)
    fa_temp.fit(df_clean)
    ev, _ = fa_temp.get_eigenvalues()
    n_factors = sum(ev > 1)
    if n_factors == 0: n_factors = 1
    
    # 본 분석
    fa = FactorAnalyzer(n_factors=n_factors, rotation='varimax')
    fa.fit(df_clean)
    
    # 요인 적재값 테이블
    loadings = pd.DataFrame(fa.loadings_, index=items, columns=[f'Factor {i+1}' for i in range(n_factors)])
    
    return {
        'recommended_test': f"Exploratory Factor Analysis ({n_factors} Factors)",
        'kmo': kmo_model,
        'bartlett_p': p_bartlett,
        'eigenvalues': ev
    }, loadings, None

def run_lca(df, items, n_classes=2):
    """
    잠재계층분석 (LCA) 수행
    """
    from stepmix.stepmix import StepMix
    
    df_clean = df[items].dropna()
    # 사회과학 리커트 척도를 가정하여 continuous(Gaussian) 모델 사용
    model = StepMix(n_components=n_classes, measurement='continuous', random_state=42)
    model.fit(df_clean)
    
    # 각 케이스별 할당된 집단
    labels = model.predict(df_clean)
    df_res = df_clean.copy()
    df_res['LCA_Cluster'] = labels
    
    # 집단별 프로필 (평균)
    profile = df_res.groupby('LCA_Cluster').mean()
    
    # 시각화 (프로필 차트)
    fig = px.line(profile.T, title=f"LCA Group Profiles (Classes={n_classes})", labels={'index': '문항', 'value': '평균 점수', 'LCA_Cluster': '집단'})
    fig.update_layout(template="plotly_white")
    
    return {
        'recommended_test': f"Latent Class Analysis ({n_classes} Classes)",
        'aic': model.aic(df_clean),
        'bic': model.bic(df_clean)
    }, profile, fig

def run_sem(df, model_spec):
    """
    구조방정식 모델링 (SEM) 수행
    model_spec: semopy 형식의 모델 명세 문자열
    """
    import semopy
    
    # semopy는 수치형 데이터만 처리 가능
    df_numeric = df.select_dtypes(include=[np.number]).dropna()
    
    try:
        model = semopy.Model(model_spec)
        model.fit(df_numeric)
        
        # 경로 계수 및 유의성
        inspections = model.inspect()
        
        # 적합도 지수 (Fit Indices)
        stats = semopy.calc_stats(model)
        # 통일성을 위해 DataFrame으로 변환
        df_stats = stats.T
        df_stats.columns = ['Value']
        
        return {
            'recommended_test': "Structural Equation Modeling (SEM)",
            'is_sem': True
        }, inspections, df_stats
    except Exception as e:
        return None, None, f"SEM 분석 중 오류가 발생했습니다: {str(e)}"

def run_survival_analysis(df, duration_col, event_col, group_col=None):
    """
    생존 분석 (Survival Analysis / Event History Analysis)
    """
    from lifelines import KaplanMeierFitter, CoxPHFitter
    
    df_clean = df[[duration_col, event_col]].dropna()
    if group_col:
        df_clean[group_col] = df[group_col]
        df_clean = df_clean.dropna()
        
    kmf = KaplanMeierFitter()
    fig = px.line(title="Survival Curve (Kaplan-Meier)")
    
    if group_col:
        for name, grouped_df in df_clean.groupby(group_col):
            kmf.fit(grouped_df[duration_col], grouped_df[event_col], label=name)
            # Plotly로 수동 변환
            survival_df = kmf.survival_function_
            fig.add_scatter(x=survival_df.index, y=survival_df[name], name=name)
    else:
        kmf.fit(df_clean[duration_col], df_clean[event_col])
        survival_df = kmf.survival_function_
        fig.add_scatter(x=survival_df.index, y=survival_df['KM_estimate'], name="Overall")
        
    fig.update_layout(xaxis_title="Time", yaxis_title="Survival Probability", template="plotly_white")
    
    # 결과 요약 (간단히 kmf의 정보 반환)
    res_summary = pd.DataFrame({
        'Metric': ['Observed Events', 'Censored'],
        'Value': [kmf.event_observed.sum(), len(df_clean) - kmf.event_observed.sum()]
    })
    
    return {'recommended_test': "Survival Analysis (KM)"}, res_summary, fig

def run_panel_analysis(df, id_col, time_col, y_col, x_cols):
    """
    패널 데이터 분석 (Fixed Effects / Random Effects)
    """
    from linearmodels.panel import PanelOLS, RandomEffects
    
    # 데이터셋을 패널 구조로 설정
    df_panel = df.set_index([id_col, time_col])
    
    # Fixed Effects 모델
    model_fe = PanelOLS(df_panel[y_col], df_panel[x_cols], entity_effects=True)
    res_fe = model_fe.fit()
    
    # 결과 추출 (테이블 형태)
    res_df = pd.DataFrame({
        'Parameter': res_fe.params.index,
        'Coefficient': res_fe.params.values,
        'Std.Err': res_fe.std_errors.values,
        't-stat': res_fe.tstats.values,
        'p-val': res_fe.pvalues.values
    })
    
    return {
        'recommended_test': "Panel Data Analysis (Fixed Effects)",
        'r2': res_fe.rsquared
    }, res_df, None

def run_sna_analysis(df, source_col, target_col):
    """
    사회연결망 분석 (SNA)
    """
    import networkx as nx
    
    # 그래프 생성
    G = nx.from_pandas_edgelist(df, source=source_col, target=target_col)
    
    # 지표 계산
    centrality = nx.degree_centrality(G)
    betweenness = nx.betweenness_centrality(G)
    
    res_df = pd.DataFrame({
        'Node': list(centrality.keys()),
        'Degree Centrality': list(centrality.values()),
        'Betweenness Centrality': list(betweenness.values())
    }).sort_values('Degree Centrality', ascending=False)
    
    # 시각화 (NetworkX -> Plotly)
    pos = nx.spring_layout(G)
    edge_x = []
    edge_y = []
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
        
    edge_trace = px.line(x=edge_x, y=edge_y) # 임시 plotly 변환
    # (실제로는 더 복잡한 scatter plot이 필요하지만 일단 SNA 기초 반환)
    
    fig = px.scatter(x=[pos[node][0] for node in G.nodes()], 
                     y=[pos[node][1] for node in G.nodes()], 
                     text=list(G.nodes()), title="Social Network Visualization")
    fig.update_traces(marker=dict(size=15, color='#2563eb'))
    fig.update_layout(template="plotly_white", showlegend=False)
    
    return {
        'recommended_test': "Social Network Analysis (SNA)",
        'nodes': G.number_of_nodes(),
        'edges': G.number_of_edges()
    }, res_df, fig




