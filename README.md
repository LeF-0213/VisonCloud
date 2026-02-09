# VisionCloud

이미지 업로드 → 사전학습 CV 모델 추론 → MongoDB 저장 → 결과 조회 API

## 기술 스택

- FastAPI
- MongoDB (pymongo)
- PyTorch + torchvision (resnet18, resnet50, mobilenet_v3_small, efficientnet_b0)
- Pillow

---

## 실행 방법

1. **가상환경 활성화**
   ```bash
   cd VisionCloud
   source venv/bin/activate   # Windows: venv\Scripts\activate
   ```

2. **의존성 설치** (최초 1회)
   ```bash
   pip install -r requirements.txt
   ```

3. **환경 변수 설정**  
   프로젝트 루트에 `.env` 파일 생성:
   ```
   MONGO_URL=mongodb+srv://...
   DB_NAME=vision_exam
   COLLECTION_NAME=inference_results
   ```

4. **서버 실행**
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

5. **Swagger에서 테스트**  
   브라우저에서 http://localhost:8000/docs 접속

---

## API 설명

| 메서드 | 경로 | 설명 |
|--------|------|------|
| GET | /health | 서버 상태 확인 |
| POST | /inference | 이미지 업로드 + 추론 + DB 저장 |
| GET | /inference | 결과 목록 조회 (페이징, model_name 필터) |
| GET | /inference/{id} | 결과 단건 조회 |

### GET /health
- **응답:** `{"status": "ok"}`

### POST /inference
- **Content-Type:** multipart/form-data
- **파라미터**
  - `file`: 이미지 파일 (jpg, png)
  - `model_name`: resnet18 | resnet50 | mobilenet_v3_small | efficientnet_b0
  - `top_k`: 정수 (기본 3, 1~1000)
- **응답 예시**
  ```json
  {
    "id": "65f...",
    "model_name": "resnet18",
    "topk": [
      {"label": "tabby", "score": 0.87},
      {"label": "tiger cat", "score": 0.08},
      {"label": "Egyptian cat", "score": 0.03}
    ]
  }
  ```

### GET /inference/{id}
- **경로:** `id` = MongoDB ObjectId 문자열
- **응답:** 해당 문서 전체 (id, original_filename, saved_path, model_name, topk, created_at)
- **에러:** 존재하지 않으면 404

### GET /inference (목록)
- **Query**
  - `skip`: 기본 0
  - `limit`: 기본 10, 최대 50
  - `model_name`: 선택 (필터)
- **응답 예시**
  ```json
  {
    "items": [...],
    "skip": 0,
    "limit": 10,
    "count": 37
  }
  ```

---

## MongoDB 스키마

- **DB 이름:** vision_exam  
- **Collection 이름:** inference_results  

![mongodb](./uploads/mongodb.png)

| 필드 | 타입 | 설명 |
|------|------|------|
| _id | ObjectId | MongoDB 자동 생성 |
| original_filename | string | 원본 파일명 |
| saved_path | string | 서버 저장 경로 (uploads/...) |
| model_name | string | 사용한 모델명 |
| topk | array | Top-K 결과 목록 |
| created_at | string (ISO 8601) | 저장 시간 |

**topk 요소**
```json
{"label": "Border collie", "score": 0.6813}
```

---

## 실행 화면

### 사용 이미지
<img src="./uploads/0e62f752b6a64e20b79e116ab464fcae.jpg" height="200">

### Resnet18

1. **POST /inference** — 이미지 업로드/추론/저장 성공 (200, id·model_name·topk 포함 응답)
![resnet18-border](./uploads/post-inference-resnet18.png)
2. **GET /inference/{id}** — 위에서 받은 `id`로 단건 조회 성공 (200)
![resnet18-border](./uploads/get-inference-id-resnet18.png)
3. **GET /inference** — 목록 조회 성공 (200, items·skip·limit·count 포함)
![resnet18-border](./uploads/get-inference-resnet18-1.png)
![resnet18-border](./uploads/get-inference-resnet18-2.png)

### Resnet50

1. **POST /inference** — 이미지 업로드/추론/저장 성공 (200, id·model_name·topk 포함 응답)
![resnet50-border](./uploads/post-inference-resnet50.png)
2. **GET /inference/{id}** — 위에서 받은 `id`로 단건 조회 성공 (200)
![resnet50-border](./uploads/get-inference-id-resnet50.png)
3. **GET /inference** — 목록 조회 성공 (200, items·skip·limit·count 포함)
![resnet50-border](./uploads/get-inference-resnet50-1.png)
![resnet50-border](./uploads/get-inference-resnet50-2.png)