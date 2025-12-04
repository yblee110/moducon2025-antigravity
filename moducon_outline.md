# 영화 장면을 묘사하면 영화를 찾아주는 어플리케이션 (Movie Scene Finder)

## 어플리케이션 목적
- **"그 장면 뭐였지?" 해결**: 사용자가 영화의 제목은 기억나지 않지만, 특정 장면이나 시각적 묘사(예: "노란 우비를 입은 아이가 종이배를 띄우는 장면")를 입력했을 때 해당 영화를 찾아주는 서비스입니다.
- **Semantic Search**: 단순 키워드 매칭이 아닌, 문맥과 묘사의 의미를 파악하여 검색하는 AI 기반 검색 엔진을 구현합니다.

## 어플리케이션을 만들기 위해서 필요한 기술 스택
### Frontend
- **Core**: HTML5, CSS3, Vanilla JavaScript (가볍고 빠른 데모 구현)
- **Styling**: Vanilla CSS (Flexbox/Grid, CSS Variables for theming)

### Backend & Infrastructure
- **Framework**: Python Flask (API 서버)
- **Deployment**: Firebase Hosting (Frontend) + Firebase Cloud Functions (Backend/API)
- **Database**: Firebase Firestore (영화 메타데이터 및 Vector 저장소)

### AI & Data
- **LLM & Embeddings**: Google Gemini 3 Pro API (텍스트를 벡터로 변환 및 자연어 처리)
- **Movie Data Source**: TMDB API (영화 포스터, 줄거리, 메타데이터 확보)

## 어플리케이션 구현 방안

### 1. 데이터 파이프라인 구축 (Data Ingestion)
1. **영화 데이터 수집**: TMDB API를 통해 인기 영화 또는 명작 영화 리스트를 수집합니다.
2. **장면 묘사 데이터 생성**:
   - 영화의 줄거리(Plot)나 시놉시스를 Gemini에게 제공하여 "주요 장면들에 대한 상세 묘사"를 텍스트로 생성하게 합니다.
   - 예: "이 영화의 주요 시각적 장면 5가지를 상세히 묘사해줘."
3. **임베딩(Embedding) 생성**:
   - 생성된 장면 묘사 텍스트를 Gemini Embedding Model을 사용하여 벡터(Vector) 데이터로 변환합니다.
4. **데이터 저장**:
   - Firestore에 영화 정보와 함께 해당 벡터 값을 저장합니다. (Firestore Vector Search 활용)

### 2. 검색 로직 (Search Logic)
1. 사용자가 텍스트 입력 (예: "비 오는 날 버스 정류장에서 우산을 씌워주는 남자")
2. Backend에서 해당 입력을 Gemini API로 임베딩하여 벡터화.
3. Firestore에서 코사인 유사도(Cosine Similarity)를 기반으로 가장 유사한 장면 벡터를 가진 영화를 검색.
4. 상위 N개의 결과를 Frontend로 반환.

## 어플리케이션 프론트엔드 가이드
- **디자인 컨셉**: **"Cinematic & Immersive"**
  - 영화관에 온 듯한 어두운 배경(Dark Mode)을 기본으로 합니다.
  - 포스터와 이미지가 돋보이도록 UI 요소는 미니멀하게 구성합니다.

- **주요 UI 요소**:
  - **Hero Search**: 화면 중앙에 거대한 검색창을 배치하여 몰입감을 줍니다. (Placeholder: "기억나는 장면을 묘사해보세요...")
  - **Result Cards**: 검색 결과는 영화 포스터와 함께, 사용자의 검색어와 매칭된 "해당 장면 묘사"가 하이라이트되어 보여야 합니다.
  - **Micro-interactions**: 검색 버튼 호버 시의 네온 효과, 결과 로딩 시의 스켈레톤 UI 등 디테일한 애니메이션 추가.