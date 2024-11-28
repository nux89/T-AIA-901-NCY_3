import pandas as pd
import random
import re
import json

def generate_templates_no_location():
    templates = [
        "{transport} est {etat}",
        "Il {meteo} {moment}",
        "Je suis {humeur} {moment}",
        "Je dois {activite} {moment}",
        "Le temps est {meteo} {moment}",
        "Cette journée est {humeur}",
        "Les transports sont {etat} {moment}",
        "Je me sens {humeur} depuis {moment}",
        "Il faut {activite} {moment}",
        "La météo annonce {meteo} pour {moment}",
        "Je vais {activite} {moment}",
        "Le {transport} circule {etat}",
        "La circulation est {etat} {moment}"
    ]
    
    values = {
        'moment': ['aujourd\'hui', 'ce matin', 'ce soir', 'demain', 'en ce moment', 'maintenant'],
        'transport': ['train', 'bus', 'métro', 'tramway', 'RER', 'TGV'],
        'etat': ['en retard', 'à l\'heure', 'annulé', 'supprimé', 'bondé', 'vide', 'perturbé', 'normal'],
        'meteo': ['fait soleil', 'pleut', 'neige', 'fait beau', 'fait gris', 'fait froid', 'fait chaud'],
        'humeur': ['fatigué', 'content', 'stressé', 'en forme', 'détendu', 'énervé', 'pressé'],
        'activite': ['faire les courses', 'travailler', 'me reposer', 'ranger', 'cuisiner', 'dormir', 'étudier']
    }
    
    noise_dataset = []
    for template in templates:
        placeholders = re.findall(r'\{(\w+)\}', template)
        for _ in range(5):  # Générer 5 variations par template
            replacements = {p: random.choice(values[p]) for p in placeholders}
            text = template.format(**replacements)
            noise_dataset.append({"text": text, "entities": []})
    return noise_dataset

def generate_ner_dataset(dataframe, min_samples=1000, noise_ratio=0.2):
    templates = [
        # Questions directes
        "Comment aller de {source} à {destination} ?",
        "Quel est le trajet entre {source} et {destination} ?",
        "Y a-t-il une liaison directe {source} - {destination} ?",
        "Existe-t-il un train direct de {source} à {destination} ?",
        
        # Questions inversées
        "Pour aller à {destination} depuis {source}, quel train prendre ?",
        "Je cherche la liaison {destination} au départ de {source}",
        
        # Phrases affirmatives
        "Je dois me rendre de {source} à {destination}",
        "Je voudrais réserver un billet {source} - {destination}",
        "Je cherche un train {source} direction {destination}",
        "Je dois rejoindre {destination} en partant de {source}",
        
        # Formulations alternatives
        "Train {source} vers {destination}",
        "{destination} au départ de {source}",
        "Liaison {source} - {destination}",
        "Trajet {source} jusqu'à {destination}",
        
        # Questions sur les horaires
        "À quelle heure part le prochain train de {source} pour {destination} ?",
        "Horaires des trains {source} - {destination}",
        "Quand part le premier train de {source} vers {destination} ?",
        
        # Questions sur les prix
        "Prix du billet {source} - {destination}",
        "Tarif pour aller de {source} à {destination}",
        "Combien coûte un aller simple {source} - {destination} ?",
        
        # Questions sur la durée
        "Durée du trajet entre {source} et {destination}",
        "Temps de parcours {source} - {destination}",
        "Combien de temps pour aller de {source} à {destination} ?",

        # Templates avec étapes
        "Je cherche un train de {source} à {destination} en passant par {intermediate}",
        "Trajet {source} - {intermediate} - {destination}",
        "Comment aller de {source} à {destination} via {intermediate} ?",
        "Y a-t-il une correspondance à {intermediate} entre {source} et {destination} ?",
        "Je dois faire {source} - {intermediate} puis {intermediate} - {destination}",
        "Itinéraire {source} → {intermediate} → {destination}",
        "De {source}, je dois passer par {intermediate} avant d'arriver à {destination}",
        "Ma correspondance est à {intermediate} entre {source} et {destination}",
        "Je cherche les horaires {source}-{intermediate} puis {intermediate}-{destination}",
        "Train avec escale à {intermediate} pour aller de {source} à {destination}"
    ]
    
    dataset = []
    try:
        locations = list(set(dataframe['commune'].tolist() + dataframe['libelle'].tolist()))
    except KeyError as e:
        raise KeyError(f"Colonnes requises manquantes dans le dataframe: {e}")
    
    if len(locations) < 3:
        raise ValueError("Pas assez de locations uniques dans le dataframe")
    
    location_samples = int(min_samples * (1 - noise_ratio))
    noise_samples = min_samples - location_samples
    
    # Génération des phrases avec lieux
    while len(dataset) < location_samples:
        locations_sample = random.sample(locations, 3)
        source, destination, intermediate = locations_sample
        template = random.choice(templates)
        
        try:
            text = template.format(source=source, destination=destination, intermediate=intermediate)
            tokens = [token for token in re.split(r'\s+', text.strip()) if token]
            
            entities = []
            label_map = {"SOURCE": source, "DESTINATION": destination, "VIA": intermediate}
            
            # Vérification des chevauchements
            used_spans = set()
            for label, loc in label_map.items():
                if loc in text:
                    start = text.index(loc)
                    end = start + len(loc)
                    span = (start, end)
                    
                    if not any(s[0] <= start < s[1] or s[0] < end <= s[1] for s in used_spans):
                        entities.append({
                            "start": start,
                            "end": end,
                            "label": label
                        })
                        used_spans.add(span)
            
            if entities:  # N'ajoute que si des entités ont été trouvées
                dataset.append({"text": text, "entities": entities})
                
        except (ValueError, KeyError):
            continue
    
    # Ajout des phrases sans lieux
    noise_dataset = generate_templates_no_location()
    selected_noise = random.sample(noise_dataset, noise_samples)
    dataset.extend(selected_noise)
    
    # Mélange final
    random.shuffle(dataset)
    return dataset[:min_samples]

def to_conll(dataset):
    conll_data = []
    for example in dataset:
        text = example["text"]
        entities = example["entities"]
        
        # Création des labels token par token
        tokens = text.split()
        labels = ["O"] * len(tokens)
        
        for entity in entities:
            entity_text = text[entity["start"]:entity["end"]]
            entity_tokens = entity_text.split()
            
            # Trouve l'index du premier token de l'entité
            for i, token in enumerate(tokens):
                if token == entity_tokens[0]:
                    labels[i] = f"B-{entity['label']}"
                    for j in range(1, len(entity_tokens)):
                        labels[i+j] = f"I-{entity['label']}"
                    break
        
        # Combine tokens et labels
        for token, label in zip(tokens, labels):
            conll_data.append(f"{token}\t{label}")
        conll_data.append("")  # Ligne vide entre les phrases
    
    return "\n".join(conll_data)

# Exemple d'utilisation
if __name__ == "__main__":
    # Lecture du fichier parquet
    df = pd.read_parquet('data/liste-des-gares.parquet')
    
    # Génération du dataset
    dataset = generate_ner_dataset(dataframe=df, min_samples=10000, noise_ratio=0.2)
    
    # Sauvegarde au format JSON
    with open("train.json", "w", encoding='utf-8') as f:
        json.dump(dataset, f, ensure_ascii=False, indent=2)
    
    # Sauvegarde au format CONLL
    conll_data = to_conll(dataset)
    with open("train.conll", "w", encoding='utf-8') as f:
        f.write(conll_data)