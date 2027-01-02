"""Teste l'application complète, avec un faux CamemBERT pour aller vite."""

from types import SimpleNamespace

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

import src.abstractive
import src.qa
import src.ratings

CAT = "Le chat de Marie dort sur le canapé rouge. Il mange des croquettes."
BEES = "Les abeilles vivent dans une ruche. Elles fabriquent du miel. La reine pond des œufs."


@pytest.fixture(autouse=True)
def fast_reader(monkeypatch):
    def read(question, context, max_answer_len):
        return {"answer": context.split(".")[0], "score": 0.9, "start": 0, "end": 5}
    monkeypatch.setattr(src.qa, "load_reader", lambda: read)


@pytest.fixture(autouse=True)
def ratings_file(monkeypatch, tmp_path):
    """Les avis des tests vont dans un fichier temporaire, pas dans results/."""
    monkeypatch.setattr(src.ratings, "RATINGS_FILE", tmp_path / "avis.csv")


@pytest.fixture
def upload(monkeypatch):
    """Simule la zone d'import : upload(nom, texte) choisit le fichier."""
    current = {"file": None}
    monkeypatch.setattr(st, "file_uploader", lambda *args, **kwargs: current["file"])

    def choose(name, text, encoding="utf-8"):
        data = text.encode(encoding)
        current["file"] = SimpleNamespace(name=name, getvalue=lambda: data)
    return choose


def start():
    return AppTest.from_file("app/smartsum_app.py", default_timeout=60)


def click(app, label):
    next(b for b in app.button if label in b.label).click()
    return app.run()


def go_to(app, page):
    menu = next(r for r in app.radio if "faire" in r.label)
    menu.set_value(next(o for o in menu.options if page in o))
    return app.run()


def test_example_summary_and_new_document():
    app = click(start().run(), "exemple")
    assert not app.exception
    assert app.session_state["document_name"] == "abeilles.pdf"

    click(app, "Générer le résumé")
    assert "abeilles" in app.session_state["summary"]["text"]

    click(app, "Nouveau document")
    assert "document" not in app.session_state
    assert "summary" not in app.session_state


def test_same_name_but_new_content_is_reloaded(upload):
    upload("cours.txt", CAT)
    app = start().run()
    upload("cours.txt", BEES)
    app.run()
    assert "ruche" in app.session_state["document"]["text"]


def test_user_rates_a_summary():
    app = click(click(start().run(), "exemple"), "Générer le résumé")
    click(app, "Envoyer")
    assert app.error  # aucune note donnée
    assert src.ratings.average_ratings() == []

    for name, note in {"Fidélité": 5, "Couverture": 2, "Lisibilité": 4}.items():
        next(r for r in app.radio if name in r.label).set_value(note)
    click(app, "Envoyer")
    assert not app.exception
    assert "Merci" in app.main.success[0].value
    assert src.ratings.average_ratings() == [{
        "méthode": "TextRank (extractif)", "nombre d'avis": 1,
        "fidélité": "5.0", "couverture": "2.0", "lisibilité": "4.0",
    }]

    click(app, "Générer le résumé")  # un nouveau résumé peut être noté à son tour
    assert all(r.value is None for r in app.radio if "Fidélité" in r.label)


def test_each_compared_summary_can_be_rated(monkeypatch):
    monkeypatch.setattr(src.abstractive, "barthez", lambda sentences, n: "Résumé BARThez.")
    app = go_to(click(start().run(), "exemple"), "Comparer")
    click(app, "Comparer les 4")
    assert not app.exception
    assert len([b for b in app.button if "Envoyer" in b.label]) == 4


def test_example_replaces_the_uploaded_file(upload):
    upload("cours.txt", CAT)
    app = click(start().run(), "exemple")
    assert app.session_state["document_name"] == "abeilles.pdf"


def test_windows_file_and_empty_file(upload):
    upload("ansi.txt", CAT, "cp1252")
    assert "canapé" in start().run().session_state["document"]["text"]

    upload("vide.txt", "")
    app = start().run()
    assert app.error and not app.exception


def test_chat_keeps_history():
    app = go_to(click(start().run(), "exemple"), "questions")
    app.chat_input[0].set_value("Qui pond des œufs ?").run()
    app.chat_input[0].set_value("Quelle est la capitale de la France ?").run()
    assert not app.exception
    assert [result["status"] for _, result in app.session_state["chat"]] == ["found", "absent"]


def test_two_users_do_not_share_their_document(upload):
    upload("chat.txt", CAT)
    first = go_to(start().run(), "questions")
    upload("abeilles.txt", BEES)
    go_to(start().run(), "questions")

    upload("chat.txt", CAT)
    first.chat_input[0].set_value("Où dort le chat de Marie ?").run()
    assert "canapé" in first.session_state["chat"][0][1]["source"]
