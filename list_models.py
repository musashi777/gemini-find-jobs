import google.generativeai as genai
from dotenv import load_dotenv
import os

def check_available_models():
    """
    Se connecte à l'API Google et liste tous les modèles disponibles
    pour la clé d'API configurée qui supportent la génération de contenu.
    """
    print("--- Début de la vérification des modèles Gemini disponibles ---")
    
    try:
        # 1. Charger la clé d'API depuis le fichier .env
        load_dotenv()
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("❌ ERREUR : La variable GEMINI_API_KEY n'est pas trouvée dans le fichier .env.")
            return
            
        genai.configure(api_key=api_key)
        
        print("\nConnexion à l'API Google réussie. Recherche des modèles...")
        
        # 2. Demander la liste des modèles et filtrer ceux qui sont utiles
        print("Modèles disponibles pour la méthode 'generateContent':")
        print("----------------------------------------------------")
        
        found_models = False
        for model in genai.list_models():
            # On ne garde que les modèles qui peuvent générer du texte
            if 'generateContent' in model.supported_generation_methods:
                print(f"- {model.name}")
                found_models = True
        
        if not found_models:
            print("Aucun modèle compatible trouvé. Problème possible avec la clé d'API ou la configuration du projet Google Cloud.")

    except Exception as e:
        print(f"\n❌ Une erreur est survenue lors de la connexion à l'API : {e}")
        print("   Vérifiez que votre clé d'API est correcte et que l'API 'Generative Language' est activée dans votre projet Google Cloud.")
    
    finally:
        print("\n--- Fin de la vérification ---")


if __name__ == "__main__":
    check_available_models()
