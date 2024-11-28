'use client'

import { useState, useEffect, useCallback, useRef } from 'react'
import { Button } from "@/components/ui/button"
import { Mic, MicOff } from 'lucide-react'

export default function VoiceInputForm() {
  const [isListening, setIsListening] = useState(false)
  const [transcript, setTranscript] = useState('')
  const [result, setResult] = useState('')
  const [isUploading, setIsUploading] = useState(false)
  const [uploadError, setUploadError] = useState<string | null>(null)

  const recognitionRef = useRef<SpeechRecognition | null>(null)
  const mediaRecorderRef = useRef<MediaRecorder | null>(null)
  const audioChunksRef = useRef<Blob[]>([])

  useEffect(() => {
    if (typeof window !== 'undefined' && ('SpeechRecognition' in window || 'webkitSpeechRecognition' in window)) {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
      recognitionRef.current = new SpeechRecognition()
      recognitionRef.current.continuous = true
      recognitionRef.current.interimResults = true
      recognitionRef.current.lang = 'fr-FR'

      recognitionRef.current.onresult = (event) => {
        const current = event.resultIndex
        const transcriptEvent = event.results[current][0].transcript
        setTranscript(transcriptEvent)
      }
    }

    return () => {
      if (recognitionRef.current) {
        recognitionRef.current.stop()
      }
      if (mediaRecorderRef.current) {
        mediaRecorderRef.current.stop()
      }
    }
  }, [])

  const startRecording = async () => {
    audioChunksRef.current = []
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    mediaRecorderRef.current = new MediaRecorder(stream)

    mediaRecorderRef.current.ondataavailable = (event) => {
      audioChunksRef.current.push(event.data)
    }

    mediaRecorderRef.current.onstop = async () => {
      const audioBlob = new Blob(audioChunksRef.current, { type: mediaRecorderRef.current?.mimeType || 'audio/webm' })
      await sendAudioToApi(audioBlob)
    }

    mediaRecorderRef.current.start()
  }

  const stopRecording = () => {
    if (mediaRecorderRef.current) {
      mediaRecorderRef.current.stop()
    }
  }

  const toggleListening = useCallback(() => {
    if (isListening) {
      if (recognitionRef.current) {
        recognitionRef.current.stop()
      }
      stopRecording()
      setIsListening(false)
    } else {
      if (recognitionRef.current) {
        recognitionRef.current.start()
      }
      startRecording()
      setIsListening(true)
      setResult('')
    }
  }, [isListening])

  const sendAudioToApi = async (audioBlob: Blob) => {
    setIsUploading(true)
    setUploadError(null)

    try {
      const formData = new FormData()
      formData.append('audio', audioBlob, 'audio.webm')

      const response = await fetch('http://localhost:8000/api/speech/', {
        method: 'POST',
        body: formData,
      })

      console.log(response)

      if (!response.ok) {
        const errorMessage = await response.text();
        throw new Error(errorMessage || 'Échec de l\'envoi du fichier audio.')
      }

      const data = await response.json()
      setResult(`Transcription : ${data.transcription}`)
    } catch (error: any) {
      setUploadError(error.message || 'Une erreur est survenue lors de l\'envoi.')
    } finally {
      setIsUploading(false)
    }
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    // Soumission manuelle si nécessaire
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="flex flex-col items-center space-y-4">
        <Button
          type="button"
          onClick={toggleListening}
          className={`w-16 h-16 rounded-full ${isListening ? 'bg-red-500 hover:bg-red-600' : 'bg-blue-500 hover:bg-blue-600'}`}
        >
          {isListening ? <MicOff className="w-8 h-8" /> : <Mic className="w-8 h-8" />}
        </Button>
        <p className="text-sm text-gray-500">
          {isListening ? 'Cliquez pour arrêter l\'enregistrement' : 'Cliquez pour commencer l\'enregistrement'}
        </p>
      </div>
      {transcript && (
        <div className="mt-4 p-4 bg-gray-100 rounded-md">
          <h2 className="text-lg font-semibold mb-2">Transcription :</h2>
          <p>{transcript}</p>
        </div>
      )}
      {isUploading && (
        <div className="mt-4 p-4 bg-yellow-100 rounded-md">
          <p>Envoi du fichier en cours...</p>
        </div>
      )}
      {uploadError && (
        <div className="mt-4 p-4 bg-red-100 rounded-md">
          <p>Erreur : {uploadError}</p>
        </div>
      )}
      {result && (
        <div className="mt-4 p-4 bg-gray-100 rounded-md">
          <h2 className="text-lg font-semibold mb-2">Résultat :</h2>
          <p>{result}</p>
        </div>
      )}
    </form>
  )
}
