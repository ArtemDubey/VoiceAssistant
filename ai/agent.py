import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

from core.web_process import open_url, search_web, search_youtube
from tools.pc_process import (
    open_app,
    run_calculator_screenshot,
    take_screenshot,
    write_in_notepad,
)

load_dotenv()
client = genai.Client(api_key="AQ.Ab8RN6IBjOE2f6ROeHSVEZyIxhrzmn7CkSpD93ujcVqOOpBKXA")
MODEL_NAME = "gemini-3.5-flash-lite"

TOOL_MAP = {
    "open_url": open_url,
    "search_youtube": search_youtube,
    "search_web": search_web,
    "open_app": open_app,
    "write_in_notepad": write_in_notepad,
    "take_screenshot": take_screenshot,
    "run_calculator_screenshot": run_calculator_screenshot,
}

SYSTEM_INSTRUCTION = """
Ти голосовий асистент VoiceAssistant. Відповідай коротко й природно українською.
Проаналізуй запит користувача:
1. Якщо це звичайне питання — дай коротку відповідь без виклику функцій.
2. Якщо потрібна дія в браузері — сам сформуй повний URL (наприклад, https://www.twitch.tv,
   https://www.tiktok.com, https://www.youtube.com) і виклич open_url, або виклич search_youtube / search_web.
3. Якщо потрібна дія на ПК — виклич відповідний інструмент (open_app, write_in_notepad,
   take_screenshot, run_calculator_screenshot).
"""


def process_command(user_text: str) -> str:
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=user_text,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            tools=list(TOOL_MAP.values()),
        ),
    )

    if response.function_calls:
        tool_results = []
        for call in response.function_calls:
            fn = TOOL_MAP.get(call.name)
            if not fn:
                tool_results.append(f"{call.name}: функцію не знайдено")
                continue
            args = dict(call.args or {})
            result = fn(**args)
            tool_results.append(f"{call.name}: {result}")

        summary = client.models.generate_content(
            model=MODEL_NAME,
            contents=[
                f"Користувач сказав: {user_text}",
                "Результат виконання: " + "; ".join(tool_results),
                "Скажи коротко українською, що зроблено (для озвучки).",
            ],
        )
        return summary.text or "; ".join(tool_results)

    return response.text or "Не вдалося сформувати відповідь."