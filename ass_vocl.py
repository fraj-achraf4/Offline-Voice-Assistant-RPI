import os
import subprocess
import json
import RPi.GPIO as GPIO
import datetime
import time
from vosk import Model, KaldiRecognizer
import pyaudio

# Configuration des GPIO pour les LEDs
LED_PIN_1 = 18
LED_PIN_2 = 23
GPIO.setmode(GPIO.BCM)
GPIO.setup(LED_PIN_1, GPIO.OUT)
GPIO.setup(LED_PIN_2, GPIO.OUT)

# Dossier contenant les fichiers audio
MUSIC_DIR = "/home/pi/music"
music_files = [os.path.join(MUSIC_DIR, f) for f in os.listdir(MUSIC_DIR) if f.endswith(".mp3")]
current_track = 0

# Variable pour stocker le processus de lecture de musique
music_process = None

# ParamÃ¨tres d'enregistrement
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 16000
CHUNK = 1024

# Ã‰tat de l'application
app_active = False  # False = closed, True = open

# Charger le modÃ¨le Vosk
model = Model("vosk-model-small-en-us-0.15")
recognizer = KaldiRecognizer(model, RATE)

# Initialiser PyAudio
audio = pyaudio.PyAudio()
stream = audio.open(format=FORMAT, channels=CHANNELS, rate=RATE, input=True, frames_per_buffer=CHUNK)

def speak(text):
    subprocess.run(["espeak", text])

def open_services():
    global app_active
    app_active = True
    speak("Services are now open. How can I help you?")
    return "Services opened"

def close_services():
    global app_active, music_process
    app_active = False
    
    # Stop any playing music
    if music_process:
        music_process.terminate()
        music_process = None
    
    # Turn off all LEDs
    GPIO.output(LED_PIN_1, GPIO.LOW)
    GPIO.output(LED_PIN_2, GPIO.LOW)
    
    speak("All services are now closed.")
    return "Services closed"

# Fonctions pour les commandes
def turn_on_led_1():
    if not app_active:
        return "Services are closed. Say 'hello' to open them."
    GPIO.output(LED_PIN_1, GPIO.HIGH)
    return "LED 1 turned on."

def turn_off_led_1():
    if not app_active:
        return "Services are closed. Say 'hello' to open them."
    GPIO.output(LED_PIN_1, GPIO.LOW)
    return "LED 1 turned off."

def turn_on_led_2():
    if not app_active:
        return "Services are closed. Say 'hello' to open them."
    GPIO.output(LED_PIN_2, GPIO.HIGH)
    return "LED 2 turned on."

def turn_off_led_2():
    if not app_active:
        return "Services are closed. Say 'hello' to open them."
    GPIO.output(LED_PIN_2, GPIO.LOW)
    return "LED 2 turned off."

def tell_time():
    if not app_active:
        return "Services are closed. Say 'hello' to open them."
    current_time = datetime.datetime.now().strftime('%H:%M')
    speak(f"The time is {current_time}")
    return f"The time is {current_time}."

def play_music(file):
    global music_process
    if not app_active:
        return "Services are closed. Say 'hello' to open them."
    if music_process:
        music_process.terminate()
    music_process = subprocess.Popen(["mpg123", file])
    return f"Playing {file}."

def next_track():
    global current_track
    if not app_active:
        return "Services are closed. Say 'hello' to open them."
    current_track = (current_track + 1) % len(music_files)
    play_music(music_files[current_track])
    return f"Playing next track: {os.path.basename(music_files[current_track])}"

def previous_track():
    global current_track
    if not app_active:
        return "Services are closed. Say 'hello' to open them."
    current_track = (current_track - 1) % len(music_files)
    play_music(music_files[current_track])
    return f"Playing previous track: {os.path.basename(music_files[current_track])}"

def stop_music():
    global music_process
    if not app_active:
        return "Services are closed. Say 'hello' to open them."
    if music_process:
        music_process.terminate()
        music_process = None
        return "Music stopped."
    return "No music is playing."
def say_thank_you():
    return "You're welcome! Have a great day."
# Commandes disponibles
COMMANDS = {
    "hello": open_services,
    "goodbye": close_services,
    "bye": close_services,
    "up one": turn_on_led_1,
    "down one": turn_off_led_1,
    "up two": turn_on_led_2,
    "up to": turn_on_led_2,
    "down two": turn_off_led_2,
    "down to": turn_off_led_2,
    "what time is it": tell_time,
    "tell me the time": tell_time,
    "play music": lambda: play_music(music_files[current_track]),
    "next": next_track,
    "previous": previous_track,
    "stop": stop_music,
    "thank you": say_thank_you,  # RÃ©pondre Ã  "thank you"
    "thanks": say_thank_you,  # RÃ©pondre Ã  "thanks"
}

print("System is currently closed. Say password.")
speak("System is currently closed. Say password to open services.")

try:
    while True:
        # Lire les donnÃ©es audio
        data = stream.read(CHUNK)

        # Transcrire l'audio avec Vosk
        if recognizer.AcceptWaveform(data):
            result = recognizer.Result()
            result_dict = json.loads(result)
            if 'text' in result_dict:
                recognized_text = result_dict['text']
                print(f"You said: {recognized_text}")

                # ExÃ©cuter la commande correspondante
                for command, action in COMMANDS.items():
                    if command in recognized_text.lower():
                        response = action()
                        print(response)
                        break
                else:
                    if app_active:
                        print("Command not recognized.")
                    else:
                        print("Services are closed. Say password to open services..")

except KeyboardInterrupt:
    print("Stopping the program.")
finally:
    # Nettoyer et fermer
    if music_process:
        music_process.terminate()
    stream.stop_stream()
    stream.close()
    audio.terminate()
    GPIO.cleanup()
