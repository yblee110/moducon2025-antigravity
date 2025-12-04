# 🎬 That Scene - Movie Scene Finder

**"그 장면 뭐였지?"**
영화의 제목은 기억나지 않지만, 특정 장면이나 시각적 묘사가 떠오를 때가 있나요?
**That Scene**은 사용자가 묘사한 장면을 AI가 분석하여 해당 영화를 찾아주는 스마트한 검색 서비스입니다.

![Project Screenshot](https://via.placeholder.com/800x400?text=That+Scene+Screenshot)

## ✨ 주요 기능

- **AI 기반 장면 검색**: Google Gemini 2.5 Flash 모델을 활용하여 단순 키워드가 아닌, 문맥과 묘사를 이해하고 영화를 추론합니다.
- **영화 정보 제공**: TMDB API와 연동하여 정확한 영화 제목, 포스터, 개봉일 정보를 제공합니다.
- **몰입형 UI**: 영화관을 연상시키는 다크 모드와 Glassmorphism 디자인으로 시각적 즐거움을 더했습니다.

## 🛠 기술 스택 (Tech Stack)

### Frontend
- **Core**: HTML5, CSS3, Vanilla JavaScript
- **Styling**: Custom CSS (Flexbox/Grid, CSS Variables, Animations)
- **Hosting**: Firebase Hosting

### Backend & Infrastructure
- **Runtime**: Python 3.13 (Firebase Cloud Functions 2nd Gen)
- **Framework**: Firebase Functions SDK for Python
- **Deployment**: Google Cloud Run

### AI & Data
- **LLM**: Google Gemini API (`gemini-2.5-flash`)
- **Movie Data**: TMDB (The Movie Database) API

## 🚀 설치 및 실행 방법 (Getting Started)

### 1. 사전 준비
- [Node.js](https://nodejs.org/) (Firebase CLI용)
- [Python 3.13](https://www.python.org/)
- Firebase 프로젝트 생성 및 Blaze 요금제(Pay-as-you-go) 활성화 (Cloud Functions 사용 시 필수)
- TMDB API Key 및 Google Gemini API Key 발급

### 2. 프로젝트 클론
```bash
git clone https://github.com/your-username/that-scene.git
cd that-scene
```

### 3. 환경 변수 설정
`functions/.env` 파일을 생성하고 아래 내용을 입력하세요.
```env
TMDB_API_KEY=your_tmdb_api_key
GEMINI_API_KEY=your_gemini_api_key
```

### 4. 의존성 설치
```bash
cd functions
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cd ..
```

### 5. 로컬 실행 (Firebase Emulator)
```bash
npm install -g firebase-tools
firebase emulators:start
```
실행 후 브라우저에서 `http://localhost:5000`으로 접속하여 테스트할 수 있습니다.

### 6. 배포 (Deployment)
```bash
firebase deploy
```
*주의: 배포된 함수는 Cloud Run의 권한 설정(Invoker: allUsers)이 필요할 수 있습니다.*

## 📂 프로젝트 구조

```
moducon2025/
├── public/              # Frontend Static Files
│   ├── index.html       # Main Page
│   ├── style.css        # Styles
│   └── app.js           # Frontend Logic
├── functions/           # Backend (Cloud Functions)
│   ├── main.py          # Search Logic (Gemini + TMDB)
│   └── requirements.txt # Python Dependencies
├── scripts/             # Utility Scripts (Data Ingestion, etc.)
├── firebase.json        # Firebase Configuration
└── README.md            # Project Documentation
```

## 📝 라이선스
This project is open source and available under the [MIT License](LICENSE).
