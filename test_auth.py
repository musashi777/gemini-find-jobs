import requests
from dotenv import load_dotenv
from ftcli.auth import FranceTravailAuthenticator

# URL d'un endpoint simple de l'API pour le test
TEST_API_URL = "https://api.francetravail.io/partenaire/offresdemploi/v2/offres/search"

def run_authentication_test():
    """
    Exécute un test d'intégration pour le FranceTravailAuthenticator.
    
    Ce script tente d'obtenir un jeton d'accès et de l'utiliser pour
    faire un appel authentifié à l'API France Travail.
    """
    print("--- Début du test d'authentification FTCLI ---")

    # 1. Charger les variables d'environnement du fichier .env
    print("1. Chargement des variables d'environnement...")
    load_dotenv()
    print("   ... Terminé.")

    try:
        # 2. Initialiser notre "assistant personnel"
        print("2. Initialisation de FranceTravailAuthenticator...")
        authenticator = FranceTravailAuthenticator()
        print("   ... Initialisation réussie.")

        # 3. Obtenir l'objet d'authentification qui gère le jeton
        auth_client = authenticator.get_auth_client()
        print("3. Objet d'authentification prêt.")

        # 4. Créer une session et tenter un appel API
        print("4. Tentative d'appel à l'API avec le jeton...")
        with requests.Session() as session:
            session.auth = auth_client
            
            # Faire un appel de test simple (demander 1 seul résultat)
            response = session.get(TEST_API_URL, params={"range": "0-0"})
            
            # Vérifier si l'appel a échoué (lève une exception pour les codes 4xx/5xx)
            response.raise_for_status() 

            print("\n🎉 \033[92mTEST RÉUSSI !\033[0m 🎉")
            print(f"   - L'authentification a fonctionné et l'API a répondu.")
            print(f"   - Code de statut HTTP : {response.status_code}")
            # Le code 206 "Partial Content" est une réponse normale pour une recherche paginée.
            
    except ValueError as e:
        print(f"\n❌ \033[91mERREUR DE CONFIGURATION\033[0m ❌")
        print(f"   - Détail : {e}")
        print("   - Action : Vérifiez que votre fichier .env existe et contient FT_CLIENT_ID et FT_CLIENT_SECRET.")
    except requests.exceptions.HTTPError as e:
        print(f"\n❌ \033[91mERREUR D'AUTHENTIFICATION OU D'API\033[0m ❌")
        print(f"   - Code de statut HTTP : {e.response.status_code}")
        print(f"   - Réponse de l'API : {e.response.text}")
        if e.response.status_code == 401:
            print("   - Cause probable : Vos identifiants (Client ID/Secret) sont incorrects ou révoqués.")
        elif e.response.status_code == 403:
             print("   - Cause probable : Vos identifiants sont valides, mais le 'scope' est incorrect ou vous n'avez pas souscrit à l'API 'Offres d'emploi v2'.")
        else:
             print("   - Cause probable : Un problème côté serveur de l'API France Travail.")
    except requests.exceptions.RequestException as e:
        print(f"\n❌ \033[91mERREUR DE CONNEXION\033[0m ❌")
        print(f"   - Détail : {e}")
        print("   - Action : Vérifiez votre connexion internet et que l'API France Travail est accessible.")
    finally:
        print("\n--- Fin du test d'authentification ---")

if __name__ == "__main__":
    run_authentication_test()
