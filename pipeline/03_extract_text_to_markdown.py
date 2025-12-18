import os

import fitz  # PyMuPDF
import pytesseract
from pdf2image import convert_from_path
from pathlib import Path

# Generic project/topic name (can be overridden via TEMA env var)
TEMA = os.getenv("TEMA", "projeto_base")

# By default, this step reads PDFs previously extracted from tarballs.
PDF_DIR = f"{TEMA}/pdfs_extraidos"
MD_DIR = f"{TEMA}/relatos_md"
MAX_PAGES_OCR = 10  # limit of pages for OCR fallback


def extract_text_pymupdf(pdf_path: str) -> str:
    try:
        doc = fitz.open(pdf_path)
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        return text.strip()
    except Exception as e:
        print(f"⚠️ Error extracting with PyMuPDF: {e}")
        return ""


def extract_text_ocr(pdf_path: str) -> str:
    try:
        images = convert_from_path(
            pdf_path, first_page=1, last_page=MAX_PAGES_OCR
        )
        text = ""
        for img in images:
            text += pytesseract.image_to_string(img)
        return text.strip()
    except Exception as e:
        print(f"❌ OCR error: {e}")
        return ""


def save_markdown(text: str, md_path: str) -> None:
    if text:
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"✅ Saved: {md_path}")
    else:
        print(f"⚠️ Empty text — skipped: {md_path}")


def process_pdfs(pdf_root: str, md_root: str) -> None:
    os.makedirs(md_root, exist_ok=True)

    for dirpath, _, files in os.walk(pdf_root):
        for filename in files:
            if filename.lower().endswith(".pdf"):
                pdf_path = os.path.join(dirpath, filename)
                base_name = Path(filename).stem
                md_path = os.path.join(md_root, f"{base_name}.md")

                print(f"📄 Processing: {pdf_path}")
                text = extract_text_pymupdf(pdf_path)

                if len(text) < 100:
                    print("🔁 Trying OCR (very short or missing text)...")
                    text = extract_text_ocr(pdf_path)

                save_markdown(text, md_path)


if __name__ == "__main__":
    print("🧠 Starting PDF-to-markdown text extraction...")
    process_pdfs(PDF_DIR, MD_DIR)
    print("🏁 Text extraction finished.")


