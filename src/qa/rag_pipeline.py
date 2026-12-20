"""
Pipeline RAG complet pour le Question Answering.

Combine retrieval (récupération de passages) et QA (extraction de réponse).
"""

from typing import Dict, List, Optional
from pathlib import Path

from src.preprocessing.pipeline import preprocess_document
from src.qa.retriever import DocumentRetriever
from src.qa.qa_model import QuestionAnswerer


class RAGPipeline:
    """
    Pipeline RAG complet : indexation, retrieval et QA.
    """
    
    def __init__(
        self,
        chunk_size: int = 3,
        overlap: int = 1,
        top_k_retrieval: int = 3,
        qa_model_name: str = "etalab-ia/camembert-base-squadFR-fquad-piaf",
        confidence_threshold: float = 0.1
    ):
        """
        Args:
            chunk_size: Nombre de phrases par chunk
            overlap: Chevauchement entre chunks
            top_k_retrieval: Nombre de chunks à récupérer
            qa_model_name: Modèle de QA à utiliser
            confidence_threshold: Seuil de confiance minimum
        """
        self.retriever = DocumentRetriever(
            chunk_size=chunk_size,
            overlap=overlap
        )
        
        self.qa_model = QuestionAnswerer(
            model_name=qa_model_name,
            confidence_threshold=confidence_threshold
        )
        
        self.top_k_retrieval = top_k_retrieval
        self.document_text = None
        self.document_sentences = None
        self.document_indexed = False
    
    def index_document(self, file_path: str):
        """
        Indexe un document pour le QA.
        
        Args:
            file_path: Chemin vers le fichier PDF ou TXT
        """
        # Prétraiter le document
        processed = preprocess_document(file_path)
        
        self.document_text = processed["text"]
        self.document_sentences = processed["sentences"]
        
        # Indexer pour le retrieval
        self.retriever.index_document(self.document_sentences)
        
        self.document_indexed = True
    
    def answer_question(
        self,
        question: str,
        return_context: bool = True,
        min_retrieval_score: float = 0.0
    ) -> Dict:
        """
        Répond à une question sur le document indexé.
        
        Args:
            question: Question en français
            return_context: Inclure les passages sources dans le résultat
            min_retrieval_score: Score minimum pour le retrieval
            
        Returns:
            Dictionnaire avec réponse, confiance, et passages sources
        """
        if not self.document_indexed:
            raise ValueError(
                "Aucun document indexé. Appelez index_document() d'abord."
            )
        
        # 1. Retrieval - Récupérer les passages pertinents
        retrieved_chunks = self.retriever.retrieve(
            question=question,
            top_k=self.top_k_retrieval,
            min_score=min_retrieval_score
        )
        
        if not retrieved_chunks:
            return {
                "question": question,
                "answer": None,
                "confidence": 0.0,
                "has_answer": False,
                "reason": "Aucun passage pertinent trouvé dans le document.",
                "retrieved_passages": []
            }
        
        # 2. QA - Extraire la réponse depuis les passages
        contexts = [chunk["text"] for chunk in retrieved_chunks]
        
        answers = self.qa_model.answer_from_multiple_contexts(
            question=question,
            contexts=contexts,
            aggregate=True
        )
        
        # 3. Construire la réponse
        if not answers:
            return {
                "question": question,
                "answer": None,
                "confidence": 0.0,
                "has_answer": False,
                "reason": "Pas de réponse trouvée dans les passages pertinents.",
                "retrieved_passages": self._format_passages(retrieved_chunks) if return_context else []
            }
        
        # Prendre la meilleure réponse
        best_answer = answers[0]
        
        # Déterminer si la confiance est suffisante
        has_sufficient_confidence = self.qa_model.has_sufficient_confidence([best_answer])
        
        result = {
            "question": question,
            "answer": best_answer["answer"],
            "confidence": best_answer["score"],
            "has_answer": has_sufficient_confidence,
            "reason": None if has_sufficient_confidence else "Confiance insuffisante.",
            "retrieved_passages": self._format_passages(retrieved_chunks) if return_context else [],
            "all_candidate_answers": [
                {"answer": a["answer"], "confidence": a["score"]}
                for a in answers[:3]
            ] if len(answers) > 1 else []
        }
        
        return result
    
    def _format_passages(self, chunks: List[Dict]) -> List[Dict]:
        """
        Formate les passages pour le retour.
        
        Args:
            chunks: Chunks récupérés
            
        Returns:
            Liste formatée pour affichage
        """
        formatted = []
        
        for chunk in chunks:
            formatted.append({
                "text": chunk["text"],
                "relevance_score": chunk["score"],
                "sentence_range": f"{chunk['start_sentence']}-{chunk['end_sentence']}",
                "num_sentences": chunk["num_sentences"]
            })
        
        return formatted
    
    def batch_answer(self, questions: List[str]) -> List[Dict]:
        """
        Répond à plusieurs questions.
        
        Args:
            questions: Liste de questions
            
        Returns:
            Liste de réponses
        """
        if not self.document_indexed:
            raise ValueError(
                "Aucun document indexé. Appelez index_document() d'abord."
            )
        
        return [self.answer_question(q) for q in questions]
    
    def get_document_stats(self) -> Dict:
        """
        Retourne des statistiques sur le document indexé.
        
        Returns:
            Statistiques du document
        """
        if not self.document_indexed:
            return {}
        
        return {
            "num_sentences": len(self.document_sentences),
            "num_characters": len(self.document_text),
            "retriever_metadata": self.retriever.chunk_metadata,
            "model_name": self.qa_model.model_name
        }
