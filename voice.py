import speech_recognition as sr # type: ignore
from google.cloud import speech
from pydub import AudioSegment
import io

def recognize_speech():
    # Create a recognizer object
    recognizer = sr.Recognizer()

    # Use the default microphone as the audio source
    with sr.Microphone() as source:
        print("Listening... Speak now.")
        
        # Adjust for ambient noise and set a timeout
        recognizer.adjust_for_ambient_noise(source, duration=1)
        audio = recognizer.listen(source, timeout=5, phrase_time_limit=15)

    try:
        # Use Google's speech recognition
        print("Recognizing...")
        text = recognizer.recognize_google(audio)
        print(f"You said: {text}")
        return text
    except sr.UnknownValueError:
        print("Sorry, I couldn't understand that.")
        return None
    except sr.RequestError as e:
        print(f"Could not request results from the speech recognition service; {e}")
        return None

# Example usage
if __name__ == "__main__":
    result = recognize_speech()
    if result:
        print(f"Recognized text: {result}")
