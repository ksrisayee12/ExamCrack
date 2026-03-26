# ExamCrack

A Python-based application that captures screenshots, extracts text using OCR, and uses a local Ollama model to instantly answer MCQ exam questions. Features a Tkinter GUI with dark/light themes, ghost mode, and hotkey controls for seamless operation.

## Features

- **Screenshot Capture**: Silently captures your screen on demand.
- **OCR Extraction**: Extracts question text from screenshots using EasyOCR with GPU acceleration.
- **AI-Powered Answers**: Sends extracted MCQs to a local Ollama model (can be integreated with cloud models).
- **GUI Frontend**: Tkinter overlay with dark/light themes, ghost mode, and hotkey control.
- **Ghost Mode**: Shows only the answer as floating transparent text — invisible to observers.
- **File Monitoring**: Watches for changes in answer files and updates the display instantly.

## Installation

1. Clone or download the project to your local machine.

2. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

3. Install and start Ollama:
   - Download from https://ollama.com
   - Pull your preferred model: `ollama pull llama3`
   - Log in if using cloud-routed models: `ollama login`

4. (Optional) Enable GPU acceleration for EasyOCR:
   ```
   pip uninstall torch torchvision -y
   pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
   ```

## Usage

### Running the Main Application
Run the main script to start the full pipeline:
```
python main.py
```

### Running the GUI Frontend
Launch the Tkinter-based frontend:
```
python frontend.py
```

### Hotkeys

| Key | Action |
|-----|--------|
| `0` | Trigger pipeline (screenshot → OCR → AI → answer) |
| `9` | Show / Hide the overlay window |
| `8` | Toggle ghost mode (answer-only floating text) |
| `7` | Toggle dark / light theme |

## Project Structure

- `frontend.py`: Tkinter GUI with themes, ghost mode, and hotkey control.
- `main.py`: Hotkey-driven entry point for the full pipeline.
- `ocr_extract.py`: GPU-accelerated OCR text extraction from screenshots.
- `screenshot_capture.py`: Silent full-screen capture using MSS.
- `agent_answer.py`: Sends OCR text to local Ollama model and saves the answer.
- `requirements.txt`: Python dependencies.
- `question.txt`: Intermediate file storing OCR-extracted question text.
- `answer.txt`: Output file storing the AI-generated answer.
- `screenshots/`: Directory for stored screenshots.

```
ExamCrack/
├─ answer.txt
├─ api.py
├─ app.py
├─ display.py
├─ frontend.py
├─ agent_answer.py
├─ main.py
├─ ocr_extract.py
├─ question.txt
├─ README.md
├─ requirements.txt
├─ screenshots
│  └─ latest.png
├─ screenshot_capture.py
```

## Requirements

- Python 3.11+
- Ollama installed and running locally
- NVIDIA GPU recommended (runs on CPU but slower)
- Internet connection only if using cloud-routed Ollama models

## Dependencies

- Flask-CORS: Cross-origin resource sharing
- Watchdog: File system monitoring
- Requests: HTTP library
- Keyboard: Global hotkey handling
- Python-Dotenv: Environment variable management
- EasyOCR: Optical character recognition
- Pillow: Image processing
- MSS: Silent screenshot capture

## Troubleshooting

- **`unauthorized` from Ollama**: Run `ollama login` or switch to a fully local model like `llama3`.
- **System hanging**: Add `time.sleep(2)` between OCR and Ollama steps in `main.py`.
- **OCR capturing wrong window**: Make sure the exam question is fullscreen before pressing `0`.
- **`keyboard` module error on Windows**: Run your terminal as Administrator.

## Contributing

Feel free to submit issues and pull requests.

## License

This project is for educational purposes only. Use responsibly.