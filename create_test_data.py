import pandas as pd
import numpy as np

# 데이터 크기 설정
n = 200
np.random.seed(42)

# 1. 인구통계 변수
gender = np.random.choice(['남성', '여성'], n)
age = np.random.randint(20, 70, n)
income = np.random.randint(100, 800, n)
employed = np.random.choice([0, 1], n, p=[0.3, 0.7])

# 2. 리커트 척도 (1-5점) 생성 (상관관계 부여)
# 잠재변수 생성
self_esteem_latent = np.random.normal(3.5, 0.8, n)
social_support_latent = 0.5 * self_esteem_latent + np.random.normal(0, 0.5, n)
life_sat_latent = 0.4 * self_esteem_latent + 0.5 * social_support_latent + np.random.normal(0, 0.4, n)

def to_likert(latent):
    return np.clip(np.round(latent), 1, 5).astype(int)

# 자아존중감 문항 (3문항)
se1 = to_likert(self_esteem_latent + np.random.normal(0, 0.3, n))
se2 = to_likert(self_esteem_latent + np.random.normal(0, 0.3, n))
se3 = to_likert(6 - self_esteem_latent + np.random.normal(0, 0.3, n)) # 역문항 의도

# 사회적지지 문항 (3문항)
ss1 = to_likert(social_support_latent + np.random.normal(0, 0.3, n))
ss2 = to_likert(social_support_latent + np.random.normal(0, 0.3, n))
ss3 = to_likert(social_support_latent + np.random.normal(0, 0.3, n))

# 삶의만족도 문항 (3문항)
ls1 = to_likert(life_sat_latent + np.random.normal(0, 0.3, n))
ls2 = to_likert(life_sat_latent + np.random.normal(0, 0.3, n))
ls3 = to_likert(life_sat_latent + np.random.normal(0, 0.3, n))

# 3. IPA용 문항 (중요도 vs 실행도)
imp_service = np.random.randint(3, 6, n)
perf_service = np.random.randint(2, 5, n)
imp_facility = np.random.randint(4, 6, n)
perf_facility = np.random.randint(1, 4, n) # 중점개선 의도

# 데이터프레임 결합
df = pd.DataFrame({
    'ID': range(1, n+1),
    '성별': gender,
    '연령': age,
    '월소득': income,
    '취업여부': employed,
    '자아존중감1': se1,
    '자아존중감2': se2,
    '자아존중감3_역': se3,
    '사회적지지1': ss1,
    '사회적지지2': ss2,
    '사회적지지3': ss3,
    '삶의만족도1': ls1,
    '삶의만족도2': ls2,
    '삶의만족도3': ls3,
    '서비스중요도': imp_service,
    '서비스실행도': perf_service,
    '시설중요도': imp_facility,
    '시설실행도': perf_facility
})

# CSV 저장
df.to_csv('test_data.csv', index=False, encoding='utf-8-sig')
print("✅ test_data.csv 생성 완료!")
