from utils.speech_to_text import split_audio_on_silence, text_to_speech, speech_to_text_from_audio
from pathlib import Path

# Définir le chemin du fichier audio
audio_file_path = Path("./uploaded_files/audio.wav")  # Remplacez par le nom exact de votre fichier

# Vérifier si le fichier existe
if not audio_file_path.exists():
    print(f"Le fichier {audio_file_path} n'existe pas. Assurez-vous que le fichier est dans le dossier.")
else:
    try:
        # Test de la division en segments basés sur le silence
        print("Test de split_audio_on_silence...")
        chunks = split_audio_on_silence(audio_file_path)
        print(f"Nombre de segments trouvés : {len(chunks)}")

        # Sauvegarder les segments découpés (optionnel)
        output_folder = Path("output_chunks")
        output_folder.mkdir(exist_ok=True)
        for i, chunk in enumerate(chunks):
            chunk_file = output_folder / f"chunk_{i}.wav"
            chunk.export(chunk_file, format="wav")
            print(f"Segment sauvegardé : {chunk_file}")

        # Test de la transcription en texte
        print("Test de speech_to_text_from_audio...")
        transcription = speech_to_text_from_audio(audio_file_path)
        print(f"Transcription : {transcription['text']}")
        print(f"Langue détectée : {transcription['language']}")

        # Test de la synthèse vocale
        print("Test de text_to_speech...")
        text = "Bonjour, ceci est un test de synthèse vocale."
        text_to_speech(text)
        print("Synthèse vocale terminée, fichier audio généré : output_audio.mp3")

    except Exception as e:
        print(f"Une erreur est survenue lors du test : {e}")
