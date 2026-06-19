import os
import requests
import speech_recognition as sr
import time

API_KEY = "AIzaSyCWdHuqH6UXDh0ErT2dwIbsxlzca_IWd4E"
#personality function
def handle_personality(command):
    if "who are you" in command or "what is your name" in command:
        return "I am Nova, your personal AI assistant, created and trained by God Navaneeth."

    elif "who made you" in command or "who created you" in command:
        return "I was created by God Navaneeth."

    elif "your name" in command:
        return "My name is Nova."

    return None
#filter function
import re

def clean_text(text):
    # Remove markdown symbols
    text = re.sub(r'\*\*|\*|#|`', '', text)

    # Remove extra spaces
    text = re.sub(r'\s+', ' ', text)

    # Optional: remove bullet points
    text = text.replace("-", "")

    return text.strip()
#  Speak function
def speak(text):
    print("Assistant:", text)
    os.system(f'espeak "{text}"')

#  Listen function
def listen():
    r = sr.Recognizer()
    
     try:
        with sr.Microphone(device_index=1) as source:
            print("Listening...")
            r.adjust_for_ambient_noise(source, duration=1)
            audio = r.listen(source)
    except Exception as e:
        print("Mic error:", e)
        return ""

    try:
        text = r.recognize_google(audio, language="en-IN")
        print("You said:", text)
        return text.lower()
    except Exception as e:
        print("Error:", e)
        return ""
#  Capture image
def capture_image():
    file_path = "image.jpg"
    os.system(f"rpicam-still -o {file_path} --nopreview")
    return file_path

# Analyze image using Gemini
def analyze_image(image_path):
    url = f"https://generativelanguage.googleapis.com/v1/models/gemini-2.5-flash:generateContent?key={API_KEY}"

    with open(image_path, "rb") as img:
        image_data = base64.b64encode(img.read()).decode("utf-8")

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": "Describe this image in 1 to 2 sentences only."},
                    {
                        "inline_data": {
                            "mime_type": "image/jpeg",
                            "data": image_data
                        }
                    }
                ]
            }
        ]
    }

    response = requests.post(url, json=payload)
    result = response.json()

    try:
        text = result["candidates"][0]["content"]["parts"][0]["text"]

        text = clean_text(text)
         #  limit length

        speak(text)
    except Exception as e:
        print(result)
        print(e)
        speak("Error analyzing image")
#gemini function
def ask_gemini(question):
    url = f"https://generativelanguage.googleapis.com/v1/models/gemini-2.5-flash:generateContent?key={API_KEY}"

        payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": f"""
You are Nova, a smart and friendly AI assistant.
You were created by Navaneeth.

Always answer as Nova.
If asked who you are, say:
"I am Nova, created by Navaneeth."

Keep answers SHORT, clear, and natural for speaking.

User: {question}
"""
                    }
                ]
            }
        ]
    }

    try:
        response = requests.post(url, json=payload)

        print("STATUS:", response.status_code)      # debug
        print("RAW:", response.text)                # debug

        result = response.json()

        try:
            text = result["candidates"][0]["content"]["parts"][0]["text"]
        except:
            text = "I couldn't understand that properly"

        cleaned = clean_text(text)
        speak(cleaned)

    except Exception as e:
        print("ERROR:", e)
        speak("Sorry, I couldn't answer that")

#  Main loop
while True:
    command = listen()

    if command == "":
       time.sleep(1)
       continue

    # Wake word check
    if "nova" not in command:
        continue

    # Remove wake word for cleaner processing
    command = command.replace("nova", "").strip()

    # Personality responses
    reply = handle_personality(command)
    if reply:
        speak(reply)
        continue

    if "take photo" in command or "capture" in command:
        speak("Capturing image")
        image = capture_image()

        if image:
            analyze_image(image)
            os.remove(image)

    elif "exit" in command or "stop" in command:
        speak("Goodbye")
        break

    else:
        ask_gemini(command)

