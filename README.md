# 🌟 VisionCloud

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-009688?logo=fastapi&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-7.0-47A248?logo=mongodb&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-2.1-EE4C2C?logo=pytorch&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

**이미지 분류 AI 서비스 - 사전학습 CV 모델을 활용한 RESTful API**

[📖 문서](#-api-명세) · [🚀 빠른 시작](#-빠른-시작) · [💾 데이터베이스](#-mongodb-스키마) · [📸 실행 화면](#-실행-화면)

</div>

---

## 📋 개요

사용자가 업로드한 이미지를 **사전학습된 컴퓨터 비전 모델**로 분석하고, 예측 결과를 **MongoDB**에 저장하여 조회할 수 있는 API 서비스입니다.

### ✨ 주요 기능

- 🖼️ 이미지 업로드 및 자동 저장
- 🤖 4가지 사전학습 모델 지원 (ResNet, MobileNet, EfficientNet)
- 🎯 Top-K 예측 결과 생성
- 💾 MongoDB 영구 저장
- 🔍 결과 조회 및 페이징
- 📊 Swagger 자동 문서화

---

## 🛠️ 기술 스택

| 분류 | 기술 |
|------|------|
| **Backend** | FastAPI 0.109 |
| **Database** | MongoDB 7.0 (pymongo) |
| **AI Model** | PyTorch 2.1 + torchvision 0.16 |
| **Supported Models** | ResNet18, ResNet50, MobileNet V3 Small, EfficientNet B0 |
| **Image Processing** | Pillow (PIL) |

---

## 🚀 빠른 시작

### 1️⃣ 환경 설정

```bash
# 프로젝트 클론 및 이동
cd VisionCloud

# 가상환경 생성 및 활성화
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt
```

### 2️⃣ 환경 변수 설정

프로젝트 루트에 `.env` 파일 생성:

```env
MONGO_URL=mongodb+srv://your-connection-string
DB_NAME=vision_exam
COLLECTION_NAME=inference_results
```

### 3️⃣ 서버 실행

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 4️⃣ Swagger UI 접속

브라우저에서 **http://localhost:8000/docs** 열기

---

## 📡 API 명세

### 🔹 Health Check

```http
GET /health
```

**응답 예시**
```json
{
  "status": "ok"
}
```

---

### 🔹 이미지 업로드 & 추론

```http
POST /inference
```

**요청 파라미터** (multipart/form-data)

| 파라미터 | 타입 | 필수 | 설명 |
|----------|------|------|------|
| `file` | File | ✅ | 이미지 파일 (jpg, png) |
| `model_name` | String | ❌ | 모델명 (기본값: resnet18) |
| `top_k` | Integer | ❌ | Top-K 개수 (기본값: 3, 범위: 1-1000) |

**지원 모델**
- `resnet18` (기본값)
- `resnet50`
- `mobilenet_v3_small`
- `efficientnet_b0`

**응답 예시**
```json
{
  "id": "65f1234567890abcdef12345",
  "model_name": "resnet18",
  "topk": [
    {"label": "tabby", "score": 0.8712},
    {"label": "tiger cat", "score": 0.0834},
    {"label": "Egyptian cat", "score": 0.0312}
  ]
}
```

---

### 🔹 결과 단건 조회

```http
GET /inference/{id}
```

**경로 파라미터**
- `id`: MongoDB ObjectId 문자열

**응답 예시**
```json
{
  "id": "65f1234567890abcdef12345",
  "original_filename": "cat.jpg",
  "saved_path": "uploads/a1b2c3d4-e5f6.jpg",
  "model_name": "resnet18",
  "topk": [
    {"label": "tabby", "score": 0.8712}
  ],
  "created_at": "2024-01-15T10:30:00.123456"
}
```

**에러 응답**
- `404 Not Found`: 존재하지 않는 ID

---

### 🔹 결과 목록 조회

```http
GET /inference
```

**쿼리 파라미터**

| 파라미터 | 타입 | 기본값 | 설명 |
|----------|------|--------|------|
| `skip` | Integer | 0 | 건너뛸 문서 수 |
| `limit` | Integer | 10 | 가져올 문서 수 (최대 50) |
| `model_name` | String | - | 모델명 필터 (선택) |

**응답 예시**
```json
{
  "items": [
    {
      "id": "65f123...",
      "original_filename": "dog.jpg",
      "model_name": "resnet50",
      "topk": [...],
      "created_at": "2024-01-15T10:30:00"
    }
  ],
  "skip": 0,
  "limit": 10,
  "count": 37
}
```

---

## 💾 MongoDB 스키마

### 데이터베이스 정보

| 항목 | 값 |
|------|-----|
| **Database** | `vision_exam` |
| **Collection** | `inference_results` |

### Document 구조

| 필드 | 타입 | 설명 |
|------|------|------|
| `_id` | ObjectId | MongoDB 자동 생성 ID |
| `original_filename` | String | 원본 파일명 (예: `cat.jpg`) |
| `saved_path` | String | 서버 저장 경로 (예: `uploads/uuid.jpg`) |
| `model_name` | String | 사용한 모델명 |
| `topk` | Array | Top-K 예측 결과 배열 |
| `created_at` | String | ISO 8601 형식 타임스탬프 |

**topk 배열 요소 구조**
```json
{
  "label": "Border collie",
  "score": 0.6813
}
```

**Document 예시**

![mongodb](./uploads/mongodb.png)

---

## 📸 실행 화면

### 🐕 테스트 이미지

<div align="center">
<img src="./uploads/0e62f752b6a64e20b79e116ab464fcae.jpg" height="300" alt="Border Collie">
</div>

---

### 🔸 ResNet18 모델

#### 📤 POST /inference - 이미지 업로드/추론/저장

![ResNet18 POST](./uploads/post-inference-resnet18.png)

**✅ 성공 (200)** - `id`, `model_name`, `topk` 포함 응답

---

#### 🔍 GET /inference/{id} - 단건 조회

![ResNet18 GET ID](./uploads/get-inference-id-resnet18.png)

**✅ 성공 (200)** - 전체 문서 정보 반환

---

#### 📋 GET /inference - 목록 조회

![ResNet18 GET List 1](./uploads/get-inference-resnet18-1.png)
![ResNet18 GET List 2](./uploads/get-inference-resnet18-2.png)

**✅ 성공 (200)** - `items`, `skip`, `limit`, `count` 포함

---

### 🔸 ResNet50 모델

#### 📤 POST /inference - 이미지 업로드/추론/저장

![ResNet50 POST](./uploads/post-inference-resnet50.png)

**✅ 성공 (200)** - `id`, `model_name`, `topk` 포함 응답

---

#### 🔍 GET /inference/{id} - 단건 조회

![ResNet50 GET ID](./uploads/get-inference-id-resnet50.png)

**✅ 성공 (200)** - 전체 문서 정보 반환

---

#### 📋 GET /inference - 목록 조회

![ResNet50 GET List 1](./uploads/get-inference-resnet50-1.png)
![ResNet50 GET List 2](./uploads/get-inference-resnet50-2.png)

**✅ 성공 (200)** - `items`, `skip`, `limit`, `count` 포함

---

## 📂 프로젝트 구조

```
VisionCloud/
├── main.py              # FastAPI 애플리케이션
├── models.py            # Pydantic 모델
├── database.py          # MongoDB 연결
├── inference.py         # CV 모델 추론
├── requirements.txt     # 의존성
├── .env                 # 환경 변수 (git 제외)
└── uploads/            # 업로드 이미지 저장
```

---

## 🔧 환경 요구사항

- **Python**: 3.10 이상
- **MongoDB**: 4.0 이상
- **디스크 공간**: 최소 2GB (모델 다운로드용)

---

## 🧪 테스트 방법

### Swagger UI 사용

1. 서버 실행 후 http://localhost:8000/docs 접속
2. `POST /inference` 클릭 → "Try it out" 버튼
3. 이미지 파일 업로드 및 파라미터 입력
4. "Execute" 버튼 클릭
5. 응답에서 `id` 복사
6. `GET /inference/{id}`로 결과 확인

### cURL 사용

```bash
# 이미지 업로드
curl -X POST "http://localhost:8000/inference?model_name=resnet18&top_k=3" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/image.jpg"

# 결과 조회
curl -X GET "http://localhost:8000/inference/65f1234567890abcdef12345"

# 목록 조회
curl -X GET "http://localhost:8000/inference?skip=0&limit=10"
```

---

## 🚨 예외 처리

| 상황 | 상태 코드 | 메시지 |
|------|-----------|--------|
| 잘못된 파일 형식 | 400 | "지원하지 않는 파일 형식입니다" |
| 잘못된 모델명 | 400 | "지원하지 않는 모델입니다" |
| 잘못된 ObjectId | 400 | "잘못된 ID 형식입니다" |
| 존재하지 않는 결과 | 404 | "결과를 찾을 수 없습니다" |
| 서버 내부 오류 | 500 | "파일 저장 실패 / 모델 추론 실패 / DB 저장 실패" |