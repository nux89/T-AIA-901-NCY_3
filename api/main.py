from fastapi import FastAPI, File, UploadFile, HTTPException
from pathlib import Path
from fastapi.middleware.cors import CORSMiddleware
import os
import tempfile
import logging
import subprocess
from utils.speech_to_text import speech_to_text_from_audio
from modules.nlp_utils import text_extraction
from modules.djikstra_utils import get_trajet_avec_etape
from modules.djikstra_utils import get_trajet
from utils.trajet_executor import execute_trajets


logging.basicConfig(level=logging.INFO)

app = FastAPI()

UPLOAD_FOLDER = Path("uploaded_files")
UPLOAD_FOLDER.mkdir(exist_ok=True)

os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = 'google_secret_key.json'

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def convert_to_wav(input_path: str, output_path: str):
    """Convertit un fichier audio en WAV compatible."""
    try:
        subprocess.run([
            "ffmpeg", "-i", input_path, "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", output_path
        ], check=True)
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Erreur lors de la conversion audio : {str(e)}")

@app.post("/api/speech/")
async def speech(audio: UploadFile = File(...)):
    logging.info(f"Fichier reçu : {audio.filename}, Type : {audio.content_type}")

    if audio.content_type not in ["audio/wav", "audio/webm", "audio/opus"]:
        raise HTTPException(status_code=400, detail="Le fichier doit être au format WAV, WebM ou Opus.")

    try:
        # Sauvegarder temporairement le fichier original
        with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as temp_audio:
            temp_audio.write(await audio.read())
            temp_audio_path = temp_audio.name
            logging.info(f"Fichier temporaire : {temp_audio_path}")

        # Convertir en WAV
        converted_audio_path = temp_audio_path.replace(".webm", ".wav")
        convert_to_wav(temp_audio_path, converted_audio_path)

        # Transcrire l'audio en texte
        transcription_result = speech_to_text_from_audio(converted_audio_path)

        # Nettoyage
        os.remove(temp_audio_path)
        os.remove(converted_audio_path)

        # Construire le dataframe 
        import pandas as pd
        # Lire le fichier parquet
        df = pd.read_parquet("../data/liste-des-gares.parquet")

        # Utilsier la fonction pour extraire les informations
        liste_des_gares = text_extraction(transcription_result["text"], df)

        logging.info(liste_des_gares)

        # Exécuter les trajets et récupérer le plus court
        shortest_trip = execute_trajets(liste_des_gares)

        logging.info(shortest_trip)

        if shortest_trip:
            return {
                "success": True,
                "transcription": liste_des_gares,
                "language": transcription_result["language"],
                "shortest_trip": shortest_trip,
            }
        else:
            raise HTTPException(status_code=404, detail="Aucun trajet trouvé.")

    except ValueError as ve:
        raise HTTPException(status_code=422, detail=str(ve))
    except RuntimeError as re:
        raise HTTPException(status_code=500, detail=str(re))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Une erreur inattendue est survenue : {str(e)}")
