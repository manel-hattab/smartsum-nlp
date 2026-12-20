"""
Module de Question Answering extractif.
CamemBERT runs in a separate persistent Python process.
"""

from typing import Dict, List
from pathlib import Path
import subprocess
import sys
import json
import atexit


class QuestionAnswerer:

    def __init__(
        self,
        model_name: str = "etalab-ia/camembert-base-squadFR-fquad-piaf",
        confidence_threshold: float = 0.1
    ):
        self.model_name = model_name
        self.confidence_threshold = confidence_threshold
        self.pipeline = None
        self.model_loaded = False
        self.process = None
        self.logger = None
        atexit.register(self.close)

    def load_model(self):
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
                    response.get("message", "QA worker failed to load model.")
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
                raise RuntimeError("QA worker stopped unexpectedly.")

            response = json.loads(line)

            if response.get("status") != "ok":
                raise RuntimeError(response.get("message", "QA error"))

            result = response["result"]

            if isinstance(result, dict):
                result = [result]

            answers = []

            for r in result:
                if r["score"] >= self.confidence_threshold:
                    answers.append({
                        "answer": r["answer"],
                        "score": float(r["score"]),
                        "start": r["start"],
                        "end": r["end"]
                    })

            return answers

        except Exception as e:
            print(f"QA error: {type(e).__name__}: {e}", flush=True)
            return []

    def answer_from_multiple_contexts(
        self,
        question: str,
        contexts: List[str],
        aggregate: bool = True
    ) -> List[Dict]:

        all_answers = []

        for idx, context in enumerate(contexts):
            answers = self.answer_question(question, context, top_k=1)

            for answer in answers:
                answer["context_id"] = idx
                answer["context"] = context
                all_answers.append(answer)

        if not all_answers:
            return []

        all_answers.sort(key=lambda x: x["score"], reverse=True)

        if not aggregate:
            return all_answers

        aggregated = []
        seen_answers = set()

        for answer in all_answers:
            answer_text = answer["answer"].lower().strip()

            if answer_text not in seen_answers:
                seen_answers.add(answer_text)
                aggregated.append(answer)

        return aggregated

    def has_sufficient_confidence(self, answers: List[Dict]) -> bool:
        if not answers:
            return False

        return any(
            a["score"] >= self.confidence_threshold
            for a in answers
        )

    def close(self):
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
            for stream in (process.stdin, process.stdout):
                if stream:
                    stream.close()
