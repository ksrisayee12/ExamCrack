import tkinter as tk
import os
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import time

class AnswerDisplay(tk.Tk, FileSystemEventHandler):
    def __init__(self):
        super().__init__()
        self.title("Quiz Answer Display")
        self.geometry("400x200+50+50")
        self.attributes("-topmost", True)
        
        self.label = tk.Label(self, text="Waiting for answer.txt...", 
                            font=("Arial", 14), wraplength=380)
        self.label.pack(expand=True, pady=20)
        
        self.observer = Observer()
        self.observer.schedule(self, path=".", recursive=False)
        self.observer.start()
        
        # Initial check
        self.check_answer()
        
        print("Display running. Updates on answer.txt change.")

    def check_answer(self):
        if os.path.exists("answer.txt"):
            try:
                with open("answer.txt", "r", encoding="utf-8") as f:
                    answer = f.read().strip()
                if answer:
                    self.label.config(text=f"Answer: {answer}")
                else:
                    self.label.config(text="answer.txt empty")
            except Exception as e:
                self.label.config(text=f"Read error: {e}")
        else:
            self.label.config(text="No answer.txt yet")
        
        # Check every 2s + on file change
        self.after(2000, self.check_answer)

    def on_modified(self, event):
        if event.src_path.endswith("answer.txt"):
            self.check_answer()

    def destroy(self):
        self.observer.stop()
        self.observer.join()
        super().destroy()

if __name__ == "__main__":
    app = AnswerDisplay()
    app.mainloop()
