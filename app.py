import os
from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel

from vectordb import VectorStore
from rag_pipeline import build_index, answer_question

app = FastAPI()

UPLOAD_DIR = "data/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# embedding dimension for text-embedding-3-large = 3072
vectordb = VectorStore(dim=384)


class QuestionRequest(BaseModel):
    question: str


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as f:
        f.write(await file.read())

    result = build_index(file_path, vectordb)
    return {"status": "success", "result": result}


@app.post("/ask")
async def ask_question(req: QuestionRequest):
    result = answer_question(req.question, vectordb)
    return {"status": "success", "result": result}
