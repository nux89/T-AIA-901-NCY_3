# API 
1. Récupération de la requête 
2. Traitement du fichier audio
3. On récupère le texte à partir du fichier audio
4. Créer le df en appelant la fonction en faisant : 
```python
import pandas as pd
# Charger le fichier Parquet
df = pd.read_parquet('../data/liste-des-gares.parquet')
```
5. Appeler la fonction 
```python
# Tester l'extraction d'itinéraire et la recherche de commune
result = test_extraction_et_recherche(textes_test, df)
```

6. On récupère le résultat à partir de la fonction