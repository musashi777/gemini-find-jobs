import os
from requests_oauth2client import OAuth2Client, OAuth2ClientCredentialsAuth

TOKEN_ENDPOINT = "https://entreprise.francetravail.fr/connexion/oauth2/access_token?realm=/partenaire"

class FranceTravailAuthenticator:
    def __init__(self):
        self.client_id = os.getenv("FT_CLIENT_ID")
        self.client_secret = os.getenv("FT_CLIENT_SECRET")
        if not self.client_id or not self.client_secret:
            raise ValueError("Les variables d'environnement FT_CLIENT_ID et FT_CLIENT_SECRET doivent être définies.")
        self.oauth2_client = OAuth2Client(token_endpoint=TOKEN_ENDPOINT, auth=(self.client_id, self.client_secret))

    def get_auth_client(self) -> OAuth2ClientCredentialsAuth:
        scope = f"api_offresdemploiv2 o2dsoffre application_{self.client_id}"
        return OAuth2ClientCredentialsAuth(client=self.oauth2_client, scope=scope)
        # toute la magie du cache et du renouvellement.
        auth_client = OAuth2ClientCredentialsAuth(
            client=self.oauth2_client,
            scope=scope
        )
        return auth_client
