#   # main.py
# import google.generativeai as genai
# import win32com.client

# import os
# import sys
# import threading
# import queue
# import time
# from datetime import datetime
# import subprocess
# import json

# import customtkinter as ctk
# from PIL import Image, ImageTk, ImageSequence
# import pyttsx3
# import pyautogui

# # VOSK + sounddevice for offline recognition
# import sounddevice as sd
# from vosk import Model, KaldiRecognizer

# # -------------------------
# # Config / paths
# # -------------------------
# BASE_DIR = os.path.abspath(os.path.dirname(__file__))
# with open("gemini_key.txt","r") as f:
#     GEMINI_KEY = f.read().strip()

# genai.configure(api_key=GEMINI_KEY)
# model_ai = genai.GenerativeModel("gemini-1.5-flash")

# ASSETS_DIR = os.path.join(BASE_DIR, "assets")
# MODEL_DIR = os.path.join(BASE_DIR, "model")  # must contain Vosk model

# IDLE_GIF = os.path.join(ASSETS_DIR, "anime_idle.gif")
# TALK_GIF = os.path.join(ASSETS_DIR, "anime_talking.gif")
# JOKES_FILE = os.path.join(BASE_DIR, "jokes.txt")

# # -------------------------
# # TTS engine (pyttsx3)
# # -------------------------
# tts_engine = pyttsx3.init()
# tts_engine.setProperty("rate", 160)  # speaking rate

# def speak(text):
#     """Speak text using pyttsx3 (blocking call)."""
#     # change avatar to talking via callback
#     app.show_talking()
#     tts_engine.say(text)
#     tts_engine.runAndWait()
#     app.show_idle()

# # -------------------------
# # Simple command handler
# # -------------------------
# def handle_command(text):
#     prompt = f"""
# You are a desktop automation intent parser.
# Convert the user sentence into JSON with these formats only:

# OpenApp:
# {{"action":"open_app","name":"chrome"}}

# OpenFolder:
# {{"action":"open_folder","name":"documents"}}

# WriteMessage:
# {{"action":"write_message","app":"whatsapp","contact":"rahul","message":"good morning"}}

# Shutdown:
# {{"action":"shutdown"}}

# Sleep:
# {{"action":"sleep"}}

# Restart:
# {{"action":"restart"}}

# If you do not understand, return:
# {{"action":"unknown"}}

# User sentence: {text}
# """

#     response = model_ai.generate_content(prompt)
#     intent = json.loads(response.text)
#     execute_intent(intent)
#     def execute_intent(intent):
#         action = intent.get("action")

#         if action == "open_app":
#             smart_open(intent["name"])
#             return

#         if action == "shutdown":
#             speak("Shutting down in 10 seconds")
#             os.system("shutdown /s /t 10")
#             return

#         if action == "restart":
#             speak("Restarting in 10 seconds")
#             os.system("shutdown /r /t 10")
#             return

#         if action == "sleep":
#             speak("Going to sleep")
#             os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
#             return

#         if action == "unknown":
#             speak("I did not understand that")
#             shell = win32com.client.Dispatch("WScript.Shell")

# def smart_open(name):
#     shell = win32com.client.Dispatch("WScript.Shell")
#     shell.Run(name)

# # def handle_command(text):
# #     text = text.lower().strip()
# #     print("Command received:", text)
# #     if not text:
# #         speak("I didn't catch that. Try again.")
# #         return

# #     if "time" in text:
# #         t = datetime.now().strftime("%I:%M %p")
# #         speak(f"The time is {t}.")
# #         return

# #     if "open notepad" in text or ("notepad" in text and "open" in text):
# #         speak("Opening Notepad.")
# #         try:
# #             os.startfile("notepad.exe")
# #         except Exception as e:
# #             speak("Couldn't open Notepad.")
# #         return

# #     if "screenshot" in text or "take screenshot" in text:
# #         now = datetime.now().strftime("%Y%m%d_%H%M%S")
# #         path = os.path.join(BASE_DIR, f"screenshot_{now}.png")
# #         img = pyautogui.screenshot()
# #         img.save(path)
# #         speak(f"Screenshot saved to {path}.")
# #         return

# #     if "open folder" in text or "open documents" in text:
# #         folder = os.path.expanduser("~/Documents")
# #         speak(f"Opening your Documents folder.")
# #         try:
# #             os.startfile(folder)
# #         except Exception:
# #             speak("Could not open the folder.")
# #         return

# #     if "joke" in text:
# #         # read a local joke from jokes.txt
# #         if os.path.exists(JOKES_FILE):
# #             with open(JOKES_FILE, "r", encoding="utf-8") as f:
# #                 jokes = [l.strip() for l in f.readlines() if l.strip()]
# #             if jokes:
# #                 import random
# #                 joke = random.choice(jokes)
# #                 speak(joke)
# #                 return
# #         speak("I don't have any jokes yet.")
# #         return

# #     if "exit" in text or "quit" in text or "close" in text:
# #         speak("Goodbye!")
# #         app.quit()
# #         return

# #     # fallback
# #     speak("Sorry, I don't know that command yet. I can open Notepad, take screenshots, tell the time, open your Documents, or tell jokes.")

# # -------------------------
# # VOSK offline recognition wrapper
# # -------------------------
# class OfflineRecognizer(threading.Thread):
#     def __init__(self, model_path, callback):
#         super().__init__(daemon=True)
#         self.model_path = model_path
#         self.callback = callback  # function to call with final text
#         self._stop_event = threading.Event()
#         self._q = queue.Queue()

#         if not os.path.exists(model_path):
#             raise FileNotFoundError("Vosk model not found at: " + model_path)

#         self.model = Model(model_path)
#         self.rec = KaldiRecognizer(self.model, 16000)
#         sd.default.device = sd.query_devices(kind='input')['index']

#         self.stream = None

#     def callback_audio(self, indata, frames, time_info, status):
#         # sounddevice RawInputStream callback gives bytes; push to queue
#         if status:
#             print("Audio status:", status)
#         self._q.put(bytes(indata))

#     def run(self):
#         try:
#             with sd.RawInputStream(samplerate=16000, blocksize = 8000, dtype='int16',
#                                    channels=1, callback=self.callback_audio):
#                 print("Listening (Vosk) ...")
#                 while not self._stop_event.is_set():
#                     try:
#                         data = self._q.get()
#                     except queue.Empty:
#                         continue
#                     if self.rec.AcceptWaveform(data):
#                         res = self.rec.Result()
#                         j = json.loads(res)
#                         text = j.get("text", "")
#                         if text:
#                             print("Vosk recognized:", text)
#                             # call the callback on the main thread via tkinter `after`
#                             app.root.after(0, lambda t=text: self.callback(t))
#                     else:
#                         # partial = self.rec.PartialResult()
#                         pass
#         except Exception as e:
#             print("Recognizer thread error:", e)

#     def stop(self):
#         self._stop_event.set()

# # -------------------------
# # GUI (customtkinter)
# # -------------------------
# class AvatarLabel(ctk.CTkLabel):
#     def __init__(self, master, gif_path, *args, **kwargs):
#         super().__init__(master, *args, **kwargs)
#         self.gif_path = gif_path
#         self.sequence = []
#         self.load_frames()
#         self.current = 0
#         self.after_id = None
#         self.running = False

#     def load_frames(self):
#         self.sequence = []
#         img = Image.open(self.gif_path)
#         for frame in ImageSequence.Iterator(img):
#             frame = frame.convert("RGBA")
#             self.sequence.append(ImageTk.PhotoImage(frame))

#     def start(self, delay=100):
#         if not self.running:
#             self.running = True
#             self.animate(delay)

#     def stop(self):
#         if self.running:
#             self.running = False
#             if self.after_id:
#                 self.after_cancel(self.after_id)
#                 self.after_id = None

#     def animate(self, delay=100):
#         if not self.running:
#             return
#         self.configure(image=self.sequence[self.current])
#         self.current = (self.current + 1) % len(self.sequence)
#         self.after_id = self.after(delay, lambda: self.animate(delay))

# class DesktopMateApp:
#     def __init__(self, root):
#         ctk.set_appearance_mode("dark")
#         ctk.set_default_color_theme("dark-blue")
#         self.root = root
#         root.title("Desktop Mate")
#         root.geometry("420x520")
#         root.resizable(False, False)

#         # left: avatar
#         self.avatar_frame = ctk.CTkFrame(root, width=200, height=200)
#         self.avatar_frame.pack(padx=12, pady=12)

#         # load both GIFs
#         self.idle_avatar = AvatarLabel(self.avatar_frame, IDLE_GIF)
#         self.talk_avatar = AvatarLabel(self.avatar_frame, TALK_GIF)
#         # default to idle
#         self.current_avatar = "idle"
#         self.idle_avatar.pack()
#         self.idle_avatar.start(120)

#         # controls
#         self.controls = ctk.CTkFrame(root)
#         self.controls.pack(padx=12, pady=8, fill="x")

#         self.listen_btn = ctk.CTkButton(self.controls, text="Listen", command=self.start_listening)
#         self.listen_btn.grid(row=0, column=0, padx=6, pady=6)

#         self.stop_btn = ctk.CTkButton(self.controls, text="Stop", command=self.stop_listening)
#         self.stop_btn.grid(row=0, column=1, padx=6, pady=6)

#         self.entry = ctk.CTkEntry(self.controls, placeholder_text="Type a command (e.g. 'open notepad')")
#         self.entry.bind("<Return>", lambda e: self.run_typed())

#         self.entry.grid(row=1, column=0, columnspan=2, padx=6, pady=6, sticky="we")

#         self.run_btn = ctk.CTkButton(self.controls, text="Run", command=self.run_typed)
#         self.transcript = ctk.CTkLabel(self.controls, text="Heard: —", wraplength=380, justify="left")
#         self.transcript.grid(row=3, column=0, columnspan=2, padx=6, pady=6, sticky="w")

#         self.run_btn.grid(row=2, column=0, columnspan=2, padx=6, pady=6, sticky="we")

#         # status label
#         self.status = ctk.CTkLabel(root, text="Idle", anchor="w")
#         self.status.pack(padx=12, pady=(6,12), fill="x")

#         # Recognizer
#         self.recognizer = None
#         self.rec_thread = None

#     def show_idle(self):
#         if self.current_avatar == "idle":
#             return
#         self.talk_avatar.stop()
#         self.talk_avatar.pack_forget()
#         self.idle_avatar.pack()
#         self.idle_avatar.start(120)
#         self.current_avatar = "idle"

#     def show_talking(self):
#         if self.current_avatar == "talk":
#             return
#         self.idle_avatar.stop()
#         self.idle_avatar.pack_forget()
#         self.talk_avatar.pack()
#         self.talk_avatar.start(80)
#         self.current_avatar = "talk"

#     # def start_listening(self):
#     #     self.status.configure(text="Listening...")
#     #     self.show_talking()
#     #     # Start recognizer thread
#     #     try:
#     #         self.recognizer = OfflineRecognizer(MODEL_DIR, callback=handle_command)
#     #         self.recognizer.start()
#     #         self.status.configure(text="Listening (Vosk)...")
#     def start_listening(self):
#         if self.recognizer:
#             return

#         self.status.configure(text="Listening...")
#         self.show_talking()
#         try:
#                 self.recognizer = OfflineRecognizer(MODEL_DIR, callback=self.on_speech_result)
#                 self.recognizer.start()
#                 self.status.configure(text="Listening (Vosk)...")

#         except FileNotFoundError:
#             self.status.configure(text="Vosk model missing. Put model in 'model/' folder.")
#             speak("I can't find the offline speech model. Please download it and place it in the model folder.")
#         except Exception as e:
#             self.status.configure(text=f"Error starting recognizer: {e}")
#             speak("Couldn't start offline recognition.")

#     # def stop_listening(self):
#     #     if self.recognizer:
#     #         self.recognizer.stop()
#     #         self.recognizer = None
#     #     self.show_idle()
#     #     self.status.configure(text="Idle")
#     def stop_listening(self):
#         if self.recognizer:
#             self.recognizer.stop()
#             self.recognizer = None
#         self.show_idle()
#         self.status.configure(text="Idle")


#     def run_typed(self):
#         text = self.entry.get()
#         if text:
#             handle_command(text)

#     def on_speech_result(self, text):
#         self.transcript.configure(text=f"Heard: {text}")
#         self.entry.delete(0, "end")
#         self.entry.insert(0, text)
#         self.status.configure(text="Command ready — press Run or Enter")
#         self.show_idle()

#     def quit(self):
#         self.stop_listening()
#         self.root.quit()

# # -------------------------
# # Launch app
# # -------------------------
# if __name__ == "__main__":
#     root = ctk.CTk()
#     app = DesktopMateApp(root)
#     try:
#         root.mainloop()
#     except KeyboardInterrupt:
#         pass

import os, json, queue, threading, subprocess, webbrowser

from datetime import datetime
import customtkinter as ctk
from PIL import Image, ImageTk, ImageSequence
import pyttsx3, sounddevice as sd
from vosk import Model, KaldiRecognizer
from google import genai

BASE = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE,"model")
ASSETS = os.path.join(BASE,"assets")

with open("gemini_key.txt") as f:
    client = genai.Client(api_key=f.read().strip())

engine = pyttsx3.init()
engine.setProperty("rate",150)
engine.setProperty("voice", engine.getProperty("voices")[1].id)

def speak(t):
    engine.say(t)
    engine.runAndWait()

SECURITY_BLOCK = ["shutdown","restart","sleep","format","delete","cmd","powershell"]

def offline_intent(text):
    t = text.lower()
    if "time" in t: return {"action":"time"}
    if "search" in t: return {"action":"search","query":t.replace("search","").strip()}
    if "open" in t: return {"action":"open_app","name":t.replace("open","").strip()}
    return {"action":"unknown"}

def parse_intent(text):
    if any(x in text.lower() for x in SECURITY_BLOCK):
        return {"action":"blocked"}

    prompt=f"""
Return only JSON.

open_app: {{"action":"open_app","name":"chrome"}}
search: {{"action":"search","query":"python tutorial"}}
time: {{"action":"time"}}

Sentence: {text}
"""
    try:
        r = client.models.generate_content(
            model="models/gemini-2.0-flash",
            contents=prompt,
            config={"max_output_tokens":200}
        )
        clean = r.text.strip().replace("```json","").replace("```","")
        return json.loads(clean)
    except:
        return offline_intent(text)

def execute(intent):
    a=intent.get("action")
    if a=="open_app":
        try:
            os.startfile(intent["name"])
            speak(f"Opening {intent['name']}")
        except:
            try:
                subprocess.Popen(["cmd","/c","start","",intent["name"]], shell=True)
                speak(f"Opening {intent['name']}")
            except:
                speak("I could not find that application")

    elif a=="search":
        webbrowser.open("https://www.google.com/search?q="+intent["query"])
        speak("Searching the web")
    elif a=="time":
        speak(datetime.now().strftime("Time is %I:%M %p"))
    elif a=="blocked":
        speak("That action is blocked for your security")
    else:
        speak("I did not understand")

class Recognizer(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.model=Model(MODEL_DIR)
        self.rec=KaldiRecognizer(self.model,16000)
        self.q=queue.Queue()
        sd.default.device=None

    def audio(self,indata,frames,t,status):
        self.q.put(bytes(indata))

    def run(self):
        with sd.RawInputStream(
            samplerate=16000,
            blocksize=8000,
            dtype='int16',
            channels=1,
            callback=self.audio
        ):
            while True:
                d=self.q.get()
                if self.rec.AcceptWaveform(d):
                    text=json.loads(self.rec.Result()).get("text","")
                    if text:
                        app.after(0,lambda t=text:execute(parse_intent(t)))

class Avatar(ctk.CTkLabel):
    def __init__(self,m,p):
        super().__init__(m,text="")
        self.f=[ImageTk.PhotoImage(i) for i in ImageSequence.Iterator(Image.open(p))]
        self.i=0; self.animate()
    def animate(self):
        self.configure(image=self.f[self.i])
        self.i=(self.i+1)%len(self.f)
        self.after(120,self.animate)

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.geometry("400x450")
        self.title("Secure Anime Assistant")
        Avatar(self,os.path.join(ASSETS,"anime_idle.gif")).pack()
        ctk.CTkButton(self,text="Start Listening",command=self.start).pack(pady=20)
    def start(self):
        speak("I am listening")
        Recognizer().start()

app=App()
app.mainloop()


