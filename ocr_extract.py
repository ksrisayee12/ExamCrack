import easyocr
import os
from PIL import Image
import time

def ensure_question_file():
    if not os.path.exists("question.txt"):
        with open("question.txt", "w") as f:
            f.write("")

def extract_text_from_latest():
    ensure_question_file()
    
    screenshot_path = "screenshots/latest.png"
    
    if not os.path.exists(screenshot_path):
        print("❌ No screenshot found!")
        return ""
    
    print(f"🔍 OCR processing: {screenshot_path}")
    
    # Pre-initialize reader (downloads on first run only)
    try:
        reader = easyocr.Reader(['en'], gpu=True)
    except Exception as e:
        print(f"❌ EasyOCR init failed: {e}")
        return ""
    
    results = reader.readtext(screenshot_path, detail=1, paragraph=True)
    
    lines = []
    for item in results:
        if len(item) >= 3:
            bbox, text, confidence = item
        elif len(item) == 2:
            bbox, text = item
            confidence = 0.5
        else:
            continue
            
        if confidence > 0.3:
            clean_text = text.strip().replace('\n', ' ').replace('  ', ' ')
            if len(clean_text) > 2:
                lines.append(clean_text)
    
    full_text = ' '.join(lines)
    
    with open("question.txt", "w", encoding="utf-8") as f:
        f.write(full_text)
    
    print(f"✅ OCR complete! {len(full_text)} chars → question.txt")
    if full_text:
        print(f"📄 Preview: {full_text[:200]}...")
    return full_text

if __name__ == "__main__":
    print("🔬 Auto OCR...")
    extract_text_from_latest()
    print("✅ OCR done")
