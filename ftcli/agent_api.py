import json
import time
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

from . import gemini_utils
from . import actions

console = Console()

def execute_agent_query(query: str):
    console.print(Panel("🤖 Agent FTCLI Conversationnel Activé. Tapez 'stop' ou 'quitter' pour terminer.", style="bold cyan"))
    context = {"original_query": query, "history": [], "last_search_results": []}
    next_input = query

    while True:
        if next_input and next_input != context["original_query"]:
             context["history"].append({"role": "user", "content": next_input})
        plan = gemini_utils.generate_agent_step(context)
        if not plan or "action" not in plan:
            console.print("[bold red]L'agent n'a pas pu générer de plan. Fin de la session.[/bold red]")
            break
        thought = plan.get("thought", "Aucune pensée générée.")
        action = plan.get("action", {})
        action_name = action.get("name")
        action_params = action.get("params", {})
        console.print(Panel(f"[italic]{thought}[/italic]", title="🤔 Réflexion", border_style="yellow"))
        if not action_name:
            console.print("[bold red]L'agent n'a pas généré de nom d'action. Fin de la session.[/bold red]")
            break
        if action_name == "finish":
            console.print(Panel(Markdown(action_params.get("answer", "Mission accomplie !")), title="✅ Terminé", border_style="green"))
            break
        if action_name == "ask_user":
            question = action_params.get("question", "Avez-vous d'autres instructions ?")
            console.print(f"\n[bold magenta]🤖 Agent:[/bold magenta] {question}")
            user_response = console.input("[bold green]>>> Vous: [/bold green]")
            if user_response.lower() in ["stop", "quitter", "exit"]:
                console.print("[bold cyan]Fin de la session.[/bold cyan]"); break
            next_input = user_response
            context["history"].append({"role": "agent", "content": question})
            continue

        console.print(Panel(f"🔧 Exécution de [bold]{action_name}[/bold] avec les paramètres: {action_params}", title="Action", border_style="blue"))
        
        observation = ""
        if action_name == "search_jobs":
            results = actions.handle_search(display=False, **action_params)
            if results:
                context["last_search_results"] = results
                ids = [offer['id'] for offer in results]
                observation = f"Recherche réussie. {len(results)} offres trouvées avec les IDs : {ids}"
                console.print("\n[bold]Synthèse des offres trouvées par l'agent :[/bold]")
                actions.display_results_table(results)
            else:
                observation = "La recherche n'a retourné aucune offre."
        elif action_name == "match_compatibility":
            profile_id = action_params.get("profile_id")
            offer_id = action_params.get("offer_id")
            if not profile_id:
                observation = "Erreur du plan : profile_id manquant."
            elif offer_id == "all_from_search":
                if not context["last_search_results"]:
                    observation = "Erreur : Aucune recherche n'a été faite précédemment pour analyser."
                else:
                    console.print(f"-> [italic]L'agent va maintenant analyser les {len(context['last_search_results'])} offres trouvées...[/italic]")
                    actions.handle_batch_match(profile_id=profile_id, offers=context["last_search_results"])
                    observation = f"Analyse de compatibilité par lots effectuée pour {len(context['last_search_results'])} offres."
            elif offer_id:
                actions.handle_match(profile_id=profile_id, offer_id=offer_id)
                observation = f"Analyse de compatibilité effectuée pour l'offre {offer_id}."
            else:
                observation = "Erreur du plan : offer_id manquant."
        else:
            observation = f"Erreur : Action inconnue '{action_name}'."

        context["history"].append({"role": "agent", "thought": thought, "action": action, "observation": observation})
        next_input = ""
