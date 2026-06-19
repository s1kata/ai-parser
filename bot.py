import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters
import os

BOT_TOKEN = "8609840085:AAEMOkoJpDU38ruk3_HTAZy4W6iMRqBrI3Y"  # вставь токен сюда

async def start(update: Update, context):
    await update.message.reply_text(
        "📄 Отправь мне файл (PDF, DOCX, Excel) — я извлеку стороны, сумму, дату и риски."
    )

async def handle_file(update: Update, context):
    file = await update.message.document.get_file()
    file_path = f"downloads/{file.file_id}.pdf"
    os.makedirs("downloads", exist_ok=True)
    await file.download_to_drive(file_path)

    await update.message.reply_text("⏳ Анализирую договор...")

    try:
        with open(file_path, "rb") as f:
            response = requests.post(
                "http://localhost:8000/parse",
                files={"file": f}
            )

        if response.status_code == 200:
            data = response.json()
            analysis = data.get("analysis", {})

            parties = analysis.get("parties", "—")
            amount = analysis.get("amount", "—")
            date = analysis.get("date", "—")
            risks = analysis.get("risks", ["—"])

            if isinstance(parties, list):
                parties = ", ".join(parties)

            if isinstance(risks, list):
                risks = "\n".join([f"• {r}" for r in risks])
            else:
                risks = f"• {risks}"

            reply = (
                f"🧾 **Результат анализа**\n\n"
                f"📌 **Стороны:** {parties}\n"
                f"💰 **Сумма:** {amount}\n"
                f"📅 **Дата:** {date}\n"
                f"⚠️ **Риски:**\n{risks}"
            )
            await update.message.reply_text(reply, parse_mode="Markdown")
        else:
            await update.message.reply_text("❌ Ошибка сервера. Попробуйте позже.")
    except Exception as e:
        await update.message.reply_text(f"❌ Ошибка: {e}")
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_file))
    print("🤖 Бот запущен")
    app.run_polling()

if __name__ == "__main__":
    main()