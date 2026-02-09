import os
import uuid
from pathlib import Path
from datetime import datetime, UTC
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Query
from bson import ObjectId
from bson.errors import InvalidId
from database import get_collection
from inference import run_inference, SUPPORTED_MODELS
from models import InferenceResponse, InferenceDetail, InferenceListResponse, TopKItem

app = FastAPI(title="VisionCloud API", description="API for image inference and upload")

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {".jpg", ".png"}
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png"}

ALLOWED_MODEL_NAMES = set(SUPPORTED_MODELS.keys())

@app.get("/health")
def health():
    return {"status": "ok"}

def validate_image_file(file: UploadFile) -> None:
    if not file.filename:
        raise HTTPException(status_code=400, detail="파일명이 없습니다.")
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="지원하지 않는 파일 형식입니다.")
    if file.content_type and file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(status_code=400, detail="지원하지 않는 이미지 타입입니다.")

@app.post("/inference", response_model=InferenceResponse)
async def inference(
    file: UploadFile = File(...),
    model_name: str = Form(...),
    top_k: int = Form(default=3),
):
    validate_image_file(file)
    if model_name not in ALLOWED_MODEL_NAMES:
        raise HTTPException(status_code=400, detail="지원하지 않는 모델입니다.")
    if top_k < 1 or top_k > 1000:
        raise HTTPException(status_code=400, detail="top_k는 1 ~ 1000 사이의 값이어야 합니다.")

    ext = Path(file.filename).suffix.lower()
    unique_name = f"{uuid.uuid4().hex}{ext}"
    saved_path = str(UPLOAD_DIR / unique_name)

    contents = await file.read()
    with open(saved_path, "wb") as f:
        f.write(contents)

    try:
        topk_list = run_inference(saved_path, model_name, top_k)
    except Exception as e:
        if os.path.exists(saved_path):
            os.remove(saved_path)
        raise HTTPException(status_code=500, detail=f"추론 실패: {str(e)}")

    doc = {
        "original_filename": file.filename,
        "saved_path": saved_path,
        "model_name": model_name,
        "topk": [{"label": x["label"], "score": x["score"]} for x in topk_list],
        "created_at": datetime.now(UTC).isoformat() + "Z"
    }
    coll = get_collection()
    result = coll.insert_one(doc)
    id_str = str(result.inserted_id)

    return InferenceResponse(
        id=id_str,
        model_name=model_name,
        topk=[TopKItem(label=x["label"], score=x["score"]) for x in topk_list],
    )

@app.get(f"/inference/{id}", response_model=InferenceDetail)
def get_inference(id: str):
    try:
        oid = ObjectId(id)
    except InvalidId:
        raise HTTPException(status_code=404, detail="존재하지 않는 id입니다.")
    coll = get_collection()
    doc = coll.find_one({"_id": oid})
    if not doc:
        raise HTTPException(status_code=404, detail="결과를 찾을 수 없습니다.")
    doc["id"] = str(doc["_id"])
    doc["created_at"] = doc["created_at"] if isinstance(doc["created_at"], str) else doc["created_at"].isoformat()
    return InferenceDetail(**{**doc, "topk": [TopKItem(**x) for x in doc["topk"]]})

@app.get("/inference", response_model=InferenceListResponse)
def list_inference(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=50),
    model_name: str | None = Query(None),
):
    coll = get_collection()
    filt = {}
    if model_name:
        filt["model_name"] = model_name
    total = coll.count_documents(filt)
    cusor = coll.find(filt).sort("created_at", -1).skip(skip).limit(limit)
    items = []
    for doc in cusor:
        doc["id"] = str(doc["_id"])
        doc["created_at"] = doc["created_at"] if isinstance(doc["created_at"], str) else doc["created_at"].isoformat()
        items.append(InferenceDetail(**{**doc, "topk": [TopKItem(**x) for x in doc["topk"]]}))
    
    return InferenceListResponse(items=items, skip=skip, limit=limit, count=total)