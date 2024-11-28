from pydub import AudioSegment
from pydub.silence import split_on_silence
import pyttsx3  # Pour la synthèse vocale
import speech_recognition as sr
from langdetect import detect

def split_audio_on_silence(audio_path):
    """Divise un fichier audio en segments basés sur le silence."""
    sound = AudioSegment.from_wav(audio_path)
    chunks = split_on_silence(
        sound,
        min_silence_len=500,  # Détection de silence d'au moins 500 ms
        silence_thresh=sound.dBFS - 14,  # Le seuil de silence
        keep_silence=250  # Conserver un peu de silence à la fin de chaque chunk
    )
    return chunks

def text_to_speech(text, language='fr'):
    """Convertit du texte en synthèse vocale et sauvegarde en fichier audio."""
    engine = pyttsx3.init()
    engine.setProperty('rate', 150)  # Vitesse de la voix
    engine.setProperty('voice', f"{language}")
    engine.say(text)
    engine.save_to_file(text, 'output_audio.mp3')  # Sauvegarder en fichier audio
    engine.runAndWait()

def speech_to_text_from_audio(audio_path):
    """Transcrit un fichier audio WAV en texte."""
    recognizer = sr.Recognizer()
    print(f"Tentative de traitement de l'audio : {audio_path}")

    # Charger l'audio depuis un fichier
    with sr.AudioFile(audio_path) as source:
        audio = recognizer.record(source)  # Charger l'intégralité de l'audio

    try:
        # Reconnaître le discours en utilisant Google Web Speech API
        texte = recognizer.recognize_google(audio, language="fr-FR")
        print("Transcription réussie :", texte)

        # Détection automatique de la langue
        detected_language = detect(texte)
        print(f"Langue détectée : {detected_language}")

        return {
            "text": texte,
            "language": detected_language
        }

    except sr.UnknownValueError:
        raise ValueError("Google Speech Recognition n'a pas compris l'audio.")
    except sr.RequestError as e:
        raise RuntimeError(f"Erreur lors de la demande à Google Speech Recognition : {e}")
    except Exception as e:
        raise RuntimeError(f"Une erreur inattendue est survenue : {e}")
