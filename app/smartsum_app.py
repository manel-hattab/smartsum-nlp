#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SmartSum - Application Streamlit
Interface web pour résumé automatique et Question Answering sur documents français.
"""

import sys
from pathlib import Path
import streamlit as st
import tempfile
import time

# Ajouter le projet au path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.preprocessing.pipeline import preprocess_document
from src.summarization.extractive import (
    lead3_summarize,
    tfidf_summarize,
    textrank_summarize
)
from src.summarization.abstractive import (
    abstractive_summarize_auto,
    load_abstractive_model
)
from src.qa.rag_pipeline import RAGPipeline


# Configuration de la page
st.set_page_config(
    page_title="SmartSum - Résumé & QA",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Style CSS personnalisé
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c3e50;
        margin-top: 2rem;
        margin-bottom: 1rem;
        border-bottom: 2px solid #1f77b4;
        padding-bottom: 0.5rem;
    }
    .info-box {
        background-color: #e8f4f8;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #d4edda;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #28a745;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #fff3cd;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ffc107;
        margin: 1rem 0;
    }
    .summary-box {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border: 1px solid #dee2e6;
        margin: 1rem 0;
        font-size: 1.1rem;
        line-height: 1.6;
        color: #000000;
    }
    .passage-box {
        background-color: #fff;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 3px solid #17a2b8;
        margin: 0.5rem 0;
        font-size: 0.95rem;
        color: #000000;
    }
</style>
""", unsafe_allow_html=True)


# Fonctions de cache pour les modèles
@st.cache_resource(show_spinner=False)
def get_abstractive_model():
    """
    Cache le modèle BARThez-OrangeSum.
    
    Returns:
        tuple: (tokenizer, model) ou None si échec
    """
    try:
        return load_abstractive_model()
    except Exception as e:
        st.error(f"❌ Erreur lors du chargement du modèle BARThez: {type(e).__name__}: {e}")
        st.warning("Le résumé abstractif n'est pas disponible. Utilisez les méthodes extractives.")
        return None


@st.cache_resource
def get_rag_pipeline():
    """Cache le pipeline RAG."""
    try:
        print("Initializing RAG pipeline...")
        rag = RAGPipeline(
            chunk_size=3,
            overlap=1,
            top_k_retrieval=3,
            confidence_threshold=0.35
        )
        print("RAG pipeline initialized successfully")
        return rag

    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"ERROR initializing RAG: {error_details}")
        st.error(
            f"❌ Erreur lors de l'initialisation du RAG: "
            f"{type(e).__name__}: {e}"
        )
        return None


def save_uploaded_file(uploaded_file):
    """Sauvegarde temporairement le fichier uploadé."""
    suffix = Path(uploaded_file.name).suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
        tmp_file.write(uploaded_file.getvalue())
        return tmp_file.name


def display_document_info(doc_data):
    """Affiche les informations du document."""
    st.markdown('<div class="info-box">', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("📝 Phrases", f"{doc_data['num_sentences']:,}")
    
    with col2:
        st.metric("📊 Caractères", f"{len(doc_data['text']):,}")
    
    with col3:
        words = len(doc_data['text'].split())
        st.metric("🔤 Mots", f"{words:,}")
    
    st.markdown('</div>', unsafe_allow_html=True)


def generate_summary(doc_data, method, num_sentences=None):
    """Génère un résumé selon la méthode choisie."""
    text = doc_data['text']
    sentences = doc_data['sentences']
    
    start_time = time.time()
    
    # Normaliser les noms de méthode
    if method.startswith("TextRank"):
        method = "TextRank"
    elif method.startswith("Lead-3"):
        method = "Lead-3"
    elif method.startswith("TF-IDF"):
        method = "TF-IDF"
    
    if method == "Lead-3":
        summary = lead3_summarize(text, num_sentences=num_sentences or 3)
        
    elif method == "TF-IDF":
        summary = tfidf_summarize(text, num_sentences=num_sentences or 3)
        
    elif method == "TextRank":
        summary = textrank_summarize(text, num_sentences=num_sentences or 3)
        
    elif method == "BARThez":
        try:
            # Lazy loading: charger le modèle seulement maintenant
            model_result = get_abstractive_model()
            
            if model_result is None:
                # Modèle non disponible, afficher un message d'erreur
                return "❌ Le modèle BARThez n'est pas disponible. Vérifiez l'installation.", 0.0
            
            tokenizer, model = model_result
            
            # Utiliser la méthode automatique pour gérer les documents longs
            summary = abstractive_summarize_auto(
                text,
                tokenizer=tokenizer,
                model=model,
                max_output_length=142
            )
        except Exception as e:
            # Capture toutes les exceptions pour éviter le crash
            error_msg = f"❌ Erreur lors de la génération abstractive: {type(e).__name__}: {str(e)}"
            print(f"[ERROR] {error_msg}")  # Log to console
            import traceback
            traceback.print_exc()  # Print full traceback to console
            return error_msg, 0.0
    
    else:
        summary = "Méthode non reconnue."
    
    duration = time.time() - start_time
    
    return summary, duration


def main():
    """Fonction principale de l'application."""
    
    # En-tête
    st.markdown('<div class="main-header">📄 SmartSum</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sub-header">Résumé automatique et Question Answering pour documents français</div>',
        unsafe_allow_html=True
    )
    
    # Sidebar - Upload de document
    with st.sidebar:
        st.markdown("### 📁 Document")
        
        uploaded_file = st.file_uploader(
            "Choisir un fichier",
            type=["pdf", "txt"],
            help="Formats acceptés : PDF, TXT"
        )
        
        if uploaded_file:
            st.success(f"✓ {uploaded_file.name}")
            
            # Bouton pour réinitialiser
            if st.button("🔄 Nouveau document"):
                st.session_state.clear()
                st.rerun()
        
        st.markdown("---")
        
        # Informations
        with st.expander("Information - A propos"):
            st.markdown("""
            **SmartSum** combine :
            - **Résumés extractifs** (TextRank, Lead-3, TF-IDF) - **Rapides**
            - **Résumé abstractif** (BARThez) - **Reformule le texte**
            - **Question Answering** (RAG avec CamemBERT)
            
            → **Recommandation:** Utilisez TextRank pour des résultats rapides
            
            **Projet NLP** - 3ème année Licence
            """)
    
    # Traitement du document
    if uploaded_file is not None:
        
        # Vérifier si c'est un nouveau document
        if 'current_file' not in st.session_state or st.session_state.current_file != uploaded_file.name:
            st.session_state.current_file = uploaded_file.name
            st.session_state.doc_data = None
            st.session_state.rag_indexed = False
            # Clear previous results when loading a new document
            st.session_state.last_summary = None
            st.session_state.comparison_results = None
            st.session_state.qa_history = []
        
        # Prétraiter le document si nécessaire
        if st.session_state.doc_data is None:
            with st.spinner("Chargement et prétraitement du document..."):
                try:
                    temp_path = save_uploaded_file(uploaded_file)
                    doc_data = preprocess_document(temp_path)
                    st.session_state.doc_data = doc_data
                    st.session_state.temp_path = temp_path
                    
                except Exception as e:
                    st.error(f"❌ Erreur lors du chargement : {e}")
                    return
        
        doc_data = st.session_state.doc_data
        
        # Afficher les informations du document
        st.markdown('<div class="section-header">📊 Informations du Document</div>', unsafe_allow_html=True)
        display_document_info(doc_data)
        
        # Tabs pour les différentes fonctionnalités
        tab1, tab2, tab3 = st.tabs([
            "Résumé Automatique",
            "Question Answering",
            "Comparaison des Méthodes"
        ])
        
        # ===== TAB 1: Résumé Automatique =====
        with tab1:
            st.markdown('<div class="section-header">Génération de Résumé</div>', unsafe_allow_html=True)
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                method = st.selectbox(
                    "Méthode de résumé",
                    ["TextRank (Recommandé)", "Lead-3", "TF-IDF", "BARThez (Abstractif)"],
                    help="TextRank: Rapide et efficace | Lead-3: Premières phrases | TF-IDF: Fréquence des termes | BARThez: Abstractif, reformule le texte"
                )
            
            # Normaliser le nom de la méthode
            method_normalized = method.replace(" (Recommandé)", "").replace(" (Abstractif)", "")
            
            with col2:
                if "BARThez" not in method:
                    num_sentences = st.slider(
                        "Nombre de phrases",
                        min_value=1,
                        max_value=min(10, doc_data['num_sentences']),
                        value=3
                    )
                else:
                    num_sentences = None
                    st.info("Longueur automatique")
            
            # Afficher un avertissement pour BARThez
            if "BARThez" in method:
                st.info("""
ℹ️ BARThez-OrangeSum

Modèle français spécialisé pour la génération de résumés abstractifs.
• Reformule et synthétise le contenu
• Traitement: quelques secondes sur CPU
• Compatible documents longs
                """)
            
            if st.button("Générer le résumé", type="primary", key="generate_summary_btn"):
                
                with st.spinner(f"Génération du résumé avec {method_normalized}..."):
                    try:
                        summary, duration = generate_summary(doc_data, method_normalized, num_sentences)
                        
                        # Vérifier si c'est un message d'erreur
                        if summary and summary.startswith("❌"):
                            st.error(summary)
                            st.session_state.last_summary = None
                        else:
                            # Stocker dans session_state
                            st.session_state.last_summary = summary
                            st.session_state.last_summary_duration = duration
                            st.session_state.last_summary_method = method_normalized
                        
                    except KeyboardInterrupt:
                        raise  # Allow Ctrl+C to work
                    except Exception as e:
                        import traceback
                        error_detail = traceback.format_exc()
                        print(f"[STREAMLIT ERROR] Exception in generate_summary:")
                        print(error_detail)
                        
                        st.error(f"❌ Erreur lors de la génération : {type(e).__name__}: {str(e)}")
                        with st.expander("Détails de l'erreur (pour débogage)"):
                            st.code(error_detail)
                        st.session_state.last_summary = None
            
            # Afficher le dernier résumé s'il existe
            if 'last_summary' in st.session_state and st.session_state.last_summary:
                st.markdown('<div class="success-box">', unsafe_allow_html=True)
                st.markdown(f"**✓ Résumé généré en {st.session_state.last_summary_duration:.2f}s** (Méthode: {st.session_state.last_summary_method})")
                st.markdown('</div>', unsafe_allow_html=True)
                
                # Afficher le résumé dans une zone lisible
                st.markdown("**Résumé:**")
                st.info(st.session_state.last_summary)
                
                # Statistiques du résumé
                summary_words = len(st.session_state.last_summary.split())
                original_words = len(doc_data['text'].split())
                compression_ratio = (1 - summary_words / original_words) * 100
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Mots résumé", summary_words)
                with col2:
                    st.metric("Mots original", original_words)
                with col3:
                    st.metric("Compression", f"{compression_ratio:.1f}%")
        
        # ===== TAB 2: Question Answering =====
        with tab2:
            st.markdown('<div class="section-header">Question Answering</div>', unsafe_allow_html=True)
            
            st.markdown("""
            <div class="info-box">
            → <strong>Le système recherche dans le document COMPLET</strong> (pas seulement le résumé)
            et extrait des réponses précises avec indication des passages sources.
            </div>
            """, unsafe_allow_html=True)
            
            # Initialize QA conversation history in session state
            if 'qa_history' not in st.session_state:
                st.session_state.qa_history = []
            
            # Indexer le document pour RAG si nécessaire
            if not st.session_state.get('rag_indexed', False):
                try:
                    rag = get_rag_pipeline()
                    if rag is None:
                        st.error("❌ Le système de QA n'est pas disponible")
                    else:
                        # First, load the QA model (this can take time)
                        if not rag.qa_model.model_loaded:
                            st.info("⏳ Chargement du modèle de Question Answering (première fois, peut prendre 20-60 secondes)...")
                            st.warning("Ne fermez pas la page, le modèle se télécharge...")
                            with st.spinner("Téléchargement et chargement du modèle CamemBERT..."):
                                print("Loading QA model during indexing...")
                                rag.qa_model.load_model()
                                print("QA model loaded successfully")
                        
                        # Then index the document
                        with st.spinner("Indexation du document..."):
                            rag.index_document(st.session_state.temp_path)
                        
                        st.session_state.rag = rag
                        st.session_state.rag_indexed = True
                        st.success("✓ Document indexé et modèle QA prêt")
                        st.rerun()  # Rerun to show the QA interface
                        
                except Exception as e:
                    import traceback
                    error_details = traceback.format_exc()
                    st.error(f"❌ Erreur d'indexation : {type(e).__name__}: {e}")
                    st.info("Le système de Question Answering n'est pas disponible.")
                    with st.expander("Détails de l'erreur (pour debug)"):
                        st.code(error_details)
                    print(f"ERROR in QA indexing: {error_details}")  # Log to terminal
            
            # Only show QA interface if RAG is indexed
            if st.session_state.get('rag_indexed', False):
                # Interface de question
                question = st.text_input(
                    "Votre question :",
                    placeholder="Ex: Quel est le sujet principal du document ?",
                    help="Posez une question factuelle sur le contenu du document",
                    key="qa_question_input"
                )
                
                col1, col2 = st.columns([1, 4])
                with col1:
                    ask_button = st.button("Rechercher", type="primary", key="ask_question_btn")
                with col2:
                    if st.button("Effacer l'historique", key="clear_history_btn"):
                        st.session_state.qa_history = []
                        st.rerun()
                
                if ask_button and question:
                    with st.spinner("Recherche de la réponse..."):
                        try:
                            rag = st.session_state.rag
                            result = rag.answer_question(question, return_context=True)
                            
                            # Store question and answer in history
                            st.session_state.qa_history.append({
                                'question': question,
                                'result': result
                            })
                            
                        except Exception as e:
                            import traceback
                            error_details = traceback.format_exc()
                            st.error(f"❌ Erreur lors de la recherche : {type(e).__name__}: {e}")
                            with st.expander("Détails de l'erreur (pour debug)"):
                                st.code(error_details)
                            print(f"ERROR in QA: {error_details}")  # Log to terminal
                
                elif ask_button:
                    st.warning("⚠️ Veuillez entrer une question")
                
                # Display QA history (most recent first)
                if st.session_state.qa_history:
                    st.markdown("---")
                    st.markdown("### Historique des questions")
                    
                    for idx, qa_item in enumerate(reversed(st.session_state.qa_history)):
                        result = qa_item['result']
                        question = qa_item['question']
                        
                        with st.container():
                            st.markdown(f"**❓ Question {len(st.session_state.qa_history) - idx}:** {question}")
                            
                            if result['has_answer']:
                                # Afficher la réponse
                                st.markdown('<div class="success-box">', unsafe_allow_html=True)
                                st.markdown(f"**✓ Réponse** (Confiance: {result['confidence']:.1%})")
                                st.markdown(f"**{result['answer']}**")
                                if result.get("evidence"):
                                    st.caption(f"Phrase source : {result['evidence']}")
                                st.markdown('</div>', unsafe_allow_html=True)
                                
                                # Afficher les passages sources
                                if result['retrieved_passages']:
                                    with st.expander(f"📚 {len(result['retrieved_passages'])} passages sources"):
                                        for i, passage in enumerate(result['retrieved_passages'], 1):
                                            st.markdown(f"**Passage {i}** (Pertinence: {passage['relevance_score']:.1%})")
                                            st.write(passage['text'])
                                            st.caption(f"Position : phrases {passage['sentence_range']}")
                                            if i < len(result['retrieved_passages']):
                                                st.markdown("---")
                                
                                # Réponses alternatives
                                if result.get('all_candidate_answers') and len(result['all_candidate_answers']) > 1:
                                    with st.expander("🔄 Autres réponses possibles"):
                                        for i, candidate in enumerate(result['all_candidate_answers'][1:], 2):
                                            st.markdown(
                                                f"{i}. {candidate['answer']} "
                                                f"(confiance: {candidate['confidence']:.1%})"
                                            )
                            
                            else:
                                # Pas de réponse
                                st.markdown('<div class="warning-box">', unsafe_allow_html=True)
                                if result.get("answer_type") == "yes_no":
                                    st.markdown("**ℹ️ Question fermée (oui/non)**")
                                    st.markdown(
                                        "Ce système extrait des passages du document : "
                                        "il ne répond pas par oui ou non. "
                                        "Phrase la plus pertinente :"
                                    )  
                                    st.markdown(f"> {result['evidence']}")
                                else:
                                    st.markdown("**⚠️ Pas de réponse trouvée**")
                                    st.markdown(f"**Raison :** {result['reason']}")
                                st.markdown('</div>', unsafe_allow_html=True)
                                
                                # Afficher quand même les passages récupérés s'il y en a
                                if result['retrieved_passages']:
                                    with st.expander("📚 Passages potentiellement pertinents"):
                                        for i, passage in enumerate(result['retrieved_passages'][:2], 1):
                                            st.markdown(f"**Passage {i}**")
                                            st.write(passage['text'])
                            
                            st.markdown("---")
                
                # Exemples de questions
                with st.expander("💡 Exemples de questions"):
                    st.markdown("""
                    **Questions factuelles directes :**
                    - Qui est l'auteur ?
                    - Quelle est la date ?
                    - Quel est le sujet principal ?
                    - Combien de... ?
                    - Où se trouve... ?
                    
                    **Questions plus complexes :**
                    - Quels sont les objectifs ?
                    - Quelles sont les étapes ?
                    - Comment fonctionne... ?
                    """)
        
        # ===== TAB 3: Comparaison =====
        with tab3:
            st.markdown('<div class="section-header">Comparaison des Méthodes</div>', unsafe_allow_html=True)
            
            st.markdown("""
            <div class="info-box">
            Comparez les résultats des différentes méthodes de résumé côte à côte.
            </div>
            """, unsafe_allow_html=True)
            
            num_sentences_comp = st.slider(
                "Nombre de phrases (extractifs)",
                min_value=1,
                max_value=min(5, doc_data['num_sentences']),
                value=3,
                key="comparison_slider"
            )
            
            if st.button("Comparer toutes les méthodes", type="primary", key="compare_methods_btn"):
                
                methods = ["TextRank", "Lead-3", "TF-IDF", "BARThez"]
                results = {}
                
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                # Note pour BARThez
                st.info("""
ℹ️ Note: BARThez (abstractif) peut prendre quelques secondes à quelques minutes selon la longueur du document.
Les méthodes extractives seront générées en premier.
                """)
                
                for i, method in enumerate(methods):
                    status_text.text(f"Génération avec {method}...")
                    
                    try:
                        n_sent = None if method == "BARThez" else num_sentences_comp
                        summary, duration = generate_summary(doc_data, method, n_sent)
                        results[method] = {
                            'summary': summary,
                            'duration': duration,
                            'words': len(summary.split())
                        }
                    except Exception as e:
                        results[method] = {
                            'summary': f"Erreur: {e}",
                            'duration': 0,
                            'words': 0
                        }
                    
                    progress_bar.progress((i + 1) / len(methods))
                
                status_text.text("Comparaison terminée")
                progress_bar.empty()
                
                # Stocker les résultats dans session_state
                st.session_state.comparison_results = results
                st.session_state.comparison_num_sentences = num_sentences_comp
            
            # Afficher les résultats s'ils existent
            if 'comparison_results' in st.session_state and st.session_state.comparison_results:
                results = st.session_state.comparison_results
                
                # Afficher les résultats en colonnes
                st.markdown("### Résultats")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("#### TextRank (Extractif) [RAPIDE]")
                    st.info(f"Temps: {results['TextRank']['duration']:.2f}s | {results['TextRank']['words']} mots")
                    st.write(results['TextRank']['summary'])
                    
                    st.markdown("#### Lead-3 (Extractif) [RAPIDE]")
                    st.info(f"Temps: {results['Lead-3']['duration']:.2f}s | {results['Lead-3']['words']} mots")
                    st.write(results['Lead-3']['summary'])
                
                with col2:
                    st.markdown("#### TF-IDF (Extractif) [RAPIDE]")
                    st.info(f"Temps: {results['TF-IDF']['duration']:.2f}s | {results['TF-IDF']['words']} mots")
                    st.write(results['TF-IDF']['summary'])
                    
                    st.markdown("#### BARThez (Abstractif)")
                    st.info(f"Temps: {results['BARThez']['duration']:.2f}s | {results['BARThez']['words']} mots")
                    st.write(results['BARThez']['summary'])
                
                # Tableau comparatif
                st.markdown("### Statistiques")
                
                import pandas as pd
                
                df = pd.DataFrame({
                    'Méthode': list(results.keys()),
                    'Temps (s)': [r['duration'] for r in results.values()],
                    'Mots': [r['words'] for r in results.values()],
                    'Type': ['Extractif', 'Extractif', 'Extractif', 'Abstractif']
                })
                
                st.dataframe(df, use_container_width=True, hide_index=True)
    
    else:
        # Message d'accueil si aucun document
        st.markdown("""
        <div class="info-box">
        <h3>Bienvenue sur SmartSum !</h3>
        <p>Pour commencer :</p>
        <ol>
            <li>Uploadez un document PDF ou TXT dans la barre latérale</li>
            <li>Générez des résumés avec différentes méthodes</li>
            <li>Posez des questions sur le contenu du document</li>
            <li>Comparez les résultats des différentes approches</li>
        </ol>
        </div>
        """, unsafe_allow_html=True)
        
        # Fonctionnalités
        st.markdown("### Fonctionnalités")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            **Résumés Extractifs [RAPIDE]**
            - TextRank (recommandé)
            - Lead-3
            - TF-IDF
            - **Instantanés sur CPU**
            """)
        
        with col2:
            st.markdown("""
            **Résumé Abstractif [LENT]**
            - mT5 (reformulation)
            - Documents longs supportés
            - **LENT sur CPU (minutes)**
            """)
        
        with col3:
            st.markdown("""
            **Question Answering**
            - RAG avec CamemBERT
            - Passages sources
            - Détection d'incertitude
            """)
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #666; font-size: 0.9rem;'>"
        "SmartSum - Projet NLP 2026 | 3ème année Licence"
        "</div>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
