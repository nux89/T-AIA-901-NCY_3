from fastapi import FastAPI, File, UploadFile, HTTPException
from pathlib import Path
from fastapi.middleware.cors import CORSMiddleware
from google.cloud import speech
import os
import tempfile
from utils.speech_to_text import speech_to_text_from_audio

app = FastAPI()

# Répertoire pour sauvegarder les fichiers audio
UPLOAD_FOLDER = Path("uploaded_files")
UPLOAD_FOLDER.mkdir(exist_ok=True)

# Configuration Google Cloud Speech-to-Text
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = 'google_secret_key.json'
client = speech.SpeechClient()

# Configuration du middleware CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Origines autorisées
    allow_credentials=True,
    allow_methods=["*"],  # Méthodes autorisées (GET, POST, etc.)
    allow_headers=["*"],  # En-têtes autorisés
)

@app.post("/api/speech/")
async def speech(audio: UploadFile = File(...)):
    """Endpoint pour recevoir un fichier audio et le transcrire en texte."""
    if audio.content_type != "audio/wav":
        raise HTTPException(status_code=400, detail="Le fichier doit être au format WAV.")

    try:

                # Sauvegarder le fichier reçu dans le dossier
        file_path = UPLOAD_FOLDER / audio.filename
        with file_path.open("wb") as f:
            f.write(await audio.read())
        print(f"Fichier sauvegardé : {file_path}")

        # Sauvegarder temporairement le fichier
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_audio:
            temp_audio.write(await audio.read())
            temp_audio_path = temp_audio.name

        # Transcrire l'audio en texte
        transcription_result = speech_to_text_from_audio(temp_audio_path)

        # Supprimer le fichier temporaire après traitement
        os.remove(temp_audio_path)

        return {
            "success": True,
            "transcription": transcription_result["text"],
            "language": transcription_result["language"]
        }

    except ValueError as ve:
        raise HTTPException(status_code=422, detail=str(ve))
    except RuntimeError as re:
        raise HTTPException(status_code=500, detail=str(re))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Une erreur inattendue est survenue : {str(e)}")


@app.get("/api/")
async def root():
    return {"message": "Hello World"}
