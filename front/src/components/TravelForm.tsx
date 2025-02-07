"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";

export default function TravelForm() {
  const [input, setInput] = useState("");
  const [result, setResult] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    // Ici, vous devrez implémenter l'appel à votre API de traitement NLP
    // Pour l'instant, nous allons simplement simuler une réponse
    setResult(`Traitement de la requête : "${input}"`);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label
          htmlFor="travelQuery"
          className="block text-sm font-medium text-gray-700 mb-1"
        >
          Entrez votre demande de voyage
        </label>
        <Textarea
          id="travelQuery"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ex: Je voudrais aller de Paris à Lyon"
          className="w-full"
          rows={4}
        />
      </div>
      <Button type="submit" className="w-full">
        Traiter la demande
      </Button>
      {result && (
        <div className="mt-4 p-4 bg-gray-100 rounded-md">
          <h2 className="text-lg font-semibold mb-2">Résultat :</h2>
          <p>{result}</p>
        </div>
      )}
    </form>
  );
}
