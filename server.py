import os
import shutil
import json
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from parse import parse_file
from gigachat import GigaChat

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

GIGACHAT_CREDENTIALS = os.getenv("GIGACHAT_CREDENTIALS", "")
VERIFY_SSL = os.getenv("GIGACHAT_VERIFY_SSL", "false").lower() == "true"

giga = None
if GIGACHAT_CREDENTIALS:
    giga = GigaChat(credentials=GIGACHAT_CREDENTIALS, verify_ssl_certs=VERIFY_SSL)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

def analyze_text(text: str) -> dict:
    if giga is None:
        return {
            "parties": "—",
            "amount": "—",
            "date": "—",
            "risks": ["GIGACHAT_CREDENTIALS не задан"],
        }

    prompt = f"""
Ты — юридический аналитик. Извлеки из договора:
- parties: список сторон
- amount: сумма в рублях
- date: дата договора
- risks: список рисков (до 3 пунктов)

Верни строго JSON-объект с ключами parties, amount, date, risks.

Текст договора:
{text[:12000]}
"""
    raw = giga.chat(prompt)
    try:
        # SDK может вернуть объект/строку — нормализуем
        content = raw if isinstance(raw, str) else str(raw)
        start = content.find("{")
        end = content.rfind("}")
        if start >= 0 and end > start:
            return json.loads(content[start : end + 1])
    except Exception:
        pass
    return {"parties": "—", "amount": "—", "date": "—", "risks": ["Не удалось разобрать ответ модели"], "raw": str(raw)[:1000]}

@app.post("/parse")
async def parse_endpoint(file: UploadFile = File(...)):
    path = os.path.join(UPLOAD_DIR, file.filename or "upload.bin")
    with open(path, "wb") as out:
        shutil.copyfileobj(file.file, out)

    text = parse_file(path)
    analysis = analyze_text(text if isinstance(text, str) else str(text))
    return JSONResponse({"analysis": analysis, "chars": len(text) if isinstance(text, str) else 0})

@app.get("/health")
def health():
    return {"ok": True, "gigachat": bool(giga)}