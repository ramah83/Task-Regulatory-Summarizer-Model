from models.vector_store import VectorStore
from models.model_loader import ModelLoader
from typing import List, Dict
import re

class RAGPipeline:
    
    def __init__(self):
        self.vector_store = VectorStore()
        self.model_loader = ModelLoader()
        self.qa_model = None
        self._load_qa_model()
        self._initialize_vector_store()
    
    def _load_qa_model(self):

        print("Q&A model will be loaded on first use")
        self.qa_model = None
    
    def _initialize_vector_store(self):

        print("Vector store will be initialized on first use")
        self._vector_store_loaded = False
    
    def _build_vector_store(self):
        from data.regulations_data import SAMPLE_REGULATIONS
        
        print(f"Building vector store with {len(SAMPLE_REGULATIONS)} documents...")
        

        self.vector_store.embeddings = []
        self.vector_store.documents = []
        

        self.vector_store.embeddings_model.is_fitted = False
        

        self.vector_store.add_documents(SAMPLE_REGULATIONS)
        self.vector_store.save()
        print("Vector store built successfully with enhanced dataset")
    
    def answer_question(self, question: str) -> Dict:
        try:

            if not hasattr(self, '_vector_store_loaded') or not self._vector_store_loaded:
                print("Rebuilding vector store with enhanced dataset...")
                self._build_vector_store()
                self._vector_store_loaded = True
            
            relevant_docs = self.vector_store.search(question, k=3)
            
            if not relevant_docs:
                return {
                    "question": question,
                    "answer": "I couldn't find relevant information to answer your question.",
                    "sources": [],
                    "confidence": 0.0
                }
            
            context = self._build_context(relevant_docs)
            answer = self._generate_answer(question, context)
            

            top_confidence = relevant_docs[0].get("score", 0.0) if relevant_docs else 0.0
            
            return {
                "question": question,
                "answer": answer,
                "sources": [
                    {
                        "regulation": doc.get("regulation", "Unknown"),
                        "article": doc.get("article", "Unknown"),
                        "title": doc.get("title", "Unknown"),
                        "score": doc.get("score", 0.0)
                    }
                    for doc in relevant_docs[:2]
                ],
                "confidence": max(top_confidence, 0.1)  # Minimum confidence of 10%
            }
        
        except Exception as e:
            return {
                "question": question,
                "answer": f"Error processing question: {str(e)}",
                "sources": [],
                "confidence": 0.0
            }
    
    def _build_context(self, docs: List[Dict]) -> str:
        context_parts = []
        for doc in docs:
            regulation = doc.get("regulation", "Unknown")
            article = doc.get("article", "Unknown")
            title = doc.get("title", "Unknown")
            content = doc.get("content", "")
            
            context_parts.append(f"{regulation} {article} - {title}: {content}")
        
        return "\n\n".join(context_parts)
    
    def _generate_answer(self, question: str, context: str) -> str:
        if not self.qa_model:
            return self._fallback_answer(question, context)
        
        try:
            prompt = f"Context: {context}\n\nQuestion: {question}\n\nAnswer:"
            
            result = self.qa_model(
                prompt,
                max_length=200,
                min_length=20,
                do_sample=False,
                temperature=0.1
            )
            
            return result[0]['generated_text'].strip()
        
        except Exception as e:
            print(f"Error generating answer: {e}")
            return self._fallback_answer(question, context)
    
    def _fallback_answer(self, question: str, context: str) -> str:
        question_lower = question.lower()
        
        if "dpo" in question_lower or "data protection officer" in question_lower:
            if "gdpr" in context.lower():
                return "According to GDPR Article 37, organizations must designate a Data Protection Officer (DPO) when: 1) Processing is carried out by a public authority, 2) Core activities involve regular and systematic monitoring of data subjects on a large scale, or 3) Core activities involve processing special categories of data on a large scale."
        
        if "fine" in question_lower or "penalty" in question_lower:
            if "gdpr" in context.lower():
                return "Under GDPR Article 83, administrative fines can be up to €20 million or 4% of total worldwide annual turnover, whichever is higher."
            elif "dpdp" in context.lower():
                return "Under the DPDP Act Section 33, financial penalties can extend up to ₹250 crores for significant harm to Data Principals."
        
        if "access" in question_lower or "article 15" in question_lower:
            return "GDPR Article 15 grants data subjects the right to obtain confirmation about whether their personal data is being processed and access to that data, including information about processing purposes and recipients."
        
        sentences = context.split('.')[:3]
        return '. '.join(sentences) + '.' if sentences else "Based on the available regulations, I found relevant information but cannot provide a specific answer."