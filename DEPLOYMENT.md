# Exam AI 배포 가이드

## 🚀 Render 배포

### 1. Render 계정 생성 및 설정

1. [Render.com](https://render.com)에 가입
2. GitHub 저장소와 연결

### 2. 환경 변수 설정

Render 대시보드에서 다음 환경 변수들을 설정하세요:

#### 필수 환경 변수
```
DJANGO_ENV=production
SECRET_KEY=[자동 생성됨]
DATABASE_URL=[자동 생성됨]
OPENAI_API_KEY=your_openai_api_key_here
GOOGLE_CLIENT_ID=your_google_client_id_here
GOOGLE_CLIENT_SECRET=your_google_client_secret_here
ALLOWED_HOSTS=exam-ai.onrender.com
```

#### 선택적 환경 변수
```
EMAIL_HOST_USER=your_email@gmail.com
EMAIL_HOST_PASSWORD=your_app_password
```

### 3. Google OAuth 설정

1. [Google Cloud Console](https://console.cloud.google.com/)에서 프로젝트 생성
2. OAuth 2.0 클라이언트 ID 생성
3. 승인된 리디렉션 URI에 추가:
   - `https://exam-ai.onrender.com/accounts/google/login/callback/`
4. 클라이언트 ID와 시크릿을 Render 환경 변수에 설정

### 4. OpenAI API 키 설정

1. [OpenAI Platform](https://platform.openai.com/)에서 API 키 생성
2. Render 환경 변수에 `OPENAI_API_KEY` 설정

### 5. 데이터베이스 설정

Render에서 PostgreSQL 데이터베이스가 자동으로 생성됩니다.
`DATABASE_URL`은 자동으로 설정됩니다.

### 6. 배포

1. GitHub에 코드 푸시
2. Render에서 "New Web Service" 선택
3. GitHub 저장소 연결
4. 다음 설정 사용:
   - **Build Command**: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
   - **Start Command**: `gunicorn exam_ai.wsgi:application`
   - **Environment**: `Python 3`

## 🐳 Docker 배포

### 1. Docker 이미지 빌드
```bash
docker build -t exam-ai .
```

### 2. Docker 컨테이너 실행
```bash
docker run -p 8000:8000 \
  -e DJANGO_ENV=production \
  -e SECRET_KEY=your_secret_key \
  -e DATABASE_URL=your_database_url \
  -e OPENAI_API_KEY=your_openai_key \
  -e GOOGLE_CLIENT_ID=your_google_client_id \
  -e GOOGLE_CLIENT_SECRET=your_google_secret \
  exam-ai
```

## 🔧 로컬 프로덕션 테스트

```bash
# 환경 변수 설정
export DJANGO_ENV=production
export SECRET_KEY=your_secret_key
export DATABASE_URL=your_database_url
export OPENAI_API_KEY=your_openai_key
export GOOGLE_CLIENT_ID=your_google_client_id
export GOOGLE_CLIENT_SECRET=your_google_secret

# 정적 파일 수집
python manage.py collectstatic --noinput

# 데이터베이스 마이그레이션
python manage.py migrate

# 서버 실행
gunicorn exam_ai.wsgi:application
```

## 📝 배포 후 확인사항

1. **정적 파일**: CSS, JS 파일이 제대로 로드되는지 확인
2. **데이터베이스**: 관리자 계정 생성 및 데이터 확인
3. **OAuth**: Google 로그인이 정상 작동하는지 확인
4. **AI 기능**: 문제 생성 및 채점이 정상 작동하는지 확인
5. **HTTPS**: SSL 인증서가 제대로 적용되었는지 확인

## 🛠️ 문제 해결

### 정적 파일이 로드되지 않는 경우
```bash
python manage.py collectstatic --noinput
```

### 데이터베이스 오류
```bash
python manage.py migrate
```

### 환경 변수 확인
```bash
python manage.py shell
>>> import os
>>> print(os.environ.get('OPENAI_API_KEY'))
```

## 📊 모니터링

- Render 대시보드에서 로그 확인
- 데이터베이스 사용량 모니터링
- API 사용량 모니터링 (OpenAI)

## 🔒 보안 고려사항

1. **SECRET_KEY**: 강력한 랜덤 키 사용
2. **DEBUG**: 프로덕션에서는 항상 False
3. **HTTPS**: 모든 통신은 HTTPS 사용
4. **API 키**: 환경 변수로만 관리, 코드에 하드코딩 금지
5. **데이터베이스**: 정기적인 백업 설정
