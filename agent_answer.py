"""
Ollama MCQ Solver: question.txt → Ollama → answer.txt
"""
import os
import json
import requests
from dotenv import dotenv_values

# -----------------------------
# OLLAMA CONFIG
# -----------------------------
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "gpt-oss:120b-cloud"   # change if needed

def read_question():
    """Load question.txt"""
    if not os.path.exists("question.txt"):
        raise FileNotFoundError("question.txt not found! Run OCR first.")
    
    with open("question.txt", "r", encoding="utf-8") as f:
        question = f.read().strip()
    
    if not question:
        raise ValueError("question.txt is empty!")
    
    return question

def create_mcq_prompt(question_text):
    """Your exact exam-solving prompt"""
    return f"""*** OCR EXTRACTED FROM IMAGE SCREENSHOT - HAS PARENTHESIS/SPECIAL CHAR TYPOS ***

RAW OCR TEXT (153 chars): {question_text}

CRITICAL: This is 100% OCR from exam screenshot. Expect:
- Missing/extra parenthesis () []
- Garbled special chars →, |, &, +, -, *, /
- Typos in technical terms (bind→bmd, append→apend)
- CORRECT obvious programming/ML terms only (don't hallucinate new ones)

TASK:
1. Parse QUESTION + exactly 4 OPTIONS labeled A) B) C) D)
2. Despite OCR noise, identify BEST CORRECT answer by technical accuracy and these questions are from the subject of machine learning and answer using the formulas of machine learning and if any non numerical question is asked dont hallocinate instead get the sources from the most accurate site or anywhere and get the most accurate answer.
3. Software Engineering context (CSA 04 subject which is the Operating system course code so ignore that because that is a simple course code mentioned and that should not trouble the question)

OUTPUT **EXACTLY THIS FORMAT** (no extra text):
"OPTION) Correct Answer Text" Please do NOT add any explanations or notes in the raw data output. Only the option letter, a closing parenthesis, a space, and the answer text. This is to be considered very carefully and strictly. No additional commentary or extra texts or explanation is to be included. Only the option letter, a closing parenthesis, a space, and the answer text.

Example:
OCR Input: "Software Engineering uses? A) Python B) Javascript C) Java D) All of the above"
Output: "D) All of the above"

YOUR FINAL ANSWER:"""

def call_ollama(prompt):
    """Call Ollama local model"""
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False
    }

    response = requests.post(OLLAMA_URL, json=payload)

    if response.status_code != 200:
        raise RuntimeError(f"Ollama error: {response.text}")

    data = response.json()
    return data.get("response", "").strip()

def solve_mcq():
    """Main pipeline"""
    print("🤖 Ollama MCQ Solver")
    
    # Read question
    question = read_question()
    print(f"📖 Question loaded ({len(question)} chars)")
    
    # Create prompt
    prompt = create_mcq_prompt(question)
    
    # Call Ollama
    print("🌐 Calling Ollama...")
    raw_answer = call_ollama(prompt)
    
    if not raw_answer:
        raise RuntimeError("No response from Ollama")
    
    print(f"✅ Raw answer: {raw_answer}")
    
    # Save RAW answer to answer.txt (no cleaning)
    with open("answer.txt", "w", encoding="utf-8") as f:
        f.write(raw_answer)
    
    print(f"🎯 Saved RAW to answer.txt: {raw_answer}")
    return raw_answer

if __name__ == "__main__":
    try:
        solve_mcq()
        print("\n🚀 Ready for frontend integration!")
    except Exception as e:
        print(f"💥 Error: {e}")
