import sys
import os
from pathlib import Path

def get_extension(file_path):
    return Path(file_path).suffix.lower()

def file_exists(file_path):
    if not os.path.exists(file_path):
        print(f"Файл не найден: {file_path}")
        return False
    return True

def parse_pdf(file_path):
    try:
        from pypdf import PdfReader  # ✅ pypdf, а не pydf
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text  # ✅ return после цикла
    except Exception as e:
        return f"Ошибка при парсинге PDF: {e}"

def parse_docx(file_path):
    try:
        from docx import Document
        doc = Document(file_path)  # ✅ file_path, а не filepath
        text = ""
        for paragraph in doc.paragraphs:  # ✅ цикл добавлен
            text += paragraph.text + "\n"  # ✅ \n, а не /n
        return text
    except Exception as e:
        return f"Ошибка в парсинге DOCX: {e}"

def parse_image(file_path):
    try:
        from PIL import Image
        import pytesseract
        image = Image.open(file_path)
        text = pytesseract.image_to_string(image, lang='rus+eng')
        return text
    except Exception as e:
        return f"Ошибка в парсинге изображения: {e}"
def parse_file(file_path: str) -> str:
    ext = get_extension(file_path)
    if ext == ".pdf":
            return parse_pdf(file_path)
    elif ext == ".docx":
            return parse_docx(file_path)
    elif ext in [".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".webp"]:
            return parse_image(file_path)
    else:
            return f"Неподдерживаемый файл: {ext}"
                    
def main():
    if len(sys.argv) < 2:
        print("Использование: python parse.py <путь_к_файлу>")
        return

    filepath = sys.argv[1]
    if not file_exists(filepath):
        return

    ext = get_extension(filepath)
    print(f"Обработка файла: {filepath}")

    if ext == ".pdf":
        result = parse_pdf(filepath)
    elif ext == ".docx":
        result = parse_docx(filepath)
    elif ext in [".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".webp"]:
        result = parse_image(filepath)
    else:
        print(f"Неподдерживаемый файл: {ext}")
        return

    print("\n Извлечённый текст:\n")
    print(result)

    

if __name__ == "__main__":
    main()

    