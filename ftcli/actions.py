import PyPDF2
import time
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.markdown import Markdown
from rich.markup import escape

from .auth import FranceTravailAuthenticator
from .client import FranceTravailClient
from . import database
from . import gemini_utils

console = Console()

def handle_search_jobs(mots_cles: str, departement: str, max_results: int = 10):
    """Gère la recherche d'offres d'emploi."""
    try:
        # Vérification des paramètres
        if not mots_cles or not departement:
            console.print("[bold red]Erreur: Les paramètres 'mots_cles' et 'departement' sont obligatoires.[/bold red]")
            return []

        console.print(f"[cyan]Recherche des offres avec les critères:[/cyan]")
        console.print(f"- Mots-clés: {mots_cles}")
        console.print(f"- Département: {departement}")
        console.print(f"- Nombre de résultats: {max_results}")

        # Ici, vous pourriez appeler l'API France Travail
        # Par exemple:
        # client = FranceTravailClient()
        # results = client.search_jobs(mots_cles, departement, max_results)

        # Pour l'exemple, on retourne des données factices
        results = [
            {"id": f"12345-{i}", "intitule": f"{mots_roles[0]} {mots_cles} H/F", "description": f"Description du poste {i}"}
            for i in range(1, max_results + 1)
        ]

        return results

    except Exception as e:
        console.print(f"[bold red]Erreur lors de la recherche d'offres: {e}[/bold red]")
        return []

def handle_match_compatibility(profile_id: int, offer_id: str):
    """Gère l'analyse de compatibilité entre un profil et une offre."""
    try:
        if not profile_id or not offer_id:
            console.print("[bold red]Erreur: Les paramètres 'profile_id' et 'offer_id' sont obligatoires.[/bold red]")
            return None

        console.print(f"[cyan]Analyse de compatibilité:[/cyan]")
        console.print(f"- ID du profil: {profile_id}")
        console.print(f"- ID de l'offre: {offer_id}")

        # Récupération du profil
        profile = database.get_profile_by_id(profile_id)
        if not profile:
            console.print(f"[bold red]Erreur: Profil {profile_id} non trouvé.[/bold red]")
            return None

        # Ici, vous pourriez appeler l'API pour récupérer les détails de l'offre
        # Pour l'exemple, on crée une offre factice
        offer = {
            "id": offer_id,
            "intitule": "Développeur Python",
            "description": "Poste de développeur Python avec expérience en IA et machine learning."
        }

        # Analyse de compatibilité
        analysis = gemini_utils.get_cv_offer_match_analysis(profile['extracted_text'], offer['description'])

        # Affichage des résultats
        console.print("\n[bold]Résultats de l'analyse:[/bold]")
        console.print(f"- Score de compatibilité: [bold green]{analysis.get('score', 0)}%[/bold green]")
        console.print("\n[bold]Points forts:[/bold]")
        for point in analysis.get('strengths', []):
            console.print(f"- {point}")

        return analysis

    except Exception as e:
        console.print(f"[bold red]Erreur lors de l'analyse de compatibilité: {e}[/bold red]")
        return None

def handle_ask_user(question: str):
    """Pose une question à l'utilisateur et retourne sa réponse."""
    if not question:
        return None

    console.print(f"\n[bold yellow]Question:[/bold yellow] {question}")
    return input("Votre réponse: ")

def handle_finish(answer: str):
    """Termine la session avec un message de fin."""
    if answer:
        console.print(f"\n[bold green]{answer}[/bold green]")
    return True

def handle_batch_match(profile_id: int, offers: list):
    """Gère la logique de matching par lots et affiche les résultats."""
    console.print(f"[cyan]Lancement de l'analyse par lots pour le profil {profile_id} et {len(offers)} offres...[/cyan]")

    # Récupération du profil
    profile = database.get_profile_by_id(profile_id)
    if not profile:
        console.print(f"[bold red]Erreur : Profil {profile_id} non trouvé.[/bold red]")
        return

    cv_text = profile['extracted_text']

    # Affichage d'une animation de chargement pendant l'analyse
    with console.status(f"[bold green]Analyse des {len(offers)} offres par l'IA...", spinner="dots"):
        analyses = gemini_utils.get_batch_match_analysis(cv_text, offers)

    # Vérification des résultats
    if not analyses:
        console.print("[bold red]L'analyse par lots n'a renvoyé aucun résultat.[/bold red]")
        return

    # Tri des analyses par score décroissant
    analyses.sort(key=lambda x: x.get('score', 0), reverse=True)

    # Affichage des résultats
    console.print("\n\n[bold cyan]--- RÉSULTATS DE L'ANALYSE PAR LOTS ---[/bold cyan]")

    for analysis in analyses:
        score = analysis.get('score', 0)
        offer_id = analysis.get('offer_id', 'N/A')

        # Détermination de la couleur en fonction du score
        if score >= 75:
            score_color = "green"
        elif score >= 50:
            score_color = "yellow"
        else:
            score_color = "red"

        # Création d'un panel pour chaque offre
        panel = Panel(
            f"[bold]Résumé:[/bold] {analysis.get('summary', 'Aucun résumé disponible.')}\n\n"
            f"[bold]Points forts:[/bold]\n" + "\n".join(f"- {s}" for s in analysis.get('strengths', [])) + "\n\n"
            f"[bold]Points faibles:[/bold]\n" + "\n".join(f"- {w}" for w in analysis.get('weaknesses', [])),
            title=f"Offre ID: {offer_id} - [bold {score_color}]Score: {score}%[/bold {score_color}]",
            border_style=score_color,
            expand=True
        )

        console.print(panel)
        console.print("\n" + "="*80 + "\n")  # Séparateur entre les offres

# Dictionnaire pour mapper les noms d'actions aux fonctions de gestion
ACTION_HANDLERS = {
    "search_jobs": handle_search_jobs,
    "match_compatibility": handle_match_compatibility,
    "ask_user": handle_ask_user,
    "finish": handle_finish,
    "batch_match": handle_batch_match
}

def execute_action(action_name: str, **params):
    """Exécute une action en fonction de son nom et de ses paramètres."""
    handler = ACTION_HANDLERS.get(action_name)
    if not handler:
        console.print(f"[bold red]Erreur: Action '{action_name}' non reconnue.[/bold red]")
        return None

    try:
        return handler(**params)
    except Exception as e:
        console.print(f"[bold red]Erreur lors de l'exécution de l'action '{action_name}': {e}[/bold red]")
        return None
import PyPDF2
import time
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.markdown import Markdown
from rich.markup import escape
from typing import Optional

from .auth import FranceTravailAuthenticator
from .client import FranceTravailClient
from . import database
from . import gemini_utils

console = Console()

def handle_search_jobs(mots_cles: Optional[str], departement: Optional[str], max_results: int = 10):
    """Gère la recherche d'offres d'emploi."""
    try:
        # Vérification des paramètres
        if not mots_cles or not departement:
            console.print("[bold red]Erreur: Les paramètres 'mots_cles' et 'departement' sont obligatoires.[/bold red]")
            return []

        console.print(f"[cyan]Recherche des offres avec les critères:[/cyan]")
        console.print(f"- Mots-clés: {mots_cles}")
        console.print(f"- Département: {departement}")
        console.print(f"- Nombre de résultats: {max_results}")

        # Tentative d'appel réel à l'API France Travail via le client
        try:
            authenticator = FranceTravailAuthenticator()
            client = FranceTravailClient(authenticator)

            # Mapper les paramètres vers l'API (convention observée dans test_integration.py)
            params = {
                "motsCles": mots_cles,
                "departement": departement,
                # 'range' au format "0-N" (inclusif) — adaptation simple
                "range": f"0-{max(0, int(max_results) - 1)}"
            }

            resp = client.search_offers(params)

            # Résponses possibles : dictionnaire contenant 'resultats' ou 'results' ou 'offres'
            if isinstance(resp, dict):
                for key in ("resultats", "results", "offres", "offers"):
                    if key in resp and isinstance(resp[key], list):
                        results = resp[key][:max_results]
                        break
                else:
                    # Si la réponse contient une clé 'data' structurée en liste
                    data = resp.get("data")
                    if isinstance(data, list):
                        results = data[:max_results]
                    else:
                        # Format inattendu -> fallback
                        console.print("[yellow]Réponse API reçue mais format inattendu — utilisation d'un fallback factice.[/yellow]")
                        results = [
                            {"id": f"12345-{i}", "intitule": f"{mots_cles} H/F", "description": f"Description du poste {i}"}
                            for i in range(1, max_results + 1)
                        ]
            else:
                console.print("[yellow]Aucune réponse valide de l'API FranceTravail — utilisation d'un fallback factice.[/yellow]")
                results = [
                    {"id": f"12345-{i}", "intitule": f"{mots_cles} H/F", "description": f"Description du poste {i}"}
                    for i in range(1, max_results + 1)
                ]
        except Exception as e:
            console.print(f"[bold red]Erreur lors de l'appel à l'API FranceTravail : {e}[/bold red]")
            console.print("[yellow]Utilisation d'un jeu de résultats factices pour permettre le déroulement du flux.[/yellow]")
            results = [
                {"id": f"12345-{i}", "intitule": f"{mots_cles} H/F", "description": f"Description du poste {i}"}
                for i in range(1, max_results + 1)
            ]

        return results

    except Exception as e:
        console.print(f"[bold red]Erreur lors de la recherche d'offres: {e}[/bold red]")
        return []

def handle_match_compatibility(profile_id: int, offer_id: str):
    """Gère l'analyse de compatibilité entre un profil et une offre."""
    try:
        if not profile_id or not offer_id:
            console.print("[bold red]Erreur: Les paramètres 'profile_id' et 'offer_id' sont obligatoires.[/bold red]")
            return None

        console.print(f"[cyan]Analyse de compatibilité:[/cyan]")
        console.print(f"- ID du profil: {profile_id}")
        console.print(f"- ID de l'offre: {offer_id}")

        # Récupération du profil
        profile = database.get_profile_by_id(profile_id)
        if not profile:
            console.print(f"[bold red]Erreur: Profil {profile_id} non trouvé.[/bold red]")
            return None

        # Ici, vous pourriez appeler l'API pour récupérer les détails de l'offre
        # Pour l'exemple, on crée une offre factice
        offer = {
            "id": offer_id,
            "intitule": "Développeur Python",
            "description": "Poste de développeur Python avec expérience en IA et machine learning."
        }

        # Analyse de compatibilité
        analysis = gemini_utils.get_cv_offer_match_analysis(profile['extracted_text'], offer['description'])

        # Affichage des résultats
        console.print("\n[bold]Résultats de l'analyse:[/bold]")
        console.print(f"- Score de compatibilité: [bold green]{analysis.get('score', 0)}%[/bold green]")
        console.print("\n[bold]Points forts:[/bold]")
        for point in analysis.get('strengths', []):
            console.print(f"- {point}")

        return analysis

    except Exception as e:
        console.print(f"[bold red]Erreur lors de l'analyse de compatibilité: {e}[/bold red]")
        return None

def handle_ask_user(question: str):
    """Pose une question à l'utilisateur et retourne sa réponse."""
    if not question:
        return None

    console.print(f"\n[bold yellow]Question:[/bold yellow] {question}")
    return input("Votre réponse: ")

def handle_finish(answer: str):
    """Termine la session avec un message de fin."""
    if answer:
        console.print(f"\n[bold green]{answer}[/bold green]")
    return True

def handle_batch_match(profile_id: int, offers: list):
    """Gère la logique de matching par lots et affiche les résultats."""
    console.print(f"[cyan]Lancement de l'analyse par lots pour le profil {profile_id} et {len(offers)} offres...[/cyan]")

    # Récupération du profil
    profile = database.get_profile_by_id(profile_id)
    if not profile:
        console.print(f"[bold red]Erreur : Profil {profile_id} non trouvé.[/bold red]")
        return

    cv_text = profile['extracted_text']

    # Affichage d'une animation de chargement pendant l'analyse
    with console.status(f"[bold green]Analyse des {len(offers)} offres par l'IA...", spinner="dots"):
        analyses = gemini_utils.get_batch_match_analysis(cv_text, offers)

    # Vérification des résultats
    if not analyses:
        console.print("[bold red]L'analyse par lots n'a renvoyé aucun résultat.[/bold red]")
        return

    # Tri des analyses par score décroissant
    analyses.sort(key=lambda x: x.get('score', 0), reverse=True)

    # Affichage des résultats
    console.print("\n\n[bold cyan]--- RÉSULTATS DE L'ANALYSE PAR LOTS ---[/bold cyan]")

    for analysis in analyses:
        score = analysis.get('score', 0)
        offer_id = analysis.get('offer_id', 'N/A')

        # Détermination de la couleur en fonction du score
        if score >= 75:
            score_color = "green"
        elif score >= 50:
            score_color = "yellow"
        else:
            score_color = "red"

        # Création d'un panel pour chaque offre
        panel = Panel(
            f"[bold]Résumé:[/bold] {analysis.get('summary', 'Aucun résumé disponible.')}\n\n"
            f"[bold]Points forts:[/bold]\n" + "\n".join(f"- {s}" for s in analysis.get('strengths', [])) + "\n\n"
            f"[bold]Points faibles:[/bold]\n" + "\n".join(f"- {w}" for w in analysis.get('weaknesses', [])),
            title=f"Offre ID: {offer_id} - [bold {score_color}]Score: {score}%[/bold {score_color}]",
            border_style=score_color,
            expand=True
        )

        console.print(panel)
        console.print("\n" + "="*80 + "\n")  # Séparateur entre les offres

# Dictionnaire pour mapper les noms d'actions aux fonctions de gestion
ACTION_HANDLERS = {
    "search_jobs": handle_search_jobs,
    "match_compatibility": handle_match_compatibility,
    "ask_user": handle_ask_user,
    "finish": handle_finish,
    "batch_match": handle_batch_match
}

def execute_action(action_name: str, **params):
    """Exécute une action en fonction de son nom et de ses paramètres."""
    handler = ACTION_HANDLERS.get(action_name)
    if not handler:
        console.print(f"[bold red]Erreur: Action '{action_name}' non reconnue.[/bold red]")
        return None

    try:
        return handler(**params)
    except Exception as e:
        console.print(f"[bold red]Erreur lors de l'exécution de l'action '{action_name}': {e}[/bold red]")
        return None


# --- Wrappers et utilitaires attendus par `cli.py` et `agent_api.py` ---
def display_results_table(results: list):
    """Affiche une table riche des résultats retournés par une recherche.

    Utilisé par `agent_api.execute_agent_query` pour présenter un résumé.
    """
    if not results:
        console.print("Aucun résultat à afficher.")
        return

    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("ID", style="dim", width=12)
    table.add_column("Intitulé")
    table.add_column("Description", overflow="fold")

    for r in results:
        table.add_row(str(r.get("id", "-")), r.get("intitule", "-"), (r.get("description") or "-")[:200])

    console.print(table)


def handle_search(*, mots_cles: Optional[str] = None, departement: Optional[str] = None, max_results: int = 10, display: bool = True):
    """Wrapper compatible avec `cli` et `agent_api`.

    - accepte le paramètre `display` (False si l'appel provient de l'agent qui gère son propre rendu).
    - retourne la liste des résultats (vide si erreur).
    """
    results = handle_search_jobs(mots_cles=mots_cles, departement=departement, max_results=max_results)
    if display:
        display_results_table(results)
    return results


def handle_match(profile_id: int, offer_id: str):
    """Compatibilité: wrapper léger pour l'API CLI qui attend `handle_match`.
    """
    return handle_match_compatibility(profile_id=profile_id, offer_id=offer_id)


def handle_view_offer(offer_id: str):
    """Récupère et affiche le détail d'une offre via le client France Travail.

    Si les variables d'environnement FT_CLIENT_* ne sont pas définies, affiche
    un message utile au lieu d'échouer silencieusement.
    """
    try:
        auth = FranceTravailAuthenticator()
        client = FranceTravailClient(auth)
        details = client.get_offer_details(offer_id)
        if not details:
            console.print(f"[bold red]Aucun détail trouvé pour l'offre {offer_id}.[/bold red]")
            return None

        console.print(Panel(Markdown(f"**{details.get('intitule','')}**\n\n{details.get('description','')}"), title=f"Offre {offer_id}"))
        return details
    except Exception as e:
        console.print(f"[bold red]Impossible de récupérer le détail de l'offre: {e}[/bold red]")
        return None


def handle_list_profiles():
    """Liste les profils stockés dans la base locale et les affiche."""
    profiles = database.list_all_profiles()
    if not profiles:
        console.print("Aucun profil enregistré.")
        return []

    table = Table(show_header=True)
    table.add_column("ID", style="dim")
    table.add_column("Nom")
    table.add_column("Créé le")

    for p in profiles:
        table.add_row(str(p['id']), p['name'], p['created_at'])

    console.print(table)
    return profiles


def handle_analyze_profile(source: str, nom_profil: str):
    """Crée un profil depuis un PDF et sauvegarde le texte extrait en base.

    - `source`: chemin vers le PDF
    - `nom_profil`: nom à donner au profil
    """
    try:
        with open(source, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            text = "\n".join(p.extract_text() or "" for p in reader.pages)

        # Extrait des compétences via Gemini si possible (silencieusement)
        skills = gemini_utils.analyze_cv_from_text(text) or {}
        profile_id = database.create_profile(name=nom_profil, text=text, skills=skills)
        console.print(f"Profil créé avec l'ID: {profile_id}")
        return profile_id
    except FileNotFoundError:
        console.print(f"[bold red]Fichier introuvable: {source}[/bold red]")
        return None
    except Exception as e:
        console.print(f"[bold red]Erreur lors de l'analyse du profil: {e}[/bold red]")
        return None


def handle_improve_cv(profile_id: int, offer_id: str):
    """Génère des sections de CV améliorées pour une offre et les affiche."""
    profile = database.get_profile_by_id(profile_id)
    if not profile:
        console.print(f"[bold red]Profil {profile_id} non trouvé.[/bold red]")
        return None

    # Pour récupérer la description, on tente d'utiliser le client API.
    offer_desc = ""
    try:
        auth = FranceTravailAuthenticator()
        client = FranceTravailClient(auth)
        details = client.get_offer_details(offer_id)
        offer_desc = details.get('description', '') if details else ''
    except Exception:
        offer_desc = ""

    improved = gemini_utils.regenerate_cv_sections(profile['extracted_text'], offer_desc)
    console.print(Markdown(improved))
    return improved


def handle_generate_letter(profile_id: int, offer_id: str):
    """Génère une lettre de motivation et l'affiche."""
    profile = database.get_profile_by_id(profile_id)
    if not profile:
        console.print(f"[bold red]Profil {profile_id} non trouvé.[/bold red]")
        return None

    offer_desc = ""
    try:
        auth = FranceTravailAuthenticator()
        client = FranceTravailClient(auth)
        details = client.get_offer_details(offer_id)
        offer_desc = details.get('description', '') if details else ''
    except Exception:
        offer_desc = ""

    # On ne connaît pas forcément le nom de l'utilisateur — laisser vide si inconnu
    user_name = ''
    try:
        # sqlite3.Row supporte la vue par clé
        if 'name' in profile.keys():
            user_name = profile['name'] or ''
    except Exception:
        user_name = ''

    letter = gemini_utils.generate_cover_letter(profile['extracted_text'], offer_desc, user_name=user_name)
    console.print(Markdown(letter))
    return letter
