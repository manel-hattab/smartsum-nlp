
"""
Module de Question Answering extractif.
CamemBERT runs in a separate persistent Python process.
Includes evidence checks to reduce unsupported answers.
"""

from typing import Dict, List
from pathlib import Path
import subprocess
import sys
import json
import atexit
import re
import unicodedata


class QuestionAnswerer:

    def __init__(
        self,
        model_name: str = "etalab-ia/camembert-base-squadFR-fquad-piaf",
        confidence_threshold: float = 0.35
    ):
        self.model_name = model_name
        self.confidence_threshold = confidence_threshold
        self.pipeline = None
        self.model_loaded = False
        self.process = None
        self.logger = None

        atexit.register(self.close)

    @staticmethod
    def normalize(text: str) -> str:
        """Normalise un texte pour faciliter les comparaisons."""

        text = text.lower().strip()
        text = unicodedata.normalize("NFD", text)

        text = "".join(
            char for char in text
            if unicodedata.category(char) != "Mn"
        )

        return re.sub(r"\s+", " ", text)

    def load_model(self):
        """Démarre le processus isolé qui charge CamemBERT."""

        if self.model_loaded:
            return

        worker_path = Path(__file__).with_name("qa_worker.py")

        print("Starting isolated CamemBERT worker...", flush=True)

        self.process = subprocess.Popen(
            [
                sys.executable,
                "-u",
                str(worker_path),
                self.model_name
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            bufsize=1
        )

        try:
            line = self.process.stdout.readline()

            if not line:
                raise RuntimeError(
                    f"QA worker stopped unexpectedly. "
                    f"Exit code: {self.process.poll()}"
                )

            response = json.loads(line)

            if response.get("status") != "ready":
                raise RuntimeError(
                    response.get(
                        "message",
                        "QA worker failed to load model."
                    )
                )

            self.model_loaded = True

            print("CamemBERT worker ready.", flush=True)

        except Exception:
            self.close()
            raise

    def answer_question(
        self,
        question: str,
        context: str,
        top_k: int = 1
    ) -> List[Dict]:
        """Extrait des réponses depuis un passage."""

        if not context or not context.strip():
            return []

        if not self.model_loaded:
            self.load_model()

        max_context_chars = 1800

        if len(context) > max_context_chars:
            context = context[:max_context_chars]

        try:
            request = {
                "action": "answer",
                "question": question,
                "context": context,
                "top_k": top_k
            }

            self.process.stdin.write(
                json.dumps(request, ensure_ascii=False) + "\n"
            )

            self.process.stdin.flush()

            line = self.process.stdout.readline()

            if not line:
                raise RuntimeError(
                    "QA worker stopped unexpectedly."
                )

            response = json.loads(line)

            if response.get("status") != "ok":
                raise RuntimeError(
                    response.get("message", "QA error")
                )

            result = response["result"]

            if isinstance(result, dict):
                result = [result]

            answers = []

            print("\n--- DEBUG QA ---")
            print("Question :", question)

            for r in result:

                score = float(r["score"])
                answer_text = r["answer"]

                print(
                    "Réponse candidate :", answer_text,
                    "| Score :", round(score * 100, 2), "%"
                )

                if score >= self.confidence_threshold:

                    answers.append({
                        "answer": answer_text,
                        "score": score,
                        "start": r["start"],
                        "end": r["end"]
                    })

            print(
                "Candidats retenus :",
                len(answers)
            )
            print("--- FIN DEBUG QA ---\n")

            return answers

        except Exception as e:

            print(
                f"QA error: {type(e).__name__}: {e}",
                flush=True
            )

            return []

    def answer_from_multiple_contexts(
        self,
        question: str,
        contexts: List[str],
        aggregate: bool = True
    ) -> List[Dict]:
        """Extrait des réponses depuis plusieurs passages."""

        all_answers = []

        for idx, context in enumerate(contexts):

            answers = self.answer_question(
                question,
                context,
                top_k=1
            )

            for answer in answers:

                answer["context_id"] = idx
                answer["context"] = context
                answer["question"] = question

                all_answers.append(answer)

        if not all_answers:
            return []

        all_answers.sort(
            key=lambda x: x["score"],
            reverse=True
        )

        if not aggregate:
            return all_answers

        aggregated = []
        seen_answers = set()

        for answer in all_answers:

            answer_text = self.normalize(
                answer["answer"]
            )

            if answer_text not in seen_answers:

                seen_answers.add(answer_text)
                aggregated.append(answer)

        return aggregated

    def check_question_evidence(
        self,
        question: str,
        context: str
    ) -> bool:
        """
        Vérifie la présence d'indices adaptés au type de question.
        """

        q = self.normalize(question)
        c = self.normalize(context)

        # 1. Identité de l'ADEME
        if "ademe" in q and any(
            term in q for term in [
                "qui est",
                "qu est ce que",
                "que signifie",
                "que represente",
                "definition"
            ]
        ):

            identity_terms = [
                "agence de la transition ecologique",
                "etablissement public",
                "agence francaise"
            ]

            return any(
                term in c for term in identity_terms
            )

        # 2. Mission de l'ADEME
        if "mission" in q and "ademe" in q:

            mission_indicators = [
                "accelerer le passage",
                "societe plus sobre",
                "transition ecologique",
                "accompagne l ensemble des acteurs"
            ]

            return any(
                indicator in c
                for indicator in mission_indicators
            )

        # 3. Questions sur l'auteur
        if any(term in q for term in [
            "auteur",
            "autrice",
            "redacteur",
            "redactrice",
            "qui a ecrit",
            "qui a redige",
            "ecrit par",
            "redige par"
        ]):

            author_indicators = [
                "auteur",
                "autrice",
                "redige par",
                "ecrit par",
                "redaction",
                "document realise par",
                "publication realisee par"
            ]

            return any(
                term in c for term in author_indicators
            )

        # 4. Date ou lieu de naissance
        if any(term in q for term in [
            "date de naissance",
            "quand est ne",
            "quand est nee",
            "dans quelle ville est ne",
            "dans quelle ville est nee",
            "lieu de naissance"
        ]):

            return bool(
                re.search(
                    r"\b(ne|nee|naissance)\b",
                    c
                )
            )

        # 5. Questions sur la famille
        if any(term in q for term in [
            "freres et soeurs",
            "frere",
            "soeur",
            "famille",
            "enfants"
        ]):

            family_terms = [
                "frere",
                "soeur",
                "famille",
                "fils",
                "fille",
                "enfant",
                "parents",
                "epouse",
                "epoux"
            ]

            return any(
                term in c for term in family_terms
            )

        # 6. Coordonnées personnelles
        if any(term in q for term in [
            "telephone personnel",
            "numero personnel",
            "numero de telephone personnel"
        ]):

            personal_terms = [
                "telephone personnel",
                "numero personnel",
                "coordonnees personnelles"
            ]

            return any(
                term in c for term in personal_terms
            )

        # 7. Questions générales :
        # on conserve le contrôle de présence dans le contexte
        # effectué dans has_sufficient_confidence().
        return True

    def has_sufficient_confidence(
        self,
        answers: List[Dict]
    ) -> bool:
        """
        Vérifie si une réponse est suffisamment étayée
        par son passage source.
        """

        if not answers:
            return False

        for answer in answers:

            score = answer["score"]
            text = answer["answer"].strip()
            context = answer.get("context", "")
            question = answer.get("question", "")

            if score < self.confidence_threshold:
                continue

            normalized_answer = self.normalize(text)
            normalized_context = self.normalize(context)

            # La réponse doit exister dans le passage source
            if not normalized_answer:
                continue

            if normalized_answer not in normalized_context:
                continue

            # Vérifier les indices liés à la question
            if not self.check_question_evidence(
                question,
                context
            ):
                continue

            return True

        return False

    def close(self):
        """Arrête proprement le processus CamemBERT."""

        process = self.process

        if process is None:
            return

        self.process = None
        self.model_loaded = False

        try:

            if process.poll() is None:

                process.stdin.write(
                    json.dumps({"action": "shutdown"}) + "\n"
                )

                process.stdin.flush()
                process.wait(timeout=5)

        except Exception:

            try:
                process.terminate()
                process.wait(timeout=5)

            except Exception:
                process.kill()

        finally:

            for stream in (
                process.stdin,
                process.stdout
            ):

                if stream:
                    stream.close()
