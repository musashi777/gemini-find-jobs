from dotenv import load_dotenv
from ftcli import gemini_utils

# Un exemple de texte de CV pour le test
SAMPLE_CV_TEXT = """
Jean Dupont - Développeur Python Senior

Expérience Professionnelle:
- Lead Developer chez TechCorp (2020-2024)
  - Gestion d'une équipe de 5 développeurs.
  - Architecture et développement d'une API REST avec FastAPI.
  - Excellente communication avec les chefs de produit.
- Développeur Backend chez DataSolutions (2017-2020)
  - Maintenance d'applications Django.
  - Travail en équipe sur des projets agiles.

Compétences Techniques:
- Langages: Python, SQL, JavaScript
- Frameworks: FastAPI, Django, React
- Outils: Docker, Git, AWS

Qualités:
Autonome, rigoureux et bon esprit d'équipe.
"""

def run_gemini_test():
    """Teste la fonction d'analyse de CV du module gemini_utils."""
    print("--- Début du test du module 'gemini_utils' ---")
    
    print("1. Chargement de la clé d'API...")
    load_dotenv()
    
    print("\n2. Envoi du texte du CV à l'API Gemini pour analyse...")
    extracted_skills = gemini_utils.analyze_cv_from_text(SAMPLE_CV_TEXT)
    
    if not extracted_skills:
        print("\n❌ ÉCHEC : L'analyse n'a retourné aucune donnée. Vérifiez votre clé API ou l'erreur ci-dessus.")
        return

    print("\n3. Vérification du résultat...")
    assert isinstance(extracted_skills, dict), "La réponse n'est pas un dictionnaire."
    assert "technical_skills" in extracted_skills, "La clé 'technical_skills' est manquante."
    assert "soft_skills" in extracted_skills, "La clé 'soft_skills' est manquante."
    assert "experience_summary" in extracted_skills, "La clé 'experience_summary' est manquante."
    
    print("   ✅ SUCCÈS : La réponse est un dictionnaire structuré correctement.")
    
    print("\n--- Données extraites par l'IA ---")
    print(f"Compétences Techniques: {extracted_skills.get('technical_skills')}")
    print(f"Compétences Comportementales: {extracted_skills.get('soft_skills')}")
    print(f"Résumé de l'expérience: {extracted_skills.get('experience_summary')}")
    print("---------------------------------")
    
    print("\n🎉 TEST DU MODULE GEMINI RÉUSSI ! 🎉")

if __name__ == "__main__":
    run_gemini_test()
