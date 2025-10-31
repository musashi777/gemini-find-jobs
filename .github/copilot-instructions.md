## But essentiel pour travailler dans ce dépôt

Ce fichier donne les informations minimales et spécifiques qu'un agent AI doit connaître pour être productif immédiatement.

- Point d'entrée CLI : `ftcli` (défini dans `pyproject.toml`: `ftcli = "ftcli.cli:cli"`). Avant d'utiliser la commande système, installez en editable :
  - `pip install -e .` (ou exécutez `python -m ftcli.cli` pour tests rapides).

- Fichiers clés :
  - `ftcli/cli.py` — définitions des commandes utilisateur (exemples: `search`, `view`, `match`, `profils`, `config`, `agent`).
  - `ftcli/actions.py` — logique métier et mapping `ACTION_HANDLERS` ; contient `execute_action` et fonctions appelées par l'agent.
  - `ftcli/agent_api.py` — boucle conversationnelle de l'agent ; montre comment les plans retournés par l'IA sont exécutés.
  - `ftcli/gemini_utils.py` — wrapper Gemini (Generative AI). Définit `STABLE_MODEL`, la configuration (`GEMINI_API_KEY`) et les helpers attendus par `agent_api`.
  - `ftcli/auth.py` et `ftcli/client.py` — intégration API France Travail (OAuth2). Important pour tests d'intégration.
  - `ftcli/database.py` et `ftcli/config.py` — emplacement et format de la configuration et DB utilisateur (~/.ftcli/config.toml, ~/ftcli_data.db).

- Variables d'environnement essentielles (chargées via `python-dotenv` dans `cli.py` et d'autres modules):
  - `GEMINI_API_KEY` — clé pour Google Generative API (utilisée par `ftcli/gemini_utils.py`).
  - `FT_CLIENT_ID` et `FT_CLIENT_SECRET` — nécessaires pour `FranceTravailAuthenticator` dans `ftcli/auth.py`.

## Contrats et formats que l'IA doit respecter

- Agent -> plan (obligatoire format JSON) :
  - Le helper `gemini_utils.generate_agent_step` attend que le modèle renvoie JSON avec au moins `thought` et `action`.
  - `action` doit contenir `name` (string) et `params` (objet). Ex :
    {"thought":"Je dois chercher des jobs.", "action":{"name":"search_jobs","params":{"mots_cles":"boulanger","departement":"75","max_results":5}}}

- Outils/actions reconnus (voir `agent_api.py` et `actions.py`) :
  1. `search_jobs` — params: {mots_cles: str, departement: str (numérique), max_results: int}
  2. `match_compatibility` — params: {profile_id: int, offer_id: str | "all_from_search"}
  3. `ask_user` — params: {question: str} (l'agent doit demander si la requête est ambiguë)
  4. `finish` — params: {answer: str}
  5. `batch_match` — utilisé par `actions.handle_batch_match` (liste d'offres)

- Remarques pratiques :
  - Ne renvoyez PAS de texte explicatif autour du JSON attendu par l'agent ; renvoyez un JSON propre. Les fonctions locales enlèvent les fences Markdown mais robustez la sortie.
  - `gemini_utils` nettoie parfois les fences ```json et fait `json.loads()` sur la réponse — évitez d'ajouter commentaires ou métadonnées non-JSON.

## Commandes fréquentes et workflows de développement

- Installation locale rapide :
  - `pip install -e .` (crée la commande `ftcli` si l'environnement PATH le permet)
- Exemples d'utilisation du CLI :
  - `ftcli search -m "développeur python" -d 75 -n 5`
  - `ftcli agent trouve 2 offres pour mon profil 1`
  - `ftcli config set default_profile 1` et `ftcli config view`

- Initialiser la DB (script rapide depuis le repo) :
  - `python -c "import ftcli.database as db; db.initialize_database()"`

- Vérifications rapides avant d'exécuter des tests d'intégration :
  - `python list_models.py` (vérifie les modèles Gemini disponibles, nécessite `GEMINI_API_KEY`).
  - Les tests d'intégration (`test_integration.py` / `ftcli/test*`) appellent l'API France Travail : NE LES EXÉCUTEZ QUE SI `FT_CLIENT_ID` et `FT_CLIENT_SECRET` sont définis.

## Conventions spécifiques au projet

- Stockage utilisateur/local :
  - Configuration persistante en `~/.ftcli/config.toml` (fonctions dans `ftcli/config.py`).
  - Base SQLite en `~/ftcli_data.db` gérée par `ftcli/database.py`.

- Erreurs & affichage :
  - Le projet utilise `rich` pour tout affichage utilisateur et gère les exceptions en les catchant et en les imprimant (ne pas supprimer ces prints lors de modifications rapides).

## Tests et sécurité

- Les tests unitaires sont présents (`test_*.py`) ; exécutez avec `pytest -q` localement. Les tests d'intégration contactent l'API externe — nécessitent clés valides.
- Ne commettez jamais de secrets (.env) dans le dépôt. Documentez toute variable nouvelle dans ce fichier.

## Sources à lire en priorité

- `ftcli/cli.py` — commandes et options utilisateur
- `ftcli/agent_api.py` — boucle d'exécution du plan agent
- `ftcli/gemini_utils.py` — format attendu des prompts et parsing JSON
- `ftcli/actions.py` — mapping `ACTION_HANDLERS` et fonctions qui effectuent les actions

Si quelque chose manque ou si vous voulez que je détaille une section (par ex. un exemple d'invite qui respecte exactement le nettoyage JSON attendu), dites-moi lequel et je l'ajouterai.
