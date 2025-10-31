import click
import os
import json
from typing import Optional, List, Dict, Any
from pathlib import Path
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from . import actions
from . import agent_api
from . import database
from . import gemini_utils
from .config import get_config, set_config_value as config_set

# Configuration de la console
console = Console()

# Chemins importants
APP_DIR = Path.home() / ".ftcli"
DATA_DIR = APP_DIR / "data"
TEMPLATES_DIR = APP_DIR / "templates"

# Création des répertoires s'ils n'existent pas
for directory in [APP_DIR, DATA_DIR, TEMPLATES_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

def print_banner():
    """Affiche la bannière de l'application"""
    banner = """
    ████████╗███████╗ ██████╗██╗     ██╗
    ╚══██╔══╝██╔════╝██╔════╝██║     ██║
       ██║   █████╗  ██║     ██║     ██║
       ██║   ██╔══╝  ██║     ██║     ██║
       ██║   ███████╗╚██████╗███████╗██║
       ╚═╝   ╚══════╝ ╚═════╝╚══════╝╚═╝
    Assistant de Recherche d'Emploi France Travail
    """
    console.print(Panel.fit(banner, style="bold blue"))

@click.group(invoke_without_command=True)
@click.pass_context
def cli(ctx):
    """
    FTCLI - Assistant de Recherche d'Emploi France Travail.
    
    Un outil en ligne de commande pour rechercher des offres d'emploi
    et interagir avec l'API de France Travail.
    """
    load_dotenv()
    
    # Afficher la bannière uniquement pour la commande principale
    if ctx.invoked_subcommand is None:
        print_banner()
        console.print("\nUtilisez [bold]--help[/bold] pour voir les commandes disponibles.")
        console.print("Exemple: [bold]ftcli search --mots 'technicien informatique' --departement 13[/bold]")
    
    # Vérification de la configuration
    config = get_config()
    if not config.get('initial_setup_done', False):
        console.print("\n[bold yellow]Configuration initiale requise[/bold yellow]")
        console.print("Veuillez configurer votre clé API Gemini avec la commande :")
        console.print("[bold]ftcli config set GEMINI_API_KEY votre_cle_api[/bold]")
        console.print("\nPour configurer l'API France Travail :")
        console.print("[bold]ftcli config set FT_CLIENT_ID votre_client_id[/bold]")
        console.print("[bold]ftcli config set FT_CLIENT_SECRET votre_client_secret[/bold]")
        config['initial_setup_done'] = True
        config_set('initial_setup_done', 'true')

@cli.command()
@click.option('--mots', '-m', required=True, help="Mots-clés de recherche (ex: 'développeur python').")
@click.option('--departement', '-d', help="Code département (ex: 75, 13).")
@click.option('--max', '-n', default=10, help="Nombre maximum de résultats.")
@click.option('--rayon', '-r', type=int, help="Rayon de recherche en km (10, 20, 30, 40, 50, 100, 200, 500).")
@click.option('--contrat', '-c', help="Type de contrat (CDI, CDD, INTERIM, STAGE, APPRENTISSAGE).")
@click.option('--experience', '-e', help="Niveau d'expérience (D, E, S, 0, 1, 2, 3, 4, 5).")
@click.option('--salaire-min', type=int, help="Salaire minimum annuel brut souhaité.")
@click.option('--sauvegarder', is_flag=True, help="Sauvegarder les résultats dans un fichier JSON.")
def search(mots, departement, max, rayon, contrat, experience, salaire_min, sauvegarder):
    """
    Rechercher des offres d'emploi avec des filtres avancés.
    
    Exemples:
    ftcli search -m "technicien informatique" -d 13 -n 5
    ftcli search -m "ingénieur" -d 75 -r 20 -c CDI -e 3 --salaire-min 40000
    """
    # Construction des paramètres de recherche
    params = {
        'mots_cles': mots,
        'departement': departement,
        'max_results': max,
        'rayon': rayon,
        'type_contrat': contrat,
        'experience': experience,
        'salaire_min': salaire_min
    }
    
    # Affichage des paramètres de recherche
    console.print("\n[bold]Paramètres de recherche:[/bold]")
    for key, value in params.items():
        if value is not None:
            console.print(f"- {key.replace('_', ' ').title()}: [cyan]{value}[/cyan]")
    
    # Exécution de la recherche
    with console.status("[bold green]Recherche des offres en cours...[/bold green]"):
        results = actions.handle_search(**{k: v for k, v in params.items() if v is not None})
    
    # Sauvegarde des résultats si demandé
    if sauvegarder and results:
        filename = f"recherche_{mots.lower().replace(' ', '_')}_{departement or 'france'}.json"
        filepath = DATA_DIR / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        console.print(f"\n[bold green]✓[/bold green] Résultats sauvegardés dans : [cyan]{filepath}[/cyan]")

@cli.command()
@click.argument('offer_id')
@click.option('--complet', '-c', is_flag=True, help="Afficher la description complète de l'offre.")
@click.option('--analyser', '-a', is_flag=True, help="Analyser la compatibilité avec le profil par défaut.")
@click.option('--profil', '-p', type=int, help="ID du profil à utiliser pour l'analyse.")
def view(offer_id, complet, analyser, profil):
    """
    Afficher le détail d'une offre d'emploi spécifique.
    
    Exemples:
    ftcli view 12345678
    ftcli view 12345678 --complet --analyser
    ftcli view 12345678 -a -p 2
    """
    # Récupération de l'offre
    with console.status(f"[bold green]Récupération de l'offre {offer_id}...[/bold green]"):
        offer = actions.handle_view_offer(offer_id=offer_id)
    
    if not offer:
        console.print(f"[bold red]Aucune offre trouvée avec l'ID {offer_id}[/bold red]")
        return
    
    # Affichage de l'offre
    console.print(f"\n[bold blue]Offre:[/bold blue] {offer.get('intitule', 'Sans titre')}")
    console.print(f"[bold]Entreprise:[/bold] {offer.get('entreprise', {}).get('nom', 'Non spécifié')}")
    console.print(f"[bold]Lieu:[/bold] {offer.get('lieuTravail', 'Non spécifié')}")
    console.print(f"[bold]Type de contrat:[/bold] {offer.get('typeContrat', 'Non spécifié')}")
    console.print(f"[bold]Expérience:[/bold] {offer.get('experienceLibelle', 'Non spécifiée')}")
    
    # Affichage de la description complète si demandé
    if complet and 'description' in offer:
        console.print("\n[bold]Description:[/bold]")
        console.print(offer['description'])
    
    # Analyse de compatibilité si demandée
    if analyser:
        # Récupération du profil
        if profil is None:
            config = get_config()
            profil = config.get('default_profile')
            if profil is None:
                console.print("\n[bold yellow]Avertissement:[/bold yellow] Aucun profil par défaut défini.")
                console.print("Utilisez [bold]ftcli config set default_profile ID[/bold] pour en définir un.")
                return
        
        console.print(f"\n[bold]Analyse de compatibilité avec le profil {profil}:[/bold]")
        with console.status("Analyse en cours..."):
            match_result = actions.handle_match(profile_id=profil, offer_id=offer_id, return_data=True)
        
        if match_result:
            display_match_results(match_result)
    
    # Options supplémentaires
    console.print("\n[bold]Actions disponibles:[/bold]")
    console.print(f"- [cyan]ftcli match --offre {offer_id} --profil X[/] : Analyser la compatibilité avec un profil spécifique")
    console.print(f"- [cyan]ftcli generate-letter --offre {offer_id}[/] : Générer une lettre de motivation")
    console.print(f"- [cyan]ftcli improve-cv --offre {offer_id}[/] : Améliorer votre CV pour cette offre")

def display_match_results(match_result: Dict[str, Any]):
    """Affiche les résultats d'une analyse de compatibilité"""
    score = match_result.get('score', 0)
    score_color = "green" if score >= 75 else "yellow" if score >= 40 else "red"
    
    console.print(f"\n[bold]Score de compatibilité:[/bold] [{score_color}]{score}%[/{score_color}]")
    
    # Points forts
    if 'strengths' in match_result and match_result['strengths']:
        console.print("\n[bold green]✓ Points forts:[/bold green]")
        for strength in match_result['strengths']:
            console.print(f"- {strength}")
    
    # Points à améliorer
    if 'weaknesses' in match_result and match_result['weaknesses']:
        console.print("\n[bold yellow]! Points à améliorer:[/bold yellow]")
        for weakness in match_result['weaknesses']:
            console.print(f"- {weakness}")
    
    # Recommandations
    if 'recommendations' in match_result and match_result['recommendations']:
        console.print("\n[bold blue]💡 Recommandations:[/bold blue]")
        for rec in match_result['recommendations']:
            console.print(f"- {rec}")

@cli.command()
@click.option('--profil', '-p', type=int, help="ID du profil CV à utiliser (par défaut: profil par défaut).")
@click.option('--offre', '-o', required=True, type=str, help="ID de l'offre d'emploi.")
@click.option('--section', '-s', type=click.Choice(['all', 'summary', 'skills', 'experience']), 
              default='all', help="Section du CV à améliorer.")
@click.option('--output', type=click.Path(), help="Fichier de sortie pour enregistrer les modifications.")
@click.option('--preview/--no-preview', default=True, help="Afficher un aperçu des modifications.")
def improve_cv(profil, offre, section, output, preview):
    """
    Améliorer les sections d'un CV pour une offre spécifique.
    
    Exemples:
    ftcli improve-cv --offre 12345678 --section skills
    ftcli improve-cv -o 12345678 -s summary --output cv_amelioré.md
    """
    # Récupération du profil
    if profil is None:
        config = get_config()
        profil = config.get('default_profile')
        if profil is None:
            console.print("[bold red]Erreur:[/bold red] Aucun profil spécifié et aucun profil par défaut défini.")
            return
    
    # Récupération des données du profil
    profile = database.get_profile_by_id(profil)
    if not profile:
        console.print(f"[bold red]Erreur:[/bold red] Aucun profil trouvé avec l'ID {profil}")
        return
    
    # Récupération des détails de l'offre
    with console.status(f"[bold green]Récupération des détails de l'offre {offre}...[/bold green]"):
        from .client import FranceTravailClient
        from .auth import FranceTravailAuthenticator
        
        try:
            auth = FranceTravailAuthenticator()
            client = FranceTravailClient(auth)
            offer = client.get_offer_details(offre)
            
            if not offer:
                console.print(f"[bold red]Erreur:[/bold red] Impossible de récupérer les détails de l'offre {offre}")
                return
            
            offer_description = f"{offer.get('intitule', '')}\n\n{offer.get('description', '')}"
            
        except Exception as e:
            console.print(f"[bold red]Erreur lors de la récupération de l'offre:[/bold red] {str(e)}")
            return
    
    # Amélioration du CV
    with console.status("[bold green]Analyse et amélioration en cours...[/bold green]"):
        try:
            cv_text = profile['extracted_text']
            improvements = gemini_utils.regenerate_cv_sections(cv_text, offer_description, section)
            
            if not improvements:
                console.print("[yellow]Aucune amélioration n'a pu être générée.[/yellow]")
                return
            
            # Affichage des améliorations
            if preview:
                console.print("\n[bold blue]=== AMÉLIORATIONS PROPOSÉES ===[/bold blue]\n")
                
                for sect, content in improvements.items():
                    if content:
                        console.print(Panel(
                            content,
                            title=f"Section: {sect.upper()}",
                            border_style="blue",
                            expand=False
                        ))
                        console.print("\n" + "-" * 50 + "\n")
            
            # Sauvegarde dans un fichier si demandé
            if output:
                with open(output, 'w', encoding='utf-8') as f:
                    for sect, content in improvements.items():
                        if content:
                            f.write(f"=== {sect.upper()} ===\n\n{content}\n\n")
                console.print(f"[bold green]✓[/bold green] Améliorations enregistrées dans [cyan]{output}[/cyan]")
            
            console.print("\n[bold]Conseil:[/bold] Personnalisez ces suggestions pour qu'elles reflètent parfaitement votre expérience.")
            
        except Exception as e:
            console.print(f"[bold red]Erreur lors de l'amélioration du CV:[/bold red] {str(e)}")

@cli.command()
@click.option('--profil', '-p', type=int, help="ID du profil CV à utiliser (par défaut: profil par défaut).")
@click.option('--offre', '-o', required=True, type=str, help="ID de l'offre d'emploi.")
@click.option('--details/--no-details', default=True, help="Afficher les détails de l'analyse.")
@click.option('--save', '-s', is_flag=True, help="Sauvegarder les résultats dans un fichier.")
def match(profil, offre, details, save):
    """
    Analyser la compatibilité entre un profil CV et une offre d'emploi.
    
    Exemples:
    ftcli match --offre 12345678 --profil 1
    ftcli match -o 12345678 -p 2 --no-details
    """
    # Récupération du profil
    if profil is None:
        config = get_config()
        profil = config.get('default_profile')
        if profil is None:
            console.print("[bold red]Erreur:[/bold red] Aucun profil spécifié et aucun profil par défaut défini.")
            console.print("Utilisez [bold]--profil ID[/bold] ou définissez un profil par défaut avec :")
            console.print("[bold]ftcli config set default_profile ID[/bold]")
            return
        console.print(f"[dim i]Utilisation du profil par défaut: {profil}[/dim i]")
    
    # Analyse de compatibilité
    with console.status(f"[bold green]Analyse de la compatibilité...[/bold green]"):
        match_result = actions.handle_match(profile_id=profil, offer_id=offre)
    
    if not match_result:
        console.print("[bold red]Erreur lors de l'analyse de compatibilité.[/bold red]")
        return
    
    # Affichage des résultats
    if details:
        display_match_results(match_result)
    else:
        score = match_result.get('score', 0)
        score_color = "green" if score >= 75 else "yellow" if score >= 40 else "red"
        console.print(f"\n[bold]Score de compatibilité:[/bold] [{score_color}]{score}%[/{score_color}]")
    
    # Sauvegarde des résultats si demandé
    if save:
        filename = f"compatibilite_profil{profil}_offre{offre}.json"
        filepath = DATA_DIR / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(match_result, f, ensure_ascii=False, indent=2)
        console.print(f"\n[bold green]✓[/bold green] Résultats sauvegardés dans : [cyan]{filepath}[/cyan]")

@cli.group()
def profils():
    """
    Gestion des profils CV.
    
    Permet de lister, ajouter, supprimer et gérer vos profils CV.
    """
    pass

@profils.command('lister')
def lister_profils():
    """Lister tous les profils CV enregistrés."""
    profiles = database.get_all_profiles()
    
    if not profiles:
        console.print("[yellow]Aucun profil trouvé.[/yellow]")
        console.print('\nPour ajouter un profil : [bold]ftcli profils analyser mon_cv.pdf "Mon Profil"[/bold]')
        return
    
    # Récupération du profil par défaut
    config = get_config()
    default_profile = config.get('default_profile')
    
    # Création du tableau
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("ID", style="dim", width=6)
    table.add_column("Nom")
    table.add_column("Date de création", style="dim")
    table.add_column("Dernière mise à jour", style="dim")
    table.add_column("Par défaut")
    
    for profile in profiles:
        is_default = "✅" if profile['id'] == default_profile else ""
        table.add_row(
            str(profile['id']),
            profile['name'],
            profile['created_at'],
            profile['updated_at'] or "-",
            is_default
        )
    
    console.print("\n[bold]Vos profils CV:[/bold]")
    console.print(table)
    console.print("\nPour utiliser un profil par défaut : [bold]ftcli config set default_profile ID[/bold]")

@profils.command('analyser')
@click.argument('fichier', type=click.Path(exists=True))
@click.argument('nom_profil')
@click.option('--force', '-f', is_flag=True, help="Forcer la mise à jour si le profil existe déjà.")
def analyser_profil(fichier, nom_profil, force):
    """
    Créer un profil à partir d'un fichier PDF ou texte.
    
    Exemples:
    ftcli profils analyser mon_cv.pdf "Mon Profil"
    ftcli profils analyser mon_cv.txt "Autre Profil" --force
    """
    # Vérification de l'extension du fichier
    if not (fichier.lower().endswith('.pdf') or fichier.lower().endswith('.txt')):
        console.print("[bold red]Erreur:[/bold red] Le fichier doit être au format PDF ou TXT.")
        return
    
    # Vérification de l'existence d'un profil avec le même nom
    existing_profile = database.get_profile_by_name(nom_profil)
    if existing_profile and not force:
        console.print(f"[bold red]Erreur:[/bold red] Un profil avec le nom '{nom_profil}' existe déjà.")
        console.print("Utilisez l'option [bold]--force[/bold] pour le mettre à jour.")
        return
    
    # Traitement du fichier
    with console.status(f"[bold green]Analyse du fichier {fichier}...[/bold green]"):
        try:
            if existing_profile and force:
                # Mise à jour du profil existant
                profile_id = existing_profile['id']
                database.update_profile(profile_id, {
                    'name': nom_profil,
                    'source_file': fichier,
                    'extracted_text': extract_text_from_file(fichier)
                })
                message = f"Profil '{nom_profil}' mis à jour avec succès (ID: {profile_id})"
            else:
                # Création d'un nouveau profil
                profile_id = database.add_profile({
                    'name': nom_profil,
                    'source_file': fichier,
                    'extracted_text': extract_text_from_file(fichier)
                })
                message = f"Nouveau profil créé avec succès (ID: {profile_id})"
            
            console.print(f"[bold green]✓ {message}[/bold green]")
            
            # Proposition de définir comme profil par défaut si c'est le seul
            if len(database.get_all_profiles()) == 1:
                config_set('default_profile', str(profile_id))
                console.print(f"[bold]Ce profil a été défini comme profil par défaut.[/bold]")
        
        except Exception as e:
            console.print(f"[bold red]Erreur lors de l'analyse du fichier:[/bold red] {str(e)}")

def extract_text_from_file(filepath: str) -> str:
    """Extrait le texte d'un fichier PDF ou TXT"""
    if filepath.lower().endswith('.pdf'):
        # Utilisation de PyPDF2 pour extraire le texte des PDF
        try:
            import PyPDF2
            with open(filepath, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                return text.strip()
        except ImportError:
            console.print("[yellow]Installation de PyPDF2 nécessaire pour les fichiers PDF: pip install PyPDF2[/yellow]")
            return ""
    else:
        # Lecture directe pour les fichiers texte
        with open(filepath, 'r', encoding='utf-8') as file:
            return file.read()

@cli.group()
def config():
    """
    Gestion de la configuration de l'application.
    
    Permet de définir et visualiser les paramètres de configuration.
    """
    pass

@config.command('get')
@click.argument('key', required=False)
def get_config_value(key):
    """Afficher la valeur d'une clé de configuration."""
    config = get_config()
    if key:
        value = config.get(key, "Non défini")
        console.print(f"{key} = {value}")
    else:
        # Afficher toutes les configurations
        if not config:
            console.print("[yellow]Aucune configuration définie.[/yellow]")
            return
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Clé")
        table.add_column("Valeur")
        
        for k, v in config.items():
            table.add_row(k, str(v))
        
        console.print("\n[bold]Configuration actuelle:[/bold]")
        console.print(table)

@config.command('set')
@click.argument('key')
@click.argument('value')
def set_config_value(key, value):
    """Définir une valeur de configuration."""
    try:
        config_set(key, value)
        console.print(f"[bold green]✓ Configuration mise à jour: {key} = {value}[/bold green]")
    except Exception as e:
        console.print(f"[bold red]Erreur lors de la mise à jour de la configuration: {str(e)}[/bold red]")

@cli.command()
@click.argument('query')
@click.option('--interactif/--non-interactif', default=True, help="Mode interactif avec confirmation des actions.")
@click.option('--max-steps', type=int, default=10, help="Nombre maximum d'étapes d'exécution.")
def agent(query, interactif, max_steps):
    """
    Utiliser l'agent intelligent avec une requête en langage naturel.
    """
    console.print(f"[bold]Exécution de la requête:[/bold] {query}")
    # Implémentation de l'agent intelligent
    result = gemini_utils.generate_agent_step(query, max_steps)
    console.print(Panel(result, title="Résultat de l'agent", border_style="green"))

@cli.command('update-cv')
@click.option('--profil', '-p', type=int, help="ID du profil CV à mettre à jour.")
@click.option('--offre', '-o', required=True, type=str, help="ID de l'offre d'emploi pour guider les mises à jour.")
def update_cv(profil, offre):
    """
    Mettre à jour un profil CV existant en fonction d'une offre spécifique.
    
    Exemples:
    ftcli update-cv --profil 1 --offre 12345678
    """
    # Récupération du profil
    if profil is None:
        config = get_config()
        profil = config.get('default_profile')
        if profil is None:
            console.print("[bold red]Erreur:[/bold red] Aucun profil spécifié et aucun profil par défaut défini.")
            return
    
    # Logique de mise à jour du CV
    console.print(f"[bold]Mise à jour du profil {profil} en fonction de l'offre {offre}...[/bold]")
    # Implémentation à compléter

# Commande pour suivre les candidatures
@cli.group('candidatures')
def candidatures():
    """Gestion des candidatures et du suivi des offres."""
    pass

@candidatures.command('ajouter')
@click.argument('offre_id')
@click.option('--profil', '-p', type=int, help="ID du profil utilisé pour la candidature.")
@click.option('--date', '-d', help="Date de candidature (format: AAAA-MM-JJ).")
@click.option('--statut', '-s', default='envoyée', 
              type=click.Choice(['en_cours', 'envoyée', 'relancée', 'entretien', 'refusée', 'acceptée']),
              help="Statut de la candidature.")
@click.option('--notes', '-n', help="Notes supplémentaires sur la candidature.")
def ajouter_candidature(offre_id, profil, date, statut, notes):
    """Ajouter une nouvelle candidature au suivi."""
    # Logique d'ajout de candidature
    console.print(f"[bold]Ajout de la candidature pour l'offre {offre_id}...[/bold]")
    # Implémentation à compléter

@candidatures.command('lister')
@click.option('--statut', '-s', help="Filtrer par statut.")
@click.option('--tri', '-t', type=click.Choice(['date', 'offre', 'statut']), default='date',
              help="Critère de tri.")
@click.option('--inverse', '-i', is_flag=True, help="Inverser l'ordre de tri.")
def lister_candidatures(statut, tri, inverse):
    """Lister les candidatures enregistrées."""
    # Logique de liste des candidatures
    console.print("[bold]Liste des candidatures:[/bold]")
    # Implémentation à compléter

# Point d'entrée principal
if __name__ == '__main__':
    try:
        cli()
    except Exception as e:
        console.print(f"\n[bold red]Erreur inattendue:[/bold red] {str(e)}")
        if os.getenv("DEBUG"):
            import traceback
            console.print("\n[dim]" + traceback.format_exc() + "[/dim]")
        raise SystemExit(1)
