import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters
import requests

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
PARSE_URL = os.getenv("PARSE_URL", "http://localhost:8000/parse")

async def start(update: Update, context):
    await update.message.reply_text(
        "📄 Отправь мне файл (PDF, DOCX, Excel) — я извлеку стороны, сумму, дату и риски."
    )

async def handle_file(update: Update, context):
    if not update.message or not update.message.document:
        return

    file = await update.message.document.get_file()
    file_path = f"downloads/{file.file_id}.pdf"
    os.makedirs("downloads", exist_ok=True)
    await file.download_to_drive(file_path)

    await update.message.reply_text("⏳ Анализирую договор...")

    try:
        with open(file_path, "rb") as f:
            response = requests.post(PARSE_URL, files={"file": f}, timeout=120)

        if response.status_code == 200:
            data = response.json()
            analysis = data.get("analysis", {})

            parties = analysis.get("parties", "—")
            amount = analysis.get("amount", "—")
            date = analysis.get("date", "—")
            risks = analysis.get("risks", ["—"])
            if isinstance(risks, list):
                risks_text = "\n".join(f"• {r}" for r in risks)
            else:
                risks_text = str(risks)

            text = (
                f"Стороны: {parties}\n"
                f"Сумма: {amount}\n"
                f"Дата: {date}\n"
                f"Риски:\n{risks_text}"
            )
            await update.message.reply_text(text)
        else:
            await update.message.reply_text(f"Ошибка парсера: HTTP {response.status_code}")
    except Exception as e:
        await update.message.reply_text(f"Ошибка: {e}")

def main():
    if not BOT_TOKEN:
        raise RuntimeError("Укажите BOT_TOKEN в переменных окружения (.env)")
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_file))
    app.run_polling()

if __name__ == "__main__":
    main()