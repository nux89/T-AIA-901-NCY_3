# %%
import spacy
import re
import pandas as pd
from fuzzywuzzy import process

# Charger le modèle français
nlp = spacy.load("fr_core_news_md")

def extract_city(texte):
    # Analyser le texte
    doc = nlp(texte)
    
    # Initialiser les listes pour stocker les lieux
    lieux = []
    
    # Parcourir les entités nommées
    for ent in doc.ents:
        if ent.label_ == "LOC":
            lieux.append(ent.text)
    
    # Initialiser le dictionnaire de sortie
    itineraire = {
        "depart": None,
        "arrivee": None,
        "etapes": []
    }
    
    # Vérifier les formulations spécifiques
    pattern = r"(?:je veux |je voudrais |je souhaite |je désire )?(?:aller|me rendre|partir) (?:à|pour) (.+?) (?:en partant|depuis|à partir) de (.+)"
    match = re.search(pattern, texte, re.IGNORECASE)
    if match:
        itineraire["arrivee"] = match.group(1).strip()
        itineraire["depart"] = match.group(2).strip()
    
    # Si aucune formulation spécifique n'est trouvée, utiliser les lieux détectés
    if not itineraire["depart"] and not itineraire["arrivee"] and len(lieux) >= 2:
        itineraire["depart"] = lieux[0]
        itineraire["arrivee"] = lieux[-1]
        itineraire["etapes"] = lieux[1:-1] if len(lieux) > 2 else []
    
    return itineraire

def find_station(nom_commune, df, seuil=80):
    """
    Trouve la commune la plus similaire dans le DataFrame.
    
    :param nom_commune: Le nom de la commune extrait du texte (départ, arrivée, ou étape)
    :param df: Le DataFrame contenant la colonne 'commune'
    :param seuil: Le seuil de similarité (0-100) pour considérer une correspondance
    :return: Le libellé de la commune trouvée ou None si aucune correspondance n'est trouvée
    """
    if nom_commune is None:
        return None

    # Utiliser process.extractOne pour trouver la meilleure correspondance
    meilleure_correspondance = process.extractOne(nom_commune, df['commune'].tolist())
    
    if meilleure_correspondance and meilleure_correspondance[1] >= seuil:
        # Trouver la ligne correspondante dans le DataFrame

        ligne_correspondante = df[df['commune'] == meilleure_correspondance[0]]
        if not ligne_correspondante.empty:
            return set(ligne_correspondante['libelle'].tolist())  # Retourner la liste des libellés correspondants
    return None

def create_output_dict(itineraire, df):
    # Initialiser le dictionnaire final
    result = {
        "depart_city_extracted": itineraire["depart"]if itineraire["depart"] else {},
        "arrival_city_extracted": itineraire["arrivee"] if itineraire["arrivee"] else {},
        "step_city_extracted": {etape: [] for etape in itineraire["etapes"]},
        "departure_city_station": {},
        "arrival_city_station": {},
        "step_city_station": {}
    }
    
    # Recherche de la commune similaire pour le départ
    if itineraire["depart"]:
        commune_similaire_depart = find_station(itineraire["depart"], df)
        result["departure_city_station"] = {itineraire["depart"]: commune_similaire_depart or []}
    
    # Recherche de la commune similaire pour l'arrivée
    if itineraire["arrivee"]:
        commune_similaire_arrivee = find_station(itineraire["arrivee"], df)
        result["arrival_city_station"] = {itineraire["arrivee"]: commune_similaire_arrivee or []}
    
    # Recherche des communes similaires pour les étapes
    for etape in itineraire["etapes"]:
        etape_similaire = find_station(etape, df)
        result["step_city_station"][etape] = etape_similaire or []
    
    return result

# Fonction pour tester l'extraction d'itinéraire et la création du dictionnaire de résultats
def text_extraction(texte, df):
    itineraire = extract_city(texte)
    result = create_output_dict(itineraire, df)
    return result







