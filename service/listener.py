import speech_recognition as sr


def _find_microphone(device_index=None):
    if device_index is not None:
        return sr.Microphone(device_index=device_index)

    # 1. Спробувати системний дефолтний мікрофон
    try:
        mic = sr.Microphone()
        with mic:
            return mic
    except Exception:
        pass

    # 2. Автопідбір першого доступного пристрою
    names = sr.Microphone.list_microphone_names()
    for idx in range(len(names)):
        try:
            mic = sr.Microphone(device_index=idx)
            with mic:
                return mic
        except Exception:
            continue

    return sr.Microphone()


def listen(device_index=None):
    recognizer = sr.Recognizer()

    with _find_microphone(device_index) as source:
        print("Калібрування шуму...")
        recognizer.adjust_for_ambient_noise(source, duration=1)
        print("Говоріть...")

        audio = recognizer.listen(source, timeout=10, phrase_time_limit=10)

    print("Розпізнаю...")
    try:
        text = recognizer.recognize_google(audio, language="uk-UA")
        print("Ви сказали:", text)
        return text
    except sr.UnknownValueError:
        print("Не вдалося розпізнати мову")
        return None
    except sr.RequestError as e:
        print(f"Помилка сервісу: {e}")
        return None