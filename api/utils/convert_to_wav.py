import subprocess

def convert_to_wav(input_path: str, output_path: str):
    """Convertit un fichier audio en WAV compatible."""
    try:
        subprocess.run([
            "ffmpeg", "-i", input_path, "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", output_path
        ], check=True)
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Erreur lors de la conversion audio : {str(e)}")
