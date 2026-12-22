import ctypes
import os
import subprocess
import time


import cv2
import numpy as np
import pyautogui
import pygetwindow as gw
from PIL import ImageGrab

APP_MAP = {
    "блокнот": "notepad.exe",
    "notepad": "notepad.exe",
    "калькулятор": "calc.exe",
    "calc": "calc.exe",
    "провідник": "explorer.exe",
    "explorer": "explorer.exe",
    "paint": "mspaint.exe",
    "диспетчер задач": "taskmgr.exe",
}


def run_calculator_screenshot():
    ctypes.windll.shcore.SetProcessDpiAwareness(2)

    subprocess.Popen("calc.exe")

    time.sleep(5)
    window = gw.getWindowsWithTitle("Калькулятор")[0]
    window.activate()
    pyautogui.write("25+25", interval=0.3)
    pyautogui.press("enter")
    time.sleep(2)
    image = ImageGrab.grab(
        bbox=(window.left, window.top, window.right, window.bottom),
        all_screens=True,
    )

    os.makedirs("actualData", exist_ok=True)
    os.makedirs("result", exist_ok=True)
    image.save("actualData/resultAfterEnter.png")

    window.close()
    baseline = cv2.imread("baselines/resultAfterEnter.png")
    actualImage = cv2.imread("actualData/resultAfterEnter.png")

    baseline = baseline[10:-10, 10:-10]
    actualImage = actualImage[10:-10, 10:-10]

    diff = cv2.absdiff(baseline, actualImage)
    cv2.imwrite("result/diff.png", diff)

    if np.array_equal(baseline, actualImage):
        return "Test passed"
    return "Image are not matched"


def open_app(app_name: str) -> str:
    key = app_name.strip().lower()
    exe = APP_MAP.get(key)
    if not exe:
        return f"Не знаю програми '{app_name}'. Доступні: {', '.join(sorted(set(APP_MAP.keys())))}"
    subprocess.Popen(exe)
    return f"Запустив {app_name}"


def write_in_notepad(text: str, save_name: str | None = None) -> str:
    os.makedirs("notes", exist_ok=True)
    if save_name:
        safe_name = os.path.basename(save_name)
        if not safe_name.endswith(".txt"):
            safe_name += ".txt"
        path = os.path.join("notes", safe_name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        subprocess.Popen(["notepad.exe", path])
        return f"Записав у блокнот і зберіг у {path}"

    subprocess.Popen("notepad.exe")
    time.sleep(1.5)
    try:
        import tkinter as tk
        r = tk.Tk()
        r.withdraw()
        r.clipboard_clear()
        r.clipboard_append(text)
        r.update()
        pyautogui.hotkey("ctrl", "v")
        r.destroy()
    except Exception:
        pyautogui.write(text, interval=0.05)
    return "Відкрив блокнот і записав текст"


def take_screenshot(name: str = "screenshot") -> str:
    os.makedirs("screenshots", exist_ok=True)
    safe_name = os.path.basename(name)
    if not safe_name.endswith(".png"):
        safe_name += ".png"
    path = os.path.join("screenshots", safe_name)
    img = ImageGrab.grab(all_screens=True)
    img.save(path)
    return f"Зберіг скріншот у {path}"