import os
import threading
import tkinter as tk
from tkinter import scrolledtext, ttk
import speech_recognition as sr
import gtts
import pygame
import time
import openai

# 🔑 Initialize OpenAI with your API key
openai.api_key = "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"
openai.api_base = "https://openrouter.ai/api/v1"

# 🎤 Speech Recognition setup
recognizer = sr.Recognizer()
mic = sr.Microphone()

# 🖥️ GUI setup
root = tk.Tk()
root.title("Personal AI Assistant")
root.geometry("600x600")
root.config(bg="#1e1e1e")

status_label = tk.Label(root, text="Ready to start", font=("Arial", 14),
                        fg="white", bg="#1e1e1e")
status_label.pack(pady=10)

chat_box = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=65, height=15,
                                     bg="#252526", fg="white", font=("Arial", 11))
chat_box.pack(padx=10, pady=10)



# 🔊 Speak function using gTTS
def speak(text):
    try:
        tts = gtts.gTTS(text, lang='hi', slow=False)
        tts.save('temp.mp3')
        pygame.mixer.init()
        sound = pygame.mixer.Sound('temp.mp3')
        sound.play()
        while pygame.mixer.get_busy():
            pygame.time.wait(100)
        os.remove('temp.mp3')
    except Exception as e:
        chat_box.insert(tk.END, f"TTS Error: {e}\n")
        chat_box.see(tk.END)

# 🎤 Listen function
def listen():
    try:
        status_label.config(text="🎤 Listening... Speak now")
        root.update()
        
        with mic as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(source, phrase_time_limit=5)
        
        status_label.config(text="🔍 Processing speech...")
        root.update()
        
        text = recognizer.recognize_google(audio, language="hi-IN")
        
        chat_box.insert(tk.END, f"You: {text}\n")
        chat_box.see(tk.END)
        status_label.config(text="✅ Ready")
        root.update()
        
        return text
        
    except sr.UnknownValueError:
        status_label.config(text="❌ Could not understand")
        speak("I didn't understand that. Please speak again.")
        return None
    except sr.RequestError as e:
        status_label.config(text="❌ Speech service error")
        speak("Speech service is not available right now.")
        return None
    except Exception as e:
        status_label.config(text=f"❌ Error: {str(e)}")
        return None

# 🤖 AI reply function
def get_ai_reply(user_text, history):
    try:
        history.append({"role": "user", "content": user_text})

        # Use OpenAI API compatible with version 0.28.0
        resp = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=history,
            max_tokens=200,
            temperature=0.8,
        )

        reply = resp.choices[0].message['content'] if resp.choices else "Mujhe samajh nahi aaya."
        history.append({"role": "assistant", "content": reply})
        return reply
    except Exception as e:
        chat_box.insert(tk.END, f"AI Error: {e}\n")
        chat_box.see(tk.END)
        return f"Sorry, technical problem hai. Error: {str(e)}"

# 🔁 Assistant loop
def assistant_loop():
    history = [{"role": "system", "content": "You are a friendly personal assistant. Reply in Hinglish."}]
    speak("Hello! Main aapka personal AI assistant hoon. Mujhse kuch bhi poochh sakte ho.")
    
    while True:
        user_text = listen()
        if not user_text:
            continue
            
        if any(word in user_text.lower() for word in ["stop", "exit", "band", "ruk", "enough"]):
            speak("Theek hai, bye! Aapse baat karke accha laga.")
            break
        
        status_label.config(text="🤖 AI Thinking...")
        root.update()
        
        reply = get_ai_reply(user_text, history)
        

        
        status_label.config(text="🗣️ AI Speaking...")
        root.update()
        
        speak(reply)
        
        status_label.config(text="✅ Ready")
        root.update()

# ▶️ Start assistant
def start_assistant():
    threading.Thread(target=assistant_loop, daemon=True).start()

# Test TTS button
def test_tts():
    speak("This is a test message. Please adjust my voice settings until I sound clear.")

test_button = tk.Button(root, text="Test Voice", font=("Arial", 10),
                        bg="green", fg="white", command=test_tts)
test_button.pack(pady=5)

# 🔘 Start button
start_button = tk.Button(root, text="Start Assistant", font=("Arial", 12),
                         bg="#007acc", fg="white", command=start_assistant)
start_button.pack(pady=10)

# ❌ Proper close
def on_closing():
    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_closing)

# 🏃 Run GUI
root.mainloop()