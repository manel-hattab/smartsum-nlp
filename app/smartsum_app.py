"""
SmartSum : résumer un document français et lui poser des questions.
Lancement : streamlit run app/smartsum_app.py
"""

import hashlib
import sys
import time
import uuid
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

st.set_page_config(page_title="SmartSum", page_icon="📄", layout="wide")
st.title("📄 SmartSum")
st.write("Résumez un document français et posez-lui des questions.")

# Ces modules sont lourds : on affiche un message pendant le premier chargement
with st.spinner("Démarrage de SmartSum (jusqu'à une minute la première fois)..."):
    from src.abstractive import barthez
    from src.extractive import lead, textrank, tfidf
    from src.preprocessing import load_document
    from src.qa import DocumentQA, load_reader
    from src.ratings import CRITERIA, average_ratings, save_rating

EXAMPLE = ROOT / "data" / "corpus" / "abeilles.pdf"

METHODS = {
    "TextRank (extractif)": textrank,
    "TF-IDF (extractif)": tfidf,
    "Lead (baseline : premières phrases)": lead,
    "BARThez (abstractif)": barthez,
}
LENGTHS = {"Court": 3, "Moyen": 5, "Long": 8}  # nombre de phrases ou de parties


# ---------- Document ----------

def open_document(name: str, data: bytes):
    """Charge un document et oublie les résultats du précédent."""
    document_id = hashlib.md5(data).hexdigest()
    if st.session_state.get("document_id") == document_id:
        return
    close_document()
    with st.spinner("Lecture du document..."):
        st.session_state.document = load_document(name, data)
    st.session_state.document_name = name
    st.session_state.document_id = document_id
    st.session_state.chat = []


def close_document():
    for key in ("document", "document_id", "document_name", "summary", "comparison", "qa", "chat"):
        st.session_state.pop(key, None)


def new_document():
    """Ferme le document et vide la zone d'import (en changeant sa clé)."""
    close_document()
    st.session_state.upload_key = st.session_state.get("upload_key", 0) + 1


def sidebar():
    with st.sidebar:
        st.header("📁 Document")
        uploaded = st.file_uploader(
            "Importer un fichier PDF ou TXT en français",
            type=["pdf", "txt"],
            key=f"upload_{st.session_state.get('upload_key', 0)}",
        )
        # new_document vide d'abord la zone d'import, sinon le fichier importé resterait
        use_example = st.button("🐝 Essayer avec l'exemple", on_click=new_document, use_container_width=True)

        try:
            if use_example:
                open_document(EXAMPLE.name, EXAMPLE.read_bytes())
            elif uploaded is not None:
                open_document(uploaded.name, uploaded.getvalue())
        except Exception as error:
            st.error(f"Impossible de lire ce document. {error}")

        if "document" in st.session_state:
            document = st.session_state.document
            st.success(st.session_state.document_name)
            st.write(f"{len(document['text'].split())} mots, {len(document['sentences'])} phrases")
            st.button("Nouveau document", on_click=new_document, use_container_width=True)


# ---------- Résumés ----------

def summarize(method: str, n: int) -> dict:
    start = time.perf_counter()
    text = METHODS[method](st.session_state.document["sentences"], n)
    return {
        "id": uuid.uuid4().hex,  # numéro unique, pour que chaque résumé ait ses propres notes
        "method": method, "length": n, "text": text, "seconds": time.perf_counter() - start,
    }


def show_summary(summary: dict):
    st.markdown(f"**{summary['method']}**")
    st.info(summary["text"])
    st.caption(f"{len(summary['text'].split())} mots, {summary['seconds']:.1f} s")
    if "BARThez" in summary["method"]:
        st.warning("BARThez reformule le texte et peut se tromper : vérifiez les faits importants.")
    ask_rating(summary)


def ask_rating(summary: dict):
    """Demande à l'utilisateur de noter le résumé sur 5."""
    if summary.get("rated"):
        st.success("Merci, votre avis est enregistré !")
        return

    with st.form(f"avis_{summary['id']}"):
        st.markdown("**⭐ Ce résumé est-il bon ?** (1 = mauvais, 5 = excellent)")
        for name, question in CRITERIA.items():
            st.radio(f"{name.capitalize()} : {question}", [1, 2, 3, 4, 5], index=None,
                     horizontal=True, key=f"{name}_{summary['id']}")
        if st.form_submit_button("Envoyer mon avis", on_click=send_rating, args=(summary,)):
            st.error(summary.get("error"))


def send_rating(summary: dict):
    notes = {name: st.session_state[f"{name}_{summary['id']}"] for name in CRITERIA}
    if None in notes.values():
        summary["error"] = "Donnez une note aux trois questions."
        return
    try:
        save_rating(st.session_state.document_name, summary["method"], summary["length"], notes)
        summary["rated"] = True
    except PermissionError:
        summary["error"] = "Fermez le fichier avis_utilisateurs.csv dans Excel, puis réessayez."


def show_ratings():
    table = average_ratings()
    if table:
        st.subheader("Moyenne des avis")
        st.table(table)


def choose_length(key: str) -> int:
    return LENGTHS[st.radio("Longueur du résumé", list(LENGTHS), horizontal=True, key=key)]


def summary_page():
    method = st.selectbox("Méthode", list(METHODS))
    n = choose_length("summary_length")

    if st.button("Générer le résumé", type="primary"):
        with st.spinner("Résumé en cours..."):
            st.session_state.summary = summarize(method, n)

    if "summary" in st.session_state:
        show_summary(st.session_state.summary)


def comparison_page():
    n = choose_length("comparison_length")

    if st.button("Comparer les 4 méthodes", type="primary"):
        with st.spinner("Comparaison en cours..."):
            st.session_state.comparison = [summarize(method, n) for method in METHODS]

    if "comparison" in st.session_state:
        columns = st.columns(2)
        for i, summary in enumerate(st.session_state.comparison):
            with columns[i % 2]:
                show_summary(summary)
    show_ratings()


# ---------- Chat ----------

def show_answer(result: dict):
    if result["status"] == "found":
        st.markdown(f"**{result['answer']}**")
        st.caption(f"Phrase du document : « {result['source']} » (confiance {result['confidence']:.0%})")
    elif result["status"] == "yes_no":
        st.markdown("Je ne peux pas répondre par oui ou non, mais voici le passage le plus proche :")
        st.markdown(f"> {result['source']}")
    else:
        st.markdown("Je n'ai pas trouvé cette information dans le document.")

    if result["passages"]:
        with st.expander("Passages consultés"):
            for passage in result["passages"]:
                st.write(f"- {passage}")


def chat_page():
    if "qa" not in st.session_state:
        with st.spinner("Préparation du chat..."):
            load_reader()
            st.session_state.qa = DocumentQA(st.session_state.document["sentences"])

    with st.chat_message("assistant"):
        st.write("Posez-moi une question sur le document. Je réponds uniquement avec son contenu.")

    question = st.chat_input("Votre question")
    if question:
        st.session_state.chat.append((question, st.session_state.qa.ask(question)))

    for asked, result in st.session_state.chat:
        with st.chat_message("user"):
            st.write(asked)
        with st.chat_message("assistant"):
            show_answer(result)


# ---------- Page principale ----------

PAGES = {"📝 Résumer": summary_page, "⚖️ Comparer": comparison_page, "💬 Poser des questions": chat_page}


def main():
    sidebar()

    if "document" not in st.session_state:
        st.info("Importez un document dans la barre de gauche, ou essayez l'exemple sur les abeilles.")
        return

    page = st.radio("Que voulez-vous faire ?", list(PAGES), horizontal=True)
    st.divider()
    PAGES[page]()


main()
