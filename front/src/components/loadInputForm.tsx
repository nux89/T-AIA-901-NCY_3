"use client";

import { Button } from "@/components/ui/button";
import { Upload } from "lucide-react";
import { useState } from "react";

export default function LoadInputForm() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [result, setResult] = useState("");

  const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file && file.type.startsWith("audio/")) {
      setSelectedFile(file);
      setUploadError(null);
    } else {
      setUploadError("Veuillez sélectionner un fichier audio valide.");
    }
  };

  const sendAudioToApi = async (audioFile: File) => {
    setIsUploading(true);
    setUploadError(null);

    try {
      const formData = new FormData();
      formData.append("audio", audioFile);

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
      setResult(`Transcription : ${data.transcription}`);
    } catch (error: any) {
      setUploadError(
        error.message || "Une erreur est survenue lors de l'envoi."
      );
    } finally {
      setIsUploading(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (selectedFile) {
      await sendAudioToApi(selectedFile);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="flex flex-col items-center space-y-4">
        <input
          type="file"
          accept="audio/*"
          onChange={handleFileChange}
          className="hidden"
          id="audio-file"
        />
        <label htmlFor="audio-file">
          <Button
            type="button"
            className="w-16 h-16 rounded-full bg-blue-500 hover:bg-blue-600"
            onClick={() => document.getElementById("audio-file")?.click()}
          >
            <Upload className="w-8 h-8" />
          </Button>
        </label>
        <p className="text-sm text-gray-500">
          {selectedFile
            ? selectedFile.name
            : "Cliquez pour sélectionner un fichier audio"}
        </p>
        {selectedFile && (
          <Button type="submit" disabled={isUploading}>
            Envoyer le fichier
          </Button>
        )}
      </div>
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
          <p>{JSON.stringify(result)}</p>
        </div>
      )}
    </form>
  );
}
