# Initialisation du projet

Ce README explique comment initialiser le projet en utilisant `uv` pour gérer l'environnement virtuel et les dépendances.

## Prérequis

- Python 3.7 ou supérieur
- pip (pour installer uv)

## Étapes d'initialisation

1. **Installer uv**

   Commencez par installer `uv` si ce n'est pas déjà fait :

   ```
   pip install uv
   ```

2. **Créer un environnement virtuel**

   Dans le répertoire du projet, créez un nouvel environnement virtuel :

   ```
   uv venv
   ```

3. **Activer l'environnement virtuel**

   Activez l'environnement virtuel que vous venez de créer :

   - Sur Unix ou MacOS :
     ```
     source venv/bin/activate
     ```
   - Sur Windows :
     ```
     venv\Scripts\activate
     ```

4. **Installer les dépendances**

   Installez les dépendances du projet à partir du fichier `pyproject.toml` :

   ```
   uv pip install -r pyproject.toml
   ```

5. **Installer le model nlp**

   Installer le model "fr_core_news_md" 
   spacy download fr_core_news_md

   Pour apple silicon installer https://github.com/explosion/thinc-apple-ops pour optimiser l'inférence

## Remarques

- Assurez-vous d'avoir un fichier `pyproject.toml` valide dans le répertoire du projet avant d'exécuter la dernière commande.
- Pour désactiver l'environnement virtuel, utilisez simplement la commande `deactivate`.

## Dépannage

Si vous rencontrez des problèmes lors de l'initialisation, vérifiez les points suivants :
- Assurez-vous que `uv` est correctement installé (`uv --version`).
- Vérifiez que vous êtes dans le bon répertoire de projet.
- Assurez-vous que votre fichier `pyproject.toml` est correctement formaté.

Pour toute autre question ou problème, n'hésitez pas à consulter la documentation officielle de `uv` ou à ouvrir une issue dans le dépôt du projet.