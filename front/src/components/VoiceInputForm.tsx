"use client";

import { Button } from "@/components/ui/button";
import { Clock, MapPin, Mic, MicOff } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";

export default function VoiceInputForm() {
  const [isListening, setIsListening] = useState(false);
  const [transcript, setTranscript] = useState("");
  const [result, setResult] = useState<any | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);

  const recognitionRef = useRef<SpeechRecognition | null>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);

  useEffect(() => {
    if (
      typeof window !== "undefined" &&
      ("SpeechRecognition" in window || "webkitSpeechRecognition" in window)
    ) {
      const SpeechRecognition =
        window.SpeechRecognition || window.webkitSpeechRecognition;
      recognitionRef.current = new SpeechRecognition();
      recognitionRef.current.continuous = true;
      recognitionRef.current.interimResults = true;
      recognitionRef.current.lang = "fr-FR";

      recognitionRef.current.onresult = (event) => {
        const current = event.resultIndex;
        const transcriptEvent = event.results[current][0].transcript;
        setTranscript(transcriptEvent);
      };
    }

    return () => {
      if (recognitionRef.current) {
        recognitionRef.current.stop();
      }
      if (mediaRecorderRef.current) {
        mediaRecorderRef.current.stop();
      }
    };
  }, []);

  const startRecording = async () => {
    audioChunksRef.current = [];
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorderRef.current = new MediaRecorder(stream);

    mediaRecorderRef.current.ondataavailable = (event) => {
      audioChunksRef.current.push(event.data);
    };

    mediaRecorderRef.current.onstop = async () => {
      const audioBlob = new Blob(audioChunksRef.current, {
        type: mediaRecorderRef.current?.mimeType || "audio/webm",
      });
      await sendAudioToApi(audioBlob);
    };

    mediaRecorderRef.current.start();
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current) {
      mediaRecorderRef.current.stop();
    }
  };

  const toggleListening = useCallback(() => {
    if (isListening) {
      if (recognitionRef.current) {
        recognitionRef.current.stop();
      }
      stopRecording();
      setIsListening(false);
    } else {
      if (recognitionRef.current) {
        recognitionRef.current.start();
      }
      startRecording();
      setIsListening(true);
      setResult(null);
    }
  }, [isListening]);

  const sendAudioToApi = async (audioBlob: Blob) => {
    setIsUploading(true);
    setUploadError(null);

    try {
      const formData = new FormData();
      formData.append("audio", audioBlob, "audio.webm");

      const response = await fetch("http://localhost:8000/api/speech/", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        const errorMessage = await response.text();
        throw new Error(errorMessage || "Échec de l'envoi du fichier audio.");
      }

      const data = await response.json();
      console.log(data);

      if (data.success === false) {
        const errorMessage =
          data.message || "Une erreur est survenue lors de l'analyse.";
        throw new Error(errorMessage);
      }
      setResult(data.shortest_trip);
    } catch (error: any) {
      setUploadError(
        error.message || "Une erreur est survenue lors de l'analyse."
      );
    } finally {
      setIsUploading(false);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="space-y-6 max-w-4xl mx-auto p-4 bg-white rounded-lg shadow-lg"
    >
      <div className="flex flex-col items-center space-y-4">
        <Button
          type="button"
          onClick={toggleListening}
          className={`w-20 h-20 rounded-full flex items-center justify-center transition-all ${
            isListening
              ? "bg-red-500 hover:bg-red-600"
              : "bg-blue-500 hover:bg-blue-600"
          }`}
        >
          {isListening ? (
            <MicOff className="w-10 h-10 text-white" />
          ) : (
            <Mic className="w-10 h-10 text-white" />
          )}
        </Button>
        <p className="text-gray-600 text-sm">
          {isListening
            ? "Cliquez pour arrêter l'enregistrement"
            : "Cliquez pour commencer l'enregistrement"}
        </p>
      </div>

      {transcript && (
        <div className="p-4 bg-gray-100 rounded-md">
          <h2 className="text-lg font-semibold mb-2">Transcription :</h2>
          <p>{transcript}</p>
        </div>
      )}

      {isUploading && (
        <div className="p-4 bg-yellow-100 text-yellow-900 rounded-md">
          <p>Envoi du fichier en cours...</p>
        </div>
      )}

      {uploadError && (
        <div className="p-4 bg-red-100 text-red-900 rounded-md">
          <p>
            Il y'a un problème dans l'analyse de votre trajet : {uploadError}
          </p>
        </div>
      )}

      {result && (
        <div className="p-6 bg-gray-50 rounded-md shadow-md">
          <h2 className="text-xl font-semibold mb-3">Trajet le plus court</h2>
          <p className="text-gray-700">
            <strong>Départ :</strong> {result.departure}
          </p>
          <p className="text-gray-700">
            <strong>Arrivée :</strong> {result.arrival}
          </p>
          <p className="text-gray-700">
            <strong>Distance totale :</strong> {result.total_distance} km
          </p>

          <div className="mt-4">
            <h3 className="text-lg font-medium mb-2">Détails du trajet :</h3>
            <ul className="space-y-3">
              {result.details.map((detail: any, index: number) => (
                <li
                  key={index}
                  className="flex justify-between items-center p-3 bg-white rounded-md shadow-sm w-full flex-wrap"
                >
                  <div className="flex items-center space-x-3 flex-wrap">
                    <MapPin className="text-blue-500 w-5 h-5" />
                    <span className="font-medium text-sm">{detail[0]}</span>
                    <span className="text-gray-500">→</span>
                    <span className="font-medium text-sm">{detail[1]}</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <Clock className="text-gray-500 w-5 h-5" />
                    <span className="text-gray-700 text-sm">{detail[3]}</span>
                  </div>
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </form>
  );
}
