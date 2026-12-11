import keyboard
import threading
import pyautogui
import queue
import time
import os
import re
from dotenv import load_dotenv
from google import genai

Recording = False
Query = ""
Start_Buffer = ""

Typing = False
Auto_Writing = False
Running = True

Response = ""
Position = 0

Typing_Delay = 0.03

Query_Queue = queue.Queue()
Response_Queue = queue.Queue()

pyautogui.PAUSE = 0

def Call_Gemini(Prompt):
    Modified_Prompt = "Just Give Me Answer In Code, No Explanation, No Comments, Nothing Just Pure Code, My Question Is ---> " + Prompt

    load_dotenv()

    Client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    Model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

    Result = Client.models.generate_content(
        model=Model,
        contents=Modified_Prompt
    )

    return Result.text

def Query_Worker():
    while Running:
        try:
            Prompt = Query_Queue.get(timeout=0.1)
        except queue.Empty:
            continue

        try:
            print("\nSent...")

            Result = Call_Gemini(Prompt)

            if not Result:
                raise ValueError("Empty Response")

            Result = re.sub(
                r"^```[^\n]*\n|\n```$",
                "",
                Result.strip()
            )

            Response_Queue.put(Result)

            print("Done...")
            print(f"Responses Ready: {Response_Queue.qsize()}")

        except Exception as Error:
            print(f"Error: {Error}")

        finally:
            Query_Queue.task_done()

def Typing_Worker():
    global Typing, Auto_Writing, Response, Position

    while Running:

        if not Typing:
            time.sleep(0.02)
            continue

        if not Response:
            try:
                Response = Response_Queue.get_nowait()
                Position = 0
            except queue.Empty:
                Typing = False
                print("No Response Ready...")
                continue

        if Position >= len(Response):
            Typing = False
            Response = ""
            Position = 0
            Response_Queue.task_done()
            print("Typing Completed...")
            continue

        Character = Response[Position]

        try:
            Auto_Writing = True

            if Character == "\n":
                pyautogui.press("enter")

            elif Character == "\t":
                pyautogui.press("tab")

            else:
                pyautogui.write(Character)

            Position += 1

            time.sleep(Typing_Delay)

        except Exception as Error:
            Typing = False
            print(f"Typing Error: {Error}")

        finally:
            Auto_Writing = False

def Keyboard_Handler(Event):
    global Recording, Query, Start_Buffer
    global Typing

    if Event.event_type != "down":
        return

    Key = Event.name

    if Key in [
        "shift", "left shift", "right shift",
        "ctrl", "alt", "caps lock"
    ]:
        return

    if Key == "\\" and keyboard.is_pressed("shift"):
        Key = "|"

    elif Key == "/" and keyboard.is_pressed("shift"):
        Key = "?"

    if Key in ["`", "~"] and not Recording:

        Typing = not Typing

        if Typing:
            print("Typing Started / Resumed...")
        else:
            print("Typing Paused...")

        return

    if Auto_Writing:
        return

    if not Recording:

        if Key in ["|", "\\"]:
            Start_Buffer = (Start_Buffer + Key)[-3:]
        else:
            Start_Buffer = ""

        if Start_Buffer in ["|||", "\\" * 3]:
            Recording = True
            Typing = False
            Query = ""
            Start_Buffer = ""

            print("\nRecording Started...")

        return

    if Key == "backspace":
        Query = Query[:-1]

    elif Key == "space":
        Query += " "

    elif Key == "enter":
        Query += "\n"

    elif Key == "tab":
        Query += "\t"

    elif len(Key) == 1:
        Query += Key

    if Query.endswith(("???", "///")):

        Prompt = Query[:-3].strip()

        Recording = False
        Query = ""
        Start_Buffer = ""

        print("Recording Stopped...")

        if Prompt:
            Query_Queue.put(Prompt)

threading.Thread(
    target=Query_Worker,
    daemon=True
).start()

threading.Thread(
    target=Typing_Worker,
    daemon=True
).start()

print("Keyboard Listener Active")
print("Start: ||| Or " + "\\" * 3)
print("Stop: ??? Or ///")
print("Typing Toggle: ` Or ~")
print("Press ESC To Exit")

keyboard.hook(Keyboard_Handler)
keyboard.wait("esc")

Running = False
keyboard.unhook_all()