import os
from dotenv import load_dotenv
from ftcli.auth import FranceTravailAuthenticator
from ftcli.client import FranceTravailClient

def run_integration_tests():
    """
    Exécute un test d'intégration pour les modules auth.py et client.py.
    
    Ce script vérifie la chaîne complète :
    1. Obtention du jeton (géré par auth.py).
    2. Recherche d'offres via le client.
    3. Récupération du détail d'une offre spécifique.
    """
    print("--- Début des tests d'intégration de la couche API ---")

    # 1. Charger les variables d'environnement
    print("1. Chargement de la configuration...")
    load_dotenv()

    try:
        # 2. Initialisation des modules
        print("2. Initialisation de l'authentificateur et du client API...")
        authenticator = FranceTravailAuthenticator()
        api_client = FranceTravailClient(authenticator)
        print("   ... Initialisation réussie.")

        # --- TEST DE LA RECHERCHE D'OFFRES ---
        print("\n3. Test de la méthode 'search_offers'...")
        search_params = {
            "motsCles": "développeur",
            "departement": "75", # Paris
            "range": "0-4" # 5 premiers résultats
        }
        search_results = api_client.search_offers(search_params)

        assert isinstance(search_results, dict), "La réponse de la recherche n'est pas un dictionnaire."
        assert "resultats" in search_results, "La clé 'resultats' est manquante dans la réponse."
        
        offers = search_results.get("resultats", [])
        assert len(offers) > 0, "La recherche n'a retourné aucune offre."
        
        print("   ✅ \033[92mSUCCÈS\033[0m : La recherche d'offres a fonctionné et retourné des résultats.")
        
        # --- TEST DU DÉTAIL D'UNE OFFRE ---
        print("\n4. Test de la méthode 'get_offer_details'...")
        first_offer_id = offers[0].get('id')
        assert first_offer_id, "Impossible de récupérer l'ID de la première offre."
        
        print(f"   - Récupération du détail pour l'offre ID : {first_offer_id}")
        details = api_client.get_offer_details(first_offer_id)

        assert isinstance(details, dict), "La réponse du détail n'est pas un dictionnaire."
        assert details.get('id') == first_offer_id, "L'ID de l'offre détaillée ne correspond pas."
        assert "intitule" in details, "La clé 'intitule' est manquante dans les détails."

        print(f"   ✅ \033[92mSUCCÈS\033[0m : La récupération des détails de l'offre '{details.get('intitule')}' a fonctionné.")

        print("\n🎉 \033[92mTOUS LES TESTS D'INTÉGRATION SONT PASSÉS !\033[0m 🎉")

    except (ValueError, AssertionError, requests.exceptions.RequestException) as e:
        print(f"\n❌ \033[91mUN TEST A ÉCHOUÉ\033[0m ❌")
        print(f"   - Erreur : {e}")
    finally:
        print("\n--- Fin des tests ---")

if __name__ == "__main__":
    # Importation de 'requests' ici pour que l'exception soit connue dans le bloc try/except
    import requests
    run_integration_tests()
