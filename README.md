# FTCLI - Interface en Ligne de Commande pour France Travail

FTCLI est un outil en ligne de commande pour interagir avec l'API de France Travail, permettant de rechercher des offres d'emploi, d'analyser des CV et de générer des lettres de motivation personnalisées.

## Prérequis

- Python 3.8 ou supérieur
- Compte développeur France Travail (pour les clés API)
- Clé API Google Gemini (pour les fonctionnalités d'IA)

## Installation

1. Clonez le dépôt :
   ```bash
   git clone <url-du-depot>
   cd ftcli
   ```

2. Créez et activez un environnement virtuel :
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Sur Linux/Mac
   # OU
   .venv\Scripts\activate     # Sur Windows
   ```

3. Installez les dépendances :
   ```bash
   pip install -r requirements.txt
   ```

4. Configurez les variables d'environnement :
   ```bash
   # France Travail
   export FT_CLIENT_ID=votre_client_id
   export FT_CLIENT_SECRET=votre_client_secret
   
   # Google Gemini
   export GEMINI_API_KEY=votre_cle_api_gemini
   ```

## Commandes Principales

### 1. Recherche d'Offres d'Emploi

**Syntaxe de base :**
```bash
ftcli search [OPTIONS] MOTS_CLES
```

**Options :**
- `-d, --departement TEXT` : Code du département (ex: 29, 35, 75)
- `-m, --max-results INTEGER` : Nombre maximum de résultats (défaut: 10)
- `-p, --page INTEGER` : Numéro de la page de résultats

**Exemples :**
```bash
# Recherche simple
ftcli search "développeur python"

# Recherche avec filtre par département
ftcli search "infirmier" -d 29

# Limiter le nombre de résultats
ftcli search "plombier" -m 5

# Combinaison d'options
ftcli search "électricien" -d 35 -m 15
```

### 2. Gestion des Profils

**Lister les profils :**
```bash
ftcli list
```

**Analyser un CV :**
```bash
ftcli analyze CHEMIN_VERS_CV "Nom du Profil"
```

**Exemple :**
```bash
ftcli analyze ~/Documents/mon_cv.pdf "Mon Profil"
```

### 3. Analyse de Compatibilité

**Analyser la compatibilité CV/Offre :**
```bash
ftcli match ID_PROFIL ID_OFFRE
```

**Exemple :**
```bash
ftcli match 1 12345-6789
```

### 4. Amélioration de CV

**Générer des suggestions d'amélioration :**
```bash
ftcli improve ID_PROFIL ID_OFFRE
```

### 5. Génération de Lettre de Motivation

**Générer une lettre de motivation :**
```bash
ftcli letter ID_PROFIL ID_OFFRE
```

## Mode Agent Conversationnel

L'agent conversationnel permet d'effectuer des recherches avancées avec une interface interactive :

```bash
ftcli agent "Votre requête"
```

**Exemples :**
```bash
# Recherche simple
ftcli agent "Trouve des offres de plongeur à Brest"

# Recherche avancée
ftcli agent "Trouve des offres de développeur web à Rennes avec télétravail"

# Analyse de compatibilité
ftcli agent "Analyse la compatibilité de mon profil 1 avec l'offre 12345"
```

## Variables d'Environnement

| Variable | Description | Requise |
|----------|-------------|---------|
| `FT_CLIENT_ID` | ID client France Travail | ✅ Oui |
| `FT_CLIENT_SECRET` | Secret client France Travail | ✅ Oui |
| `GEMINI_API_KEY` | Clé API Google Gemini | ✅ Oui |
| `FT_DATABASE_PATH` | Chemin vers la base de données | ❌ Non |

## Exemples Complets

### Scénario 1 : Recherche et Analyse

```bash
# 1. Lister les profils existants
ftcli list

# 2. Analyser un nouveau CV
ftcli analyze ~/cv_dev_web.pdf "Développeur Web"

# 3. Rechercher des offres
ftcli search "développeur web" -d 35 -m 5

# 4. Analyser la compatibilité
ftcli match 1 12345-6789

# 5. Générer une lettre de motivation
ftcli letter 1 12345-6789
```

### Scénario 2 : Utilisation de l'Agent

```bash
# Recherche interactive
ftcli agent "Trouve des offres de boulanger à Nantes"

# Suivre les instructions de l'agent pour :
# - Affiner la recherche
# - Analyser des offres
# - Générer des lettres de motivation
```

## Dépannage

### Erreurs d'Authentification
- Vérifiez vos identifiants France Travail
- Assurez-vous que les variables d'environnement sont correctement définies

### Problèmes d'API
- Vérifiez votre connexion Internet
- Vérifiez les quotas de l'API France Travail

### Problèmes d'Analyse
- Assurez-vous que le fichier PDF est lisible
- Vérifiez que la clé API Gemini est valide

## Contribution

Les contributions sont les bienvenues ! N'hésitez pas à ouvrir une issue ou une pull request.

## Licence

[À spécifier selon la licence choisie]
