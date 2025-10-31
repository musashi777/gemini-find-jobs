# Variables d'Environnement et Sécurité

## Fichier .env
- Le projet utilise un fichier `.env` à la racine pour la configuration.
- Dans le backend FastAPI, ces variables sont chargées via un module `app.core.config`.

## Secrets
- **NE JAMAIS** écrire en dur les valeurs suivantes dans le code.
- Utiliser les variables d'environnement correspondantes :
  - `FT_CLIENT_ID`
  - `FT_CLIENT_SECRET`
  - `GEMINI_API_KEY`

## Endpoints API
- Les URL des API externes sont aussi des variables :
  - `FT_TOKEN_URL`
  - `FT_API_BASE`
  - `GEMINI_API_URL`
