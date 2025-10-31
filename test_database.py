import os
from ftcli import database

def run_database_tests():
    """
    Exécute une série de tests pour le module database.py.
    Crée, liste et récupère des profils pour valider les opérations.
    """
    print("--- Début des tests du module 'database' ---")
    
    # S'assure que la base de données est propre pour le test
    if os.path.exists(database.DB_FILE):
        os.remove(database.DB_FILE)
        print("Ancienne base de données de test supprimée.")

    # 1. Initialisation
    print("\n1. Initialisation de la base de données...")
    database.initialize_database()
    assert os.path.exists(database.DB_FILE), "Le fichier de la base de données n'a pas été créé."
    print("   ✅ SUCCÈS : La base de données a été initialisée.")

    # 2. Création d'un profil
    print("\n2. Test de la création de profil...")
    dummy_skills = {"languages": ["Python", "SQL"], "frameworks": ["FastAPI"]}
    profile_id = database.create_profile(
        name="profil_test_dev",
        text="Ceci est le texte extrait d'un CV de test.",
        skills=dummy_skills
    )
    assert isinstance(profile_id, int), "La création de profil n'a pas retourné un ID entier."
    print(f"   ✅ SUCCÈS : Profil 'profil_test_dev' créé avec l'ID : {profile_id}")

    # 3. Liste des profils
    print("\n3. Test de la liste des profils...")
    profiles = database.list_all_profiles()
    assert len(profiles) == 1, "La liste des profils devrait contenir 1 élément."
    assert profiles[0]['name'] == "profil_test_dev", "Le nom du profil dans la liste est incorrect."
    print("   ✅ SUCCÈS : La liste des profils fonctionne.")
    print(f"      Profil trouvé : ID={profiles[0]['id']}, Nom='{profiles[0]['name']}'")

    # 4. Récupération par ID
    print("\n4. Test de la récupération par ID...")
    retrieved_profile = database.get_profile_by_id(profile_id)
    assert retrieved_profile is not None, "Le profil n'a pas été trouvé par son ID."
    assert retrieved_profile['name'] == "profil_test_dev", "Le nom du profil récupéré est incorrect."
    retrieved_skills = json.loads(retrieved_profile['skills_json'])
    assert retrieved_skills["languages"] == ["Python", "SQL"], "Les compétences récupérées sont incorrectes."
    print("   ✅ SUCCÈS : La récupération du profil par ID fonctionne.")

    print("\n🎉 TOUS LES TESTS DE LA BASE DE DONNÉES SONT PASSÉS ! 🎉")

    # Nettoyage final
    os.remove(database.DB_FILE)
    print("\nBase de données de test nettoyée.")


if __name__ == "__main__":
    import json
    run_database_tests()
