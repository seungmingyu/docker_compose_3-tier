# FoodMate — LLM 기반 맞춤형 메뉴 추천 서비스

사용자의 최근 식사 기록을 기반으로 LLM이 오늘의 메뉴를 추천해주는 웹 서비스입니다.  
Docker Compose를 사용하여 Presentation / Application / Data 3개의 계층으로 분리하여 구성하였습니다.

---

## 기술 스택

| 분류 | 기술 |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | FastAPI (Python 3.11) |
| Database | MySQL 8.0 |
| 인프라 | Docker, Docker Compose, Nginx |

---

## 프로젝트 구조

```
docker-compose_3-tier/
├── frontend/
│   ├── Dockerfile
│   ├── index.html
│   ├── login.html
│   ├── dashboard.html
│   └── api.js
├── backend/
│   ├── Dockerfile
│   ├── main.py
│   ├── requirements.txt
│   └── app/
│       ├── core/database.py
│       ├── models/user.py
│       ├── routers/
│       │   ├── auth_router.py
│       │   ├── meal_router.py
│       │   └── recommend_router.py
│       ├── schemas/user_schema.py
│       └── services/gemini.py
├── initdb/
│   └── init.sql
├── nginx.conf
└── docker-compose.yml
```

---

## 3-Tier 아키텍처

### Presentation Tier

**컨테이너:** frontend  
**이미지:** nginx:alpine

nginx와 HTML, CSS, JS가 포함된 컨테이너입니다. 사용자가 HTTP 요청을 80포트로 보내면 컨테이너의 80포트의 nginx로 요청이 전달됩니다. nginx는 `/api`로 시작되는 요청이면 backend 컨테이너의 8000포트로 요청을 전달하고, 그 외 요청이면 정적 파일을 브라우저로 서빙하는 역할을 합니다.

주요 설정은 nginx:alpine 이미지를 사용하였고 각 정적 파일들은 `/usr/share/nginx/html/`로 COPY하였습니다.

---

### Application Tier

**컨테이너:** backend  
**이미지:** python:3.11-slim

FastAPI를 사용하여 백엔드 컨테이너를 구성하였습니다. 8000 컨테이너 포트로 요청을 받게 되면 해당 요청을 처리하여 JSON으로 응답합니다. DB 접근이 필요할 때는 Data Tier 3306포트로 요청을 보냅니다.

주요 기능으로는 로그인, 회원가입 관리, 세션 검사, LLM 음식 추천이 있습니다. 이미지는 python:3.11-slim을 사용하였고 이미지 생성 시 requirements.txt 설치, 컨테이너 실행 시 uvicorn 실행 명령어가 실행됩니다.

---

### Data Tier

**컨테이너:** db  
**이미지:** mysql:8.0

이미지는 mysql:8.0을 사용하였고 컨테이너 실행 시 init.sql을 통해 사용자 정보 테이블, 사용자 음식 테이블이 생성되도록 하였습니다.

사용자 정보 테이블에는 기본키, 이메일, 비밀번호, 사용자 이름이 있고 음식 테이블에는 기본키, 외래키, 음식 이름, 음식을 먹은 시간대 등이 있습니다.

---

## 흐름도

```
사용자 브라우저
      │
      │ HTTP 요청 (포트 80)
      ▼
┌─────────────────────────────────────┐
│         frontend 컨테이너           │  ← Presentation Tier
│           Nginx (포트 80)           │
│                                     │
│  /api/ 요청 → backend으로 전달      │
│  그 외 요청 → 정적 파일 서빙        │
└──────────────┬──────────────────────┘
               │ /api/ 요청 전달 (포트 8000)
               │ frontend 네트워크
               ▼
┌─────────────────────────────────────┐
│         backend 컨테이너            │  ← Application Tier
│          FastAPI (포트 8000)        │
│                                     │
│  /api/auth/        → 인증 처리      │
│  /api/meals        → 식사 기록 CRUD │
│  /api/recommendations → LLM 추천   │
└──────────────┬──────────────────────┘
               │ SQL 쿼리 (포트 3306)
               │ backend 네트워크
               ▼
┌─────────────────────────────────────┐
│           db 컨테이너               │  ← Data Tier
│           MySQL (포트 3306)         │
│                                     │
│  users 테이블  → 사용자 정보        │
│  meals 테이블  → 식사 기록          │
└─────────────────────────────────────┘
```

---

## 각 컨테이너 역할

| 컨테이너 | 이미지 | 역할 | Tier |
|---|---|---|---|
| frontend | nginx:alpine | 정적 파일 서빙, Reverse Proxy | Presentation |
| backend | python:3.11-slim | REST API, 비즈니스 로직, 인증 | Application |
| db | mysql:8.0 | 데이터 저장 및 관리 | Data |

---

## 컨테이너 간 연결 방식

Docker Compose 설정의 networks에 `frontend`, `backend`라는 두 네트워크를 생성하였습니다.

- frontend 컨테이너 → `frontend` 네트워크
- backend 컨테이너 → `frontend`, `backend` 네트워크
- db 컨테이너 → `backend` 네트워크

이를 통해 frontend 컨테이너와 backend 컨테이너, backend 컨테이너와 db 컨테이너끼리 통신 가능하도록 하였습니다. frontend 컨테이너는 `frontend` 네트워크에만 속해 있어 db 컨테이너에 직접 접근할 수 없습니다.

```
브라우저
  │
  ▼
frontend 컨테이너 ── frontend 네트워크 ── backend 컨테이너 ── backend 네트워크 ── db 컨테이너
```

| 통신 | 네트워크 | 방식 |
|---|---|---|
| 브라우저 → Nginx | 외부 | 포트 80 |
| Nginx → FastAPI | frontend | backend:8000 |
| FastAPI → MySQL | backend | db:3306 |

---

## 사용 포트

| 컨테이너 | 내부 포트 | 외부 포트 | 접근 범위 |
|---|---|---|---|
| frontend (Nginx) | 80 | 80 | 외부 접근 가능 |
| backend (FastAPI) | 8000 | 미노출 | 내부 통신만 |
| db (MySQL) | 3306 | 미노출 | 내부 통신만 |

외부에 노출되는 포트는 Nginx의 80번 하나입니다. 백엔드와 DB는 외부에서 직접 접근할 수 없고 컨테이너 내부 네트워크를 통해서만 통신합니다.

---

## 주요 설정

### nginx.conf

```nginx
upstream backend {
  server backend:8000;
}

location /api/ {
  proxy_pass http://backend;
  proxy_set_header Host $host;
  proxy_set_header X-Real-IP $remote_addr;
}

location / {
  root /usr/share/nginx/html;
  index index.html;
  try_files $uri $uri/ /index.html;
}
```

`upstream backend`는 백엔드 서버 주소를 별명으로 정의하는 블록입니다. Docker 네트워크에서는 IP 대신 컨테이너 이름으로 통신할 수 있어 `backend:8000`으로 지정하였습니다.

---

### frontend Dockerfile

```dockerfile
FROM nginx:alpine
COPY ./index.html /usr/share/nginx/html/index.html
COPY ./login.html /usr/share/nginx/html/login.html
COPY ./dashboard.html /usr/share/nginx/html/dashboard.html
COPY ./api.js /usr/share/nginx/html/api.js
```

정적 파일들을 nginx 기본 서빙 경로인 `/usr/share/nginx/html/`로 COPY하여 이미지 안에 포함시켰습니다.

---

### backend Dockerfile

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

`WORKDIR /app`으로 컨테이너 내 작업 폴더를 지정하였습니다. requirements.txt를 먼저 COPY하고 패키지를 설치한 뒤 나머지 코드를 COPY하는 방식을 사용하여 코드만 수정했을 때 패키지 설치 레이어는 캐시를 재사용하도록 하였습니다.

---

### 헬스체크 및 실행 순서

MySQL이 완전히 준비된 후 백엔드가 시작되도록 헬스체크를 설정하였습니다. 헬스체크 없이 `depends_on`만 사용하면 MySQL 프로세스가 시작됐어도 실제로 준비되지 않은 상태에서 백엔드가 접속을 시도하여 오류가 발생할 수 있습니다.

```yaml
db:
  healthcheck:
    test: ["CMD", "mysqladmin", "ping", "-h", "localhost", "-u", "user", "-ppass"]
    interval: 5s
    retries: 5

backend:
  depends_on:
    db:
      condition: service_healthy
```


---

## 실행 방법

### 프로젝트 디렉토리에서 docker compose up --build 명령어를 실행하면 docker-compose.yml의 설정내용대로 3개의 컨테이너가 실행되게 됩니다.

