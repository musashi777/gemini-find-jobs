from ftcli.actions import handle_search, handle_view_offer

def run_actions_tests():
    """
    Exécute un test visuel pour les fonctions du module actions.py.
    
    Ce script appelle les fonctions principales et affiche leur sortie
    formatée dans le terminal. L'utilisateur doit vérifier visuellement
    que la sortie est correcte.
    """
    print("--- Début des tests du module 'actions' ---")
    
    # --- Test 1: Recherche d'offres ---
    print("\n[TEST 1] Appel de handle_search(mots_cles='boulanger', departement='75')")
    print("----------------------------------------------------------------------")
    try:
        handle_search(mots_cles="boulanger", departement="75", max_results=5)
        print("\n[TEST 1] ✅ SUCCÈS VISUEL : Vérifiez qu'un tableau d'offres s'est affiché ci-dessus.")
    except Exception as e:
        print(f"\n[TEST 1] ❌ ÉCHEC : Une erreur est survenue : {e}")

    # --- Test 2: Affichage d'une offre valide ---
    # Remplacez '1234567' par un ID d'offre valide obtenu lors du test précédent
    # Pour un test automatisé, il faudrait récupérer l'ID dynamiquement.
    # Ici, nous utilisons un ID d'exemple qui pourrait ne pas fonctionner.
    # Mettez un ID valide que vous voyez dans le tableau ci-dessus pour un test réussi.
    VALID_OFFER_ID = "143XJLX" # NOTE: Cet ID peut devenir invalide.
    print(f"\n[TEST 2] Appel de handle_view_offer(offer_id='{VALID_OFFER_ID}')")
    print("----------------------------------------------------------------------")
    try:
        handle_view_offer(VALID_OFFER_ID)
        print(f"\n[TEST 2] ✅ SUCCÈS VISUEL : Vérifiez que le détail de l'offre {VALID_OFFER_ID} s'est affiché.")
    except Exception as e:
        print(f"\n[TEST 2] ❌ ÉCHEC : Une erreur est survenue : {e}")

    # --- Test 3: Affichage d'une offre invalide ---
    INVALID_OFFER_ID = "ID_INVALIDE_999"
    print(f"\n[TEST 3] Appel de handle_view_offer(offer_id='{INVALID_OFFER_ID}')")
    print("----------------------------------------------------------------------")
    try:
        handle_view_offer(INVALID_OFFER_ID)
        print(f"\n[TEST 3] ✅ SUCCÈS VISUEL : Vérifiez qu'un message d'erreur 'Impossible de trouver l'offre' s'est affiché.")
    except Exception as e:
        print(f"\n[TEST 3] ❌ ÉCHEC : Une erreur est survenue : {e}")

    print("\n--- Fin des tests ---")

if __name__ == "__main__":
    run_actions_tests()
