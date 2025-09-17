# 🎓 Exam AI - AI 기반 시험 문제 생성 플랫폼

Django와 OpenAI GPT를 활용한 지능형 시험 문제 생성 및 채점 시스템입니다.

## ✨ 주요 기능

### 🔐 사용자 인증
- **Google OAuth 로그인**: 간편한 소셜 로그인
- **일반 회원가입**: 관리자 승인 후 사용 가능
- **사용자 등급**: Free (10회 제한) / Pro (무제한)

### 📚 문제 생성
- **PDF 업로드**: 여러 PDF 파일 동시 업로드 지원
- **AI 문제 생성**: OpenAI GPT-4를 활용한 지능형 문제 생성
- **다양한 유형**: 객관식, 주관식, O/X 문제
- **난이도 조절**: High, Medium, Low 난이도 선택
- **커스텀 프롬프트**: 교수님 스타일 등 맞춤형 문제 생성
- **문제 개수 조절**: 1-20개 문제 생성 가능

### 🎯 문제 풀이 및 채점
- **실시간 채점**: AI가 답안을 자동 채점
- **상세 피드백**: 각 문제별 맞춤형 피드백 제공
- **학습 분석**: 약한 부분 식별 및 학습 가이드
- **결과 저장**: 모든 시험 결과 히스토리 관리

### 👨‍💼 관리자 기능
- **사용자 관리**: 회원 승인, 등급 변경
- **토큰 관리**: Free 사용자 생성 횟수 조절
- **시스템 모니터링**: 사용 현황 및 통계

## 🚀 빠른 시작

### 로컬 개발 환경 설정

1. **저장소 클론**
```bash
git clone https://github.com/yourusername/exam-ai.git
cd exam-ai
```

2. **가상환경 생성 및 활성화**
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
```

3. **의존성 설치**
```bash
pip install -r requirements.txt
```

4. **환경 변수 설정**
```bash
cp .env.example .env
# .env 파일을 편집하여 API 키 설정
```

5. **데이터베이스 설정**
```bash
python manage.py migrate
python manage.py createsuperuser
```

6. **서버 실행**
```bash
python manage.py runserver
```

7. **브라우저에서 접속**
```
http://localhost:8000
```

### 프로덕션 배포

자세한 배포 가이드는 [DEPLOYMENT.md](DEPLOYMENT.md)를 참조하세요.

## 🛠️ 기술 스택

### Backend
- **Django 5.0**: 웹 프레임워크
- **PostgreSQL**: 프로덕션 데이터베이스
- **SQLite**: 개발 데이터베이스
- **Django Allauth**: 소셜 로그인
- **Gunicorn**: WSGI 서버

### AI & ML
- **OpenAI GPT-4**: 문제 생성 및 채점
- **PyMuPDF**: PDF 텍스트 추출

### Frontend
- **HTML5/CSS3**: 반응형 UI
- **JavaScript**: 동적 인터랙션
- **Bootstrap**: UI 컴포넌트

### DevOps
- **Docker**: 컨테이너화
- **Render**: 클라우드 배포
- **Whitenoise**: 정적 파일 서빙

## 📁 프로젝트 구조

```
exam_ai/
├── accounts/              # 사용자 인증 앱
├── quizzes/              # 문제 생성 및 채점 앱
├── templates/            # HTML 템플릿
├── static/              # CSS, JS, 이미지
├── media/               # 업로드된 파일
├── exam_ai/             # 프로젝트 설정
├── requirements.txt     # Python 의존성
├── Dockerfile          # Docker 설정
├── render.yaml         # Render 배포 설정
└── DEPLOYMENT.md       # 배포 가이드
```

## 🔧 환경 변수

### 필수 변수
```env
SECRET_KEY=your_django_secret_key
OPENAI_API_KEY=your_openai_api_key
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
```

### 선택적 변수
```env
DEBUG=True
DATABASE_URL=postgresql://user:password@host:port/dbname
EMAIL_HOST_USER=your_email@gmail.com
EMAIL_HOST_PASSWORD=your_app_password
```

## 📊 사용법

### 1. 회원가입 및 로그인
- Google 계정으로 간편 로그인
- 또는 이메일로 회원가입 (관리자 승인 필요)

### 2. 문제 생성
1. PDF 파일 업로드
2. 문제 유형 및 난이도 선택
3. 문제 개수 설정 (Free: 최대 10개)
4. 커스텀 프롬프트 입력 (선택)
5. "문제 생성" 버튼 클릭

### 3. 문제 풀이
1. 생성된 문제 확인
2. 답안 입력 (객관식/주관식/OX)
3. "답안 제출하기" 버튼 클릭

### 4. 결과 확인
1. 채점 결과 및 피드백 확인
2. 모범답안 및 키워드 학습
3. 약한 부분 분석 및 개선 방향 제시

## 🤝 기여하기

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다. 자세한 내용은 `LICENSE` 파일을 참조하세요.

## 📞 지원

문제가 있거나 질문이 있으시면 이슈를 생성해 주세요.

## 🙏 감사의 말

- OpenAI GPT-4 API
- Django 커뮤니티
- Render 플랫폼
- 모든 오픈소스 기여자들

---

**Exam AI**로 더 효과적인 학습을 시작하세요! 🚀
