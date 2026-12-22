import threading
import tkinter as tk
from tkinter.scrolledtext import ScrolledText

from ai.agent import process_command
from service.listener import listen
from service.speaker import say


class VoiceAssistantUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("VoiceAssistant — Тест")
        self.root.geometry("680x480")
        self.root.minsize(500, 320)

        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        self.log = ScrolledText(root, wrap=tk.WORD, state=tk.DISABLED, font=("Segoe UI", 10))
        self.log.grid(row=0, column=0, sticky="nsew", padx=10, pady=(10, 6))

        input_frame = tk.Frame(root)
        input_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))
        input_frame.columnconfigure(0, weight=1)

        self.entry = tk.Entry(input_frame, font=("Segoe UI", 11))
        self.entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.entry.bind("<Return>", lambda _e: self.send_text())

        self.send_btn = tk.Button(input_frame, text="Надіслати", command=self.send_text, width=12)
        self.send_btn.grid(row=0, column=1, padx=(0, 6))

        self.mic_btn = tk.Button(input_frame, text="Голос", command=self.listen_once, width=10)
        self.mic_btn.grid(row=0, column=2)

    def append_log(self, text: str):
        def _write():
            self.log.configure(state=tk.NORMAL)
            self.log.insert(tk.END, text + "\n")
            self.log.see(tk.END)
            self.log.configure(state=tk.DISABLED)
        self.root.after(0, _write)

    def _set_busy(self, busy: bool):
        state = tk.DISABLED if busy else tk.NORMAL
        self.root.after(0, lambda: (
            self.send_btn.configure(state=state),
            self.mic_btn.configure(state=state),
        ))

    def _run_pipeline(self, command: str):
        self._set_busy(True)
        try:
            self.append_log(f"Ти: {command}")
            answer = process_command(command)
            self.append_log(f"AI: {answer}")
            say(answer)
        except Exception as e:
            self.append_log(f"Помилка: {e}")
        finally:
            self._set_busy(False)

    def send_text(self):
        command = self.entry.get().strip()
        if not command:
            return
        self.entry.delete(0, tk.END)
        threading.Thread(target=self._run_pipeline, args=(command,), daemon=True).start()

    def listen_once(self):
        def _worker():
            self._set_busy(True)
            try:
                self.append_log("Слухаю мікрофон...")
                command = listen()
                if not command:
                    self.append_log("Команду не розпізнано.")
                    return
                self._run_pipeline(command)
            except Exception as e:
                self.append_log(f"Помилка мікрофона: {e}")
            finally:
                self._set_busy(False)

        threading.Thread(target= _worker, daemon=True).start()


def run_ui():
    root = tk.Tk()
    VoiceAssistantUI(root)
    root.mainloop()