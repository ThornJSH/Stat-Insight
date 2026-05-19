# 📊 Stat-Insight AI: 지능형 학술 통계분석 플랫폼

> **Stat-Insight**는 사회과학, 보건의료, 사회복지 분야의 연구자를 위한 **LLM 기반 지능형 통계분석 및 자동 가설 스크리닝 플랫폼**입니다. 
> 데이터의 정합성 진단부터 척도 재정의, 수천 개의 가설 조합 스크리닝, 고급 통계 모형(SEM, LCA, Mediation 등) 실행 및 논문 표준(APA Style) 표 작성과 AI 해설까지 학술 분석의 전 과정을 지능적으로 자동화합니다.

---

## 🌟 핵심 기능 (Key Features)

### 1. 데이터 진단 및 무결성 검증 (Data Diagnosis)
* 데이터 업로드 즉시 전체 샘플 수, 변수 개수, 결측치 및 중복 데이터를 진단합니다.
* 변수별 기술통계량과 왜도, 첨도를 측정하여 정규성 가정을 검토합니다.

### 2. AI 기반 자동 척도 묶기 & 역문항 탐지 (AI Scaling)
* **AI 척도 제안**: 업로드된 설문 데이터의 변수명 의미를 LLM이 이해하여 동일 척도 문항끼리 그룹화합니다.
* **역문항 탐지**: 문항 간 상관관계 및 신뢰도(Cronbach's Alpha) 시뮬레이션을 통해 역채점이 필요한 문항을 자동으로 찾아내고 척도 평균/합계 변수를 생성합니다.

### 3. AI 변수 역할 분류 (Variable Classification)
* 연속형(매개/조절/종속) 변수와 범주형(통제/독립) 변수를 자동으로 식별하고, 사용자가 임의로 조정할 수 있어 통계 검정법 오용을 방지합니다.

### 4. 대규모 가설 조합 전수 스크리닝 (Auto-Screening)
* 연구자가 변수만 지정하면 수백~수천 개의 가설 경로 조합(t-test, ANOVA, 회귀분석 등)을 에이전트가 전수 조사합니다.
* 통계적으로 유의미한($p < 0.05$) 조합만 추출하고 효과 크기($R^2$, Cohen's $d$, $\eta^2$) 순으로 정렬하여 숨겨진 연구 모델을 발굴합니다.

### 5. 논문 표준(APA) 출력 및 학술적 AI 해석 (APA Tables & AI Briefing)
* 모든 통계 분석 결과는 **국제 표준 학술 양식(APA Style)의 깔끔한 HTML 표**로 자동 생성됩니다.
* LLM이 통계 수치들을 직접 읽고 학술 논문의 '결과 해석' 섹션에 바로 삽입할 수 있는 정제된 논문체 해석 서술을 작성합니다.

### 6. 고급 분석 및 모형 지원 (Advanced Statistics)
* **구조방정식 모델링 (SEM)**: 복잡한 경로 모델을 GUI에서 설계하고 `semopy`를 통해 분석하며, LLM이 문법 작성을 대행합니다.
* **잠재계층분석 (LCA)**: `StepMix`를 활용하여 데이터에 내재된 잠재적인 하위 집단 분류 및 프로파일링을 수행합니다.
* **매개 및 조절효과 분석**: Sobel Test 및 부트스트래핑(Bootstrapping)을 이용한 매개 경로의 간접효과 유의성을 정밀 검증합니다.
* **SNA 및 특수 분석**: 사회연결망 분석(SNA), 생존 분석(SNA/Kaplan-Meier), 패널 분석 등 특수 분야 연구를 모두 포괄합니다.

---

## 📂 프로젝트 구조 및 소스코드 구성 (Project Structure)

프로젝트는 **Streamlit UI**, **백엔드 통계 엔진**, **LLM 통합 에이전트**의 3계층 구조로 깔끔하게 설계되었습니다.

```plaintext
Stat-Insight/
├── app.py                      # 메인 어플리케이션 구동 및 사이드바 내비게이션
├── launcher.py                 # Windows 배포본(Exe) 실행을 위한 백그라운드 런처
├── run.bat                     # 로컬 개발 환경 실행 배치 스크립트
├── make_dist.bat               # Windows 포터블(Embedded Python) 배포본 제작 스크립트
├── requirements.txt            # 파이썬 의존성 패키지 명세
├── create_test_data.py         # 테스트용 무작위 상관관계 설문 데이터 생성 스크립트
├── test_data.csv               # 생성된 데모 데이터셋
├── src/                        # 핵심 비즈니스 로직
│   ├── ai_agent.py             # Gemini 2.5/Flash API 연동 및 학술 브리핑 생성 엔진
│   ├── analyzer.py             # scipy, statsmodels, pingouin 기반 통계 분석 연집 (t/ANOVA/REG/Mediation/LCA/SEM 등)
│   ├── auto_screener.py        # 대규모 경로 자동 검정 및 가설 스크리닝 알고리즘
│   ├── data_handler.py         # SPSS(SAV), Excel, CSV 파일 파싱 및 데이터셋 가공
│   ├── scale_handler.py        # 역문항 코딩 및 신뢰도 분석 모듈
│   ├── session_manager.py      # 사용자 로컬 세션 상태(State) 백업 및 복원 엔진
│   └── ui/                     # 화면 렌더링 컴포넌트
│       ├── upload_step.py      # 데이터 업로드 및 불러오기 UI
│       ├── diagnosis_step.py   # 정밀 탐색 데이터 진단 UI
│       ├── scaling_step.py     # AI 제안 및 역문항 신뢰도 분석 UI
│       ├── classification_step.py # 변수 역할 분류 설정 UI
│       ├── screening_step.py   # AI 자동 가설 스크리닝 시각화 및 브리핑 UI
│       ├── analysis_step.py    # 수동 고급분석 대시보드 (SEM/LCA/IPA/조절/SNA 등) UI
│       └── report_step.py      # 분석 결과 통합 및 리포트 내보내기 UI
```

---

## 🛠️ 기술 스택 (Technology Stack)

* **Frontend / Dashboard**: Streamlit (Premium Card-based Dark Navy/Slate UI)
* **LLM Engine**: Google GenAI SDK (`google-genai`), Gemini 2.5 Flash / Pro
* **Core Analytics**:
  * `pandas`, `numpy`: 데이터 처리 및 수치 연산
  * `pingouin`, `scipy`, `statsmodels`: 기초통계, t-test, ANOVA, 회귀분석, 공분산 분석
  * `semopy`: 구조방정식 모델링 (SEM)
  * `stepmix`: 잠재계층분석 (LCA)
  * `lifelines`, `networkx`, `linearmodels`: 생존분석, 사회연결망분석(SNA), 패널분석
  * `plotly`, `matplotlib`, `seaborn`: 인터랙티브 시각화 차트 갤러리

---

## 💻 시작하기 (Getting Started)

### 개발자 로컬 구동 방법

1. **저장소 클론**
   ```bash
   git clone https://github.com/your-username/Stat-Insight.git
   cd Stat-Insight
   ```

2. **가상환경 구성 및 패키지 설치**
   ```bash
   python -m venv venv
   source venv/Scripts/activate  # Windows
   pip install -r requirements.txt
   ```

3. **데모 데이터 생성 및 실행**
   ```bash
   python create_test_data.py
   streamlit run app.py
   ```
   *또는 간편하게 로컬 루트 폴더에 포함된 `run.bat` 파일을 더블클릭하여 바로 구동할 수 있습니다.*

### Windows 포터블 배포본 빌드 방법

사용자가 파이썬을 따로 설치하지 않아도 실행할 수 있는 **원클릭 포터블 패키지(StatAgent_v1.1)**를 생성하려면:
1. `make_dist.bat` 파일을 실행합니다.
2. 스크립트가 자동으로 Windows용 Embedded Python 3.12를 다운로드하고, 종속성을 내부 폴더(`python_env`)에 구축한 후 런처와 실행 바이너리를 한 번에 패키징합니다.
3. 생성된 `StatAgent_v1.1` 폴더를 Zip 파일로 압축하여 배포합니다.

---

## 📝 라이선스 및 저작권 정보 (License & Copyright)

본 프로젝트는 **GNU General Public License v3.0 (GPL-3.0)** 하에 배포됩니다.

### 중요 라이선스 안내
본 프로젝트는 **`pingouin`**, **`semopy`**, **`stepmix`** 라이선스 요구사항에 따라 **GPL-3.0 라이선스**를 따릅니다.
* **`pingouin`**: GPL-3.0 License (Copyleft)
* **`semopy`**: GPL-3.0 License (Copyleft)
* **`stepmix`**: GPL-3.0 License (Copyleft)
* 이에 따라, 본 소프트웨어를 수정하거나 파생된 저작물을 재배포할 경우 소스코드를 반드시 공개해야 하며, 동일한 GPL-3.0 라이선스로 배포해야 합니다. 학술 연구 목적으로 비상업적 사용을 하거나 개인용으로 사용하는 것은 제한 없이 완전 무료입니다.
