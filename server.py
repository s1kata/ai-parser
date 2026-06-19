from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import os
import shutil
from parse import parse_file
from gigachat import GigaChat
import json

app = FastAPI()

# Разрешаем CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

giga = GigaChat(
    credentials="MDE5ZWRmMTAtZDBlYy03MmQxLTk2MzItMzA2ODE1MTY1OGY2OjU3YzUzODVjLTA4OTUtNDNmMC05MjkwLWVlMWMyNTQ3NTQ2OA==",
    verify_ssl_certs=False
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

def analyze_text(text: str) -> dict:
    prompt = f"""
    Ты — юридический аналитик. Извлеки из договора:
    - parties: список сторон
    - amount: сумма в рублях
    - date: дата договора
    - risks: список рисков (до 3 пунктов)

    Ответ верни строго в формате JSON. Без лишнего текста.
    Текст договора:
    {text[:30000]}
    """

    response = giga.chat(
        payload={
            "messages": [
                {"role": "system", "content": "Ты — юридический аналитик. Отвечай только в формате JSON."},
                {"role": "user", "content": prompt}
            ],
            "model": "GigaChat-2"
        }
    )

    try:
        return json.loads(response.choices[0].message.content)
    except json.JSONDecodeError:
        return {
            "parties": "Не удалось извлечь стороны",
            "amount": "Не удалось извлечь сумму",
            "date": "Не удалось извлечь дату",
            "risks": ["Не удалось извлечь риски"]
        }

@app.post("/parse")
async def parse_document(file: UploadFile = File(...)):
    print(f"📥 Получен файл: {file.filename}")

    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    text = parse_file(file_path)
    analysis = analyze_text(text)

    result = {
        "filename": file.filename,
        "text": text,
        "analysis": analysis
    }

    os.remove(file_path)
    return JSONResponse(content=result)

if __name__ == "__main__":
    import uvicorn
    print("🚀 Сервер запускается на http://localhost:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)