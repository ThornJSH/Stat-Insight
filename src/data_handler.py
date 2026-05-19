import pandas as pd
import numpy as np

def load_data(uploaded_file):
    """업로드된 파일을 pandas DataFrame으로 로드합니다."""
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        elif uploaded_file.name.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(uploaded_file)
        elif uploaded_file.name.endswith('.sav'):
            df = pd.read_spss(uploaded_file)
        else:
            return None, "지원하지 않는 파일 형식입니다. CSV, Excel 또는 SAV 파일을 업로드해 주세요."
        return df, None
    except Exception as e:
        return None, str(e)

def diagnose_data(df):
    """데이터 프레임의 기초 상태를 진단합니다."""
    n_rows = len(df)
    n_cols = len(df.columns)
    n_duplicates = df.duplicated().sum()
    
    col_info = []
    for col in df.columns:
        dtype = str(df[col].dtype)
        n_missing = df[col].isnull().sum()
        missing_rate = (n_missing / n_rows) * 100 if n_rows > 0 else 0
        n_unique = df[col].nunique()
        
        info = {
            '변수명': col,
            '자료형': dtype,
            '결측치 수': n_missing,
            '결측률(%)': round(missing_rate, 2),
            '고유값 수': n_unique
        }
        col_info.append(info)
        
    return {
        'n_rows': n_rows,
        'n_cols': n_cols,
        'n_duplicates': int(n_duplicates),
        'column_info': pd.DataFrame(col_info)
    }

def classify_variables(df):
    """데이터의 각 변수를 연속형, 범주형, 텍스트형, 날짜형 등으로 자동 분류합니다."""
    classes = {
        '연속형 (수치형)': [],
        '범주형 (명목/순서/이분)': [],
        '텍스트형 (기타)': [],
        '날짜/시간형': [],
        'ID/상수형 (분석제외)': []
    }
    
    n_rows = len(df)
    
    for col in df.columns:
        n_unique = df[col].nunique()
        dtype = str(df[col].dtype)
        
        # 날짜형 식별
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            classes['날짜/시간형'].append(col)
            continue
            
        # ID/상수형 식별 (모든 값이 고유하거나, 고유값이 1개인 경우)
        if n_unique == 1 or (n_unique == n_rows and n_rows > 10):
            # ID 패턴 식별 로직 추가 가능
            classes['ID/상수형 (분석제외)'].append(col)
            continue
            
        # 연속형 및 범주형 식별 휴리스틱
        if pd.api.types.is_numeric_dtype(df[col]):
            if n_unique <= 10:  # 고유값이 적은 수치형은 범주형으로 취급할 가능성 농후 (예: 리커트 척도)
                classes['범주형 (명목/순서/이분)'].append(col)
            else:
                classes['연속형 (수치형)'].append(col)
        else:
            if n_unique <= 20: # 고유값이 적은 문자형은 범주형
                classes['범주형 (명목/순서/이분)'].append(col)
            else:
                classes['텍스트형 (기타)'].append(col)
                
    return classes
