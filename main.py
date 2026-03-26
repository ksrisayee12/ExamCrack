import subprocess
import sys
import threading
import time as time_module
import keyboard

def run_pipeline():
    def pipeline_worker():
        print("📸 Step 1: Screenshot...")
        subprocess.run([sys.executable, "screenshot_capture.py"], capture_output=False)
        
        print("🔍 Step 2: OCR...")
        subprocess.run([sys.executable, "ocr_extract.py"], capture_output=False)
        
        time_module.sleep(2)

        print("🧠 Step 3: Agent...")
        subprocess.run([sys.executable, "agent_answer.py"], capture_output=False)
        
        print("✅ Pipeline complete!")
    
    threading.Thread(target=pipeline_worker, daemon=True).start()

def on_hotkey():
    print("\n🔥 Hotkey '0' pressed!")
    run_pipeline()

def main():
    print("🎯 Quiz Cracker Active - Press '0'")
    keyboard.add_hotkey('0', on_hotkey)
    keyboard.add_hotkey('q', lambda: sys.exit(0))
    keyboard.wait()

if __name__ == "__main__":
    main()
