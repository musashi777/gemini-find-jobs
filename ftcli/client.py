import requests
from rich.console import Console
from .auth import FranceTravailAuthenticator

BASE_API_URL = "https://api.francetravail.io/partenaire/offresdemploi/v2"
console = Console()

class FranceTravailClient:
    def __init__(self, authenticator: FranceTravailAuthenticator):
        self.session = requests.Session()
        self.session.auth = authenticator.get_auth_client()

    def search_offers(self, params: dict) -> dict | None:
        endpoint = f"{BASE_API_URL}/offres/search"
        try:
            response = self.session.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            console.print(f"\n[bold red]Erreur API (search):[/bold red] [italic red]{e}[/italic red]")
            return None

    def get_offer_details(self, offer_id: str) -> dict | None:
        endpoint = f"{BASE_API_URL}/offres/{offer_id}"
        try:
            response = self.session.get(endpoint)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            console.print(f"\n[bold red]Erreur API (details pour l'offre {offer_id}):[/bold red] [italic red]{e}[/italic red]")
            return None
