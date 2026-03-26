import mss
import os
try:
    from PIL import Image  # mss needs PIL internally
except ImportError:
    print("Install Pillow: pip install pillow")
    exit(1)

def ensure_screenshots_folder():
    if not os.path.exists("screenshots"):
        os.makedirs("screenshots")
        print("Created screenshots/ folder")

def capture_full_screen():
    ensure_screenshots_folder()
    
    try:
        with mss.mss() as sct:
            monitor = sct.monitors[1]
            screenshot = sct.grab(monitor)
            filename = "screenshots/latest.png"
            mss.tools.to_png(screenshot.rgb, screenshot.size, output=filename)
            print(f"✅ Silent screenshot: {filename}")
    except Exception as e:
        print(f"❌ Screenshot error: {e}")
        exit(1)

print("🚀 Auto screenshot...")
capture_full_screen()
print("✅ Screenshot complete")
exit(0)  # Force clean exit
