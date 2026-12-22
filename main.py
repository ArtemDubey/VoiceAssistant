from service.listener import listen
from service.speaker import say
from ai.agent import process_command
from ui.app import run_ui


def main():
    while True:
        command = listen()
        if not command:
            continue

        if "завершити роботу" in command.lower():
            say("Завершую роботу")
            break

        answer = process_command(command)
        print("AI:", answer)
        say(answer)


if __name__ == "__main__":
    run_ui()
