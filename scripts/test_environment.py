#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script de test de l'environnement SmartSum
Vérifie que toutes les dépendances sont correctement installées
"""

import sys

def test_imports():
    """Test l'importation de toutes les bibliothèques nécessaires"""
    
    print("🧪 Test de l'environnement SmartSum\n")
    print("=" * 50)
    
    # Liste des packages à tester
    packages = [
        ("fitz", "PyMuPDF"),
        ("spacy", "spaCy"),
        ("sklearn", "scikit-learn"),
        ("networkx", "NetworkX"),
        ("pandas", "Pandas"),
        ("numpy", "NumPy"),
        ("streamlit", "Streamlit"),
        ("rouge_score", "ROUGE Score"),
        ("tqdm", "tqdm"),
        ("pytest", "pytest"),
    ]
    
    all_ok = True
    
    for module_name, display_name in packages:
        try:
            module = __import__(module_name)
            version = getattr(module, '__version__', 'N/A')
            print(f"✅ {display_name:20} - version {version}")
        except ImportError as e:
            print(f"❌ {display_name:20} - ERREUR: {e}")
            all_ok = False
    
    print("=" * 50)
    
    # Test spaCy français
    print("\n📦 Vérification du modèle spaCy français...")
    try:
        import spacy
        nlp = spacy.load("fr_core_news_md")
        print(f"✅ Modèle français 'fr_core_news_md' chargé avec succès")
        
        # Test rapide
        doc = nlp("Ceci est un test de spaCy en français.")
        print(f"   Test: {len(doc)} tokens détectés")
    except OSError:
        print("⚠️  Modèle français non trouvé. Installez-le avec:")
        print("   python -m spacy download fr_core_news_md")
        all_ok = False
    except Exception as e:
        print(f"❌ Erreur lors du chargement du modèle: {e}")
        all_ok = False
    
    print("=" * 50)
    print(f"\nPython: {sys.version}")
    print(f"Version: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    print("=" * 50)
    
    if all_ok:
        print("\n✅ Tous les tests ont réussi ! L'environnement est prêt.")
        return 0
    else:
        print("\n❌ Certains tests ont échoué. Vérifiez les messages ci-dessus.")
        return 1

if __name__ == "__main__":
    sys.exit(test_imports())
