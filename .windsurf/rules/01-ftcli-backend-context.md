# Contexte Backend : API FastAPI pour FTCLI

## Architecture
- Nous créons une **API FastAPI** qui sert d'interface web au projet CLI existant `ftcli`.
- Le code de l'API doit être placé dans le dossier `backend/app/`.
- Les endpoints doivent être séparés par fonctionnalité (ex: `app/api/offers.py`, `app/api/profiles.py`).
- Utiliser Pydantic pour toute la validation des données (modèles de requête et de réponse).

## Réutilisation du code existant
- **NE PAS RÉÉCRIRE** la logique métier.
- La logique métier existante se trouve dans le package `ftcli` (situé à la racine).
- **Toujours** importer et réutiliser les fonctions des modules :
  - `ftcli.actions` (pour les opérations principales)
  - `ftcli.gemini_utils` (pour les appels à l'IA)
  - `ftcli.database` (pour l'accès à la base de données SQLite)
  - `ftcli.auth` (pour la logique d'authentification France Travail)

## Base de données
- La base de données principale est **SQLite**, gérée par `ftcli.database`.
- Utiliser les modèles et fonctions de ce module pour toutes les interactions DB.
