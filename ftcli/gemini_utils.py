import os
import json
import re
from typing import Dict, List, Optional, Tuple
import google.generativeai as genai
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.markdown import Markdown
import spacy

# Chargement du modèle français de spaCy
try:
    nlp = spacy.load('fr_core_news_md')
except:
    import subprocess
    subprocess.run(['python', '-m', 'spacy', 'download', 'fr_core_news_md'])
    nlp = spacy.load('fr_core_news_md')

console = Console()
STABLE_MODEL = 'gemini-2.5-flash'

def configure_gemini():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("La variable d'environnement GEMINI_API_KEY doit être définie.")
    genai.configure(api_key=api_key)

def extract_keywords(text: str, n: int = 10) -> List[str]:
    """Extrait les mots-clés d'un texte en utilisant spaCy"""
    doc = nlp(text)
    # On filtre les mots vides, la ponctuation et on garde les noms, verbes et adjectifs
    keywords = [token.lemma_.lower() for token in doc 
               if not token.is_stop and not token.is_punct 
               and token.pos_ in ['NOUN', 'VERB', 'ADJ', 'PROPN']
               and len(token.lemma_) > 2]
    # On compte les occurrences et on retourne les plus fréquents
    from collections import Counter
    return [word for word, _ in Counter(keywords).most_common(n)]

def analyze_cv_from_text(cv_text: str) -> dict:
    """Analyse un CV et extrait des informations structurées"""
    keywords = extract_keywords(cv_text)
    
    prompt = f"""
    Analyse ce CV et renvoie un JSON structuré avec les champs suivants :
    - technical_skills: liste des compétences techniques (langages, outils, technologies)
    - soft_skills: liste des compétences comportementales
    - experience_summary: résumé de l'expérience professionnelle
    - education: formation et diplômes
    - keywords: les 10 mots-clés les plus importants
    - experience_years: nombre d'années d'expérience
    
    CV: {cv_text}
    """
    
    try:
        configure_gemini()
        model = genai.GenerativeModel(STABLE_MODEL)
        response = model.generate_content(prompt)
        cleaned_response = response.text.strip().replace("```json", "").replace("```", "")
        result = json.loads(cleaned_response)
        result['keywords'] = keywords  # On ajoute les mots-clés extraits par spaCy
        return result
    except Exception as e:
        console.print(f"\n[bold red]Erreur Gemini (analyse CV):[/bold red] [italic red]{e}[/italic red]")
        return {
            'technical_skills': [],
            'soft_skills': [],
            'experience_summary': '',
            'education': [],
            'keywords': keywords,
            'experience_years': 0
        }

def calculate_semantic_similarity(text1: str, text2: str) -> float:
    """Calcule la similarité sémantique entre deux textes"""
    doc1 = nlp(text1)
    doc2 = nlp(text2)
    return doc1.similarity(doc2)

def extract_offer_requirements(offer_text: str) -> dict:
    """Extrait les exigences d'une offre d'emploi"""
    prompt = f"""
    Analyse cette offre d'emploi et extrais les informations suivantes au format JSON :
    - required_skills: compétences techniques requises
    - required_soft_skills: compétences comportementales requises
    - required_experience: années d'expérience requises
    - responsibilities: principales responsabilités
    - keywords: 10 mots-clés importants
    
    Offre: {offer_text}
    """
    try:
        configure_gemini()
        model = genai.GenerativeModel(STABLE_MODEL)
        response = model.generate_content(prompt)
        cleaned_response = response.text.strip().replace("```json", "").replace("```", "")
        return json.loads(cleaned_response)
    except Exception as e:
        console.print(f"\n[bold red]Erreur extraction exigences offre:[/bold red] [italic red]{e}[/italic red]")
        return {}

def get_cv_offer_match_analysis(cv_text: str, offer_description: str) -> dict:
    """Analyse la compatibilité entre un CV et une offre d'emploi"""
    # Extraction des mots-clés et des exigences
    cv_keywords = extract_keywords(cv_text)
    offer_keywords = extract_keywords(offer_description)
    
    # Extraction structurée des informations
    cv_analysis = analyze_cv_from_text(cv_text)
    offer_requirements = extract_offer_requirements(offer_description)
    
    # Calcul du score de compatibilité
    keyword_match = len(set(cv_keywords) & set(offer_keywords)) / len(set(offer_keywords)) * 100 if offer_keywords else 0
    
    # Analyse avec Gemini pour une évaluation plus fine
    prompt = f"""
    Analyse la compatibilité entre ce CV et cette offre d'emploi.
    Retourne un JSON avec les champs suivants :
    - score: note sur 100
    - strengths: points forts de la candidature
    - weaknesses: points faibles/à améliorer
    - recommendations: recommandations pour améliorer la candidature
    - missing_skills: compétences manquantes
    - matching_skills: compétences correspondantes
    
    CV: {cv_text}
    
    OFFRE: {offer_description}
    """
    
    try:
        configure_gemini()
        model = genai.GenerativeModel(STABLE_MODEL)
        response = model.generate_content(prompt)
        cleaned_response = response.text.strip().replace("```json", "").replace("```", "")
        result = json.loads(cleaned_response)
        
        # Amélioration du score avec la similarité sémantique
        semantic_similarity = calculate_semantic_similarity(cv_text, offer_description) * 50  # Poids de 50%
        keyword_score = min(keyword_match * 2, 50)  # Poids de 50% max
        
        # Score final (moyenne pondérée)
        final_score = semantic_similarity + keyword_score
        result['score'] = min(round(final_score, 1), 100)  # On s'assure de ne pas dépasser 100
        
        # Ajout des mots-clés pour le débogage
        result['cv_keywords'] = cv_keywords
        result['offer_keywords'] = offer_keywords
        
        return result
    except Exception as e:
        console.print(f"\n[bold red]Erreur Gemini (matching):[/bold red] [italic red]{e}[/italic red]")
        return {
            'score': 0,
            'strengths': [],
            'weaknesses': ['Impossible d\'analyser la compatibilité'],
            'recommendations': ['Vérifiez que le CV et l\'offre sont dans un format valide'],
            'missing_skills': [],
            'matching_skills': []
        }

def get_batch_match_analysis(cv_text: str, offers: list) -> list:
    """Analyse la compatibilité entre un CV et plusieurs offres d'emploi"""
    if not offers:
        return []
    
    # On limite à 10 offres pour éviter les dépassements de contexte
    offers = offers[:10]
    
    # Préparation du prompt pour le traitement par lots
    offers_text = "\n\n".join([
        f"--- OFFRE ID: {o.get('id')} ---\n"
        f"Titre: {o.get('intitule', 'Sans titre')}\n"
        f"Description: {o.get('description', 'Aucune description')}\n"
        for o in offers
    ])
    
    prompt = f"""
    Analyse la compatibilité entre le CV fourni et la liste d'offres d'emploi ci-dessous.
    
    Pour chaque offre, retourne un objet JSON avec les champs suivants :
    - offer_id: l'identifiant de l'offre
    - score: un score de compatibilité sur 100
    - summary: un résumé concis de la pertinence
    - match_reasons: 2-3 raisons principales de la pertinence
    
    Trie les résultats par score décroissant.
    
    CV:
    {cv_text}
    
    LISTE DES OFFRES:
    {offers_text}
    """
    
    try:
        configure_gemini()
        model = genai.GenerativeModel(STABLE_MODEL)
        response = model.generate_content(prompt)
        cleaned_response = response.text.strip().replace("```json", "").replace("```", "")
        
        # Nettoyage supplémentaire pour s'assurer que c'est un JSON valide
        cleaned_response = re.sub(r'^[^{]*', '', cleaned_response)  # Enlève tout avant le premier {
        cleaned_response = re.sub(r'[^}]*$', '', cleaned_response)  # Enlève tout après le dernier }
        
        results = json.loads(f"[{cleaned_response}]") if not cleaned_response.startswith('[') else json.loads(cleaned_response)
        
        # Tri des résultats par score (du plus élevé au plus bas)
        return sorted(results, key=lambda x: x.get('score', 0), reverse=True)
        
    except json.JSONDecodeError as je:
        console.print(f"\n[bold red]Erreur décodage JSON:[/bold red] [italic red]{je}[/italic red]")
        console.print("Réponse brute:", cleaned_response)
    except Exception as e:
        console.print(f"\n[bold red]Erreur lors de l'analyse par lots:[/bold red] [italic red]{e}[/italic red]")
    
    return []

def regenerate_cv_sections(cv_text: str, offer_description: str, section: str = 'all') -> Dict[str, str]:
    """
    Régénère des sections spécifiques d'un CV pour les adapter à une offre d'emploi
    
    Args:
        cv_text: Le texte complet du CV
        offer_description: La description de l'offre d'emploi
        section: Section à régénérer ('summary', 'skills', 'experience', 'all')
        
    Returns:
        Un dictionnaire avec les sections régénérées
    """
    sections_to_generate = []
    
    if section == 'all':
        sections_to_generate = ['summary', 'skills', 'experience']
    else:
        sections_to_generate = [section]
    
    result = {}
    
    # Extraction des mots-clés de l'offre
    offer_keywords = extract_keywords(offer_description)
    
    for section in sections_to_generate:
        if section == 'summary':
            prompt = f"""
            Écris une accroche professionnelle percutante (4-5 lignes) pour un CV qui met en avant 
            les compétences et l'expérience pertinentes pour cette offre d'emploi.
            
            Offre d'emploi: {offer_description}
            
            CV actuel: {cv_text}
            
            Inclus ces mots-clés importants: {', '.join(offer_keywords[:5])}
            
            Format de sortie: Texte brut, pas de formatage Markdown.
            """
        elif section == 'skills':
            prompt = f"""
            Liste les compétences techniques et comportementales à mettre en avant dans le CV 
            pour correspondre à cette offre d'emploi. 
            
            Offre d'emploi: {offer_description}
            
            CV actuel: {cv_text}
            
            Classe les compétences par catégorie (Techniques, Méthodologiques, Comportementales)
            et indique pour chacune si elle est présente dans le CV actuel.
            
            Format de sortie: Texte structuré avec des tirets pour chaque compétence.
            """
        elif section == 'experience':
            prompt = f"""
            Réécris la section expérience du CV pour mieux correspondre à l'offre d'emploi.
            Mets en avant les réalisations et responsabilités pertinentes.
            
            Offre d'emploi: {offer_description}
            
            CV actuel: {cv_text}
            
            Conseils:
            - Utilise des verbes d'action au présent
            - Quantifie les résultats quand c'est possible
            - Fais le lien avec les exigences de l'offre
            
            Format de sortie: Texte structuré avec des puces pour chaque expérience.
            """
        
        try:
            configure_gemini()
            model = genai.GenerativeModel(STABLE_MODEL)
            response = model.generate_content(prompt)
            result[section] = response.text.strip()
        except Exception as e:
            console.print(f"\n[bold red]Erreur lors de la régénération de la section '{section}':[/bold red] [italic red]{e}[/italic red]")
            result[section] = ""
    
    return result

def generate_cover_letter(cv_text: str, offer_description: str, user_name: str, tone: str = 'professionnel') -> Dict[str, str]:
    """
    Génère une lettre de motivation personnalisée
    
    Args:
        cv_text: Texte du CV du candidat
        offer_description: Description de l'offre d'emploi
        user_name: Nom du candidat
        tone: Ton à utiliser ('professionnel', 'dynamique', 'créatif')
        
    Returns:
        Un dictionnaire avec la lettre et des métadonnées
    """
    # Extraction des informations clés
    cv_analysis = analyze_cv_from_text(cv_text)
    offer_requirements = extract_offer_requirements(offer_description)
    
    # Définition du ton
    tone_instructions = {
        'professionnel': 'un ton professionnel et formel',
        'dynamique': 'un ton énergique et enthousiaste',
        'créatif': 'un ton original et mémorable'
    }.get(tone.lower(), 'un ton professionnel')
    
    prompt = f"""
    Écris une lettre de motivation personnalisée avec {tone_instructions} en suivant ces directives :
    
    1. Destinataire: "Madame, Monsieur" (générique)
    2. Format: Structure classique (en-tête, accroche, développement, conclusion)
    3. Longueur: Environ 250-300 mots
    4. Style: Formel mais chaleureux
    
    Informations sur le candidat:
    - Nom: {user_name}
    - Compétences clés: {', '.join(cv_analysis.get('technical_skills', [])[:5])}
    - Expérience: {cv_analysis.get('experience_summary', 'Non spécifiée')}
    
    Exigences de l'offre:
    - Poste: {offer_requirements.get('title', 'Non spécifié')}
    - Compétences requises: {', '.join(offer_requirements.get('required_skills', []))}
    - Responsabilités: {', '.join(offer_requirements.get('responsibilities', [])[:3])}
    
    Conseils:
    - Fais le lien entre l'expérience du candidat et les exigences du poste
    - Utilise des exemples concrets de réalisations
    - Montre l'enthousiasme pour le poste et l'entreprise
    
    Format de sortie: Texte brut sans en-tête ni signature
    """
    
    try:
        configure_gemini()
        model = genai.GenerativeModel(STABLE_MODEL)
        response = model.generate_content(prompt)
        
        return {
            'content': response.text.strip(),
            'tone': tone,
            'word_count': len(response.text.split()),
            'keywords': extract_keywords(offer_description)[:10]
        }
    except Exception as e:
        console.print(f"\n[bold red]Erreur lors de la génération de la lettre:[/bold red] [italic red]{e}[/italic red]")
        return {
            'content': f"Impossible de générer la lettre de motivation: {str(e)}",
            'tone': 'error',
            'word_count': 0,
            'keywords': []
        }

def generate_agent_step(context: dict) -> dict:
    history_str = ""
    for entry in context.get("history", []):
        if entry.get("role") == "user":
            history_str += f"Réponse de l'utilisateur: {entry['content']}\n\n"
        else:
            history_str += f"Pensée: {entry.get('thought', '')}\nAction: {json.dumps(entry.get('action', ''))}\nObservation: {entry.get('observation', '')}\n\n"
    master_prompt = f"""
    **MISSION:** Tu es FTCLI Agent. Traduis la requête de l'utilisateur en une action JSON.
    **FORMAT OBLIGATOIRE:** Réponds TOUJOURS avec un JSON contenant "thought" et "action".
    **EXEMPLE:** {{"thought": "Je dois chercher des jobs.", "action": {{"name": "search_jobs", "params": {{"mots_cles": "boulanger"}}}}}}
    **OUTILS:**
    1. `search_jobs`: `params`: {{"mots_cles": str, "departement": str, "max_results": int}}. RÈGLE: 'departement' doit être un code numérique (ex: Paris -> 75).
    2. `match_compatibility`: `params`: {{"profile_id": int, "offer_id": str ou "all_from_search"}}.
    3. `ask_user`: `params`: {{"question": str}}. RÈGLE: Utilise si la requête est ambiguë.
    4. `finish`: `params`: {{"answer": str}}.
    ---
    **SESSION:**
    HISTORIQUE: {history_str}
    REQUÊTE UTILISATEUR: {context['original_query']}
    ---
    Génère le JSON pour la prochaine étape.
    """
    try:
        configure_gemini()
        model = genai.GenerativeModel(STABLE_MODEL)
        response = model.generate_content(master_prompt)
        cleaned_response = response.text.strip().replace("```json", "").replace("```", "")
        return json.loads(cleaned_response)
    except Exception as e:
        console.print(f"\n[bold red]Erreur lors de la génération de l'étape par l'IA :[/bold red] [italic red]{e}[/italic red]")
        return {}
