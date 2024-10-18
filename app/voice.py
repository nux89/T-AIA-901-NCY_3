from flask import Flask, request, jsonify
import speech_recognition as sr
from werkzeug.utils import secure_filename
import os

app = Flask(__name__)

# Configuration pour le téléchargement de fichiers
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'wav', 'mp3', 'ogg', 'flac'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def recognize_speech_from_file(file_path):
    recognizer = sr.Recognizer()
    
    with sr.AudioFile(file_path) as source:
        audio = recognizer.record(source)
    
    try:
        text = recognizer.recognize_google(audio, language="fr-FR")
        return text
    except sr.UnknownValueError:
        return "Désolé, je n'ai pas pu comprendre l'audio."
    except sr.RequestError as e:
        return f"Erreur lors de la requête au service de reconnaissance vocale ; {e}"

@app.route('/analyze_audio', methods=['POST'])
def analyze_audio():
    if 'file' not in request.files:
        return jsonify({"error": "Aucun fichier n'a été téléchargé"}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({"error": "Aucun fichier sélectionné"}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        text = recognize_speech_from_file(file_path)
        
        # Supprimez le fichier après l'analyse
        os.remove(file_path)
        
        return jsonify({"text": text})
    
    return jsonify({"error": "Type de fichier non autorisé"}), 400

if __name__ == '__main__':
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    app.run(debug=True)
