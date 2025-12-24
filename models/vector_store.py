import json
import os
from typing import List, Dict, Tuple
from models.embeddings import EmbeddingsModel
import pickle
import math

class VectorStore:
    
    def __init__(self, dimension: int = 1000):
        self.dimension = dimension
        self.embeddings = []
        self.documents = []
        self.embeddings_model = EmbeddingsModel()
        self.vector_store_path = "data/vector_store"
        os.makedirs(self.vector_store_path, exist_ok=True)
    
    def add_documents(self, documents: List[Dict[str, str]]):
        texts = [doc['content'] for doc in documents]
        

        self.embeddings_model.fit_on_documents(texts)
        

        embeddings = self.embeddings_model.encode_texts(texts)
        
        self.embeddings.extend(embeddings)
        self.documents.extend(documents)
        
        print(f"Added {len(documents)} documents to vector store")
    
    def cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        if len(vec1) != len(vec2):
            return 0.0
        
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = math.sqrt(sum(a * a for a in vec1))
        norm2 = math.sqrt(sum(a * a for a in vec2))
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def search(self, query: str, k: int = 5) -> List[Dict]:
        if not self.embeddings:
            return []
        
        try:
            query_embedding = self.embeddings_model.encode_single(query)
            

            if all(x == 0.0 for x in query_embedding):
                return self._keyword_search(query, k)
            
            similarities = []
            for i, doc_embedding in enumerate(self.embeddings):
                similarity = self.cosine_similarity(query_embedding, doc_embedding)
                similarities.append((similarity, i))
            
            similarities.sort(reverse=True, key=lambda x: x[0])
            
            results = []
            for i, (score, idx) in enumerate(similarities[:k]):
                if idx < len(self.documents):
                    result = self.documents[idx].copy()

                    if score < 0.1:
                        score = self._calculate_keyword_score(query, result['content'])
                    result['score'] = max(float(score), 0.1) 
                    result['rank'] = i + 1
                    results.append(result)
            
            return results
        
        except Exception as e:
            print(f"Search error: {e}")
            return self._keyword_search(query, k)
    
    def _keyword_search(self, query: str, k: int = 5) -> List[Dict]:
        """Enhanced keyword-based search with better scoring"""
        query_words = query.lower().split()
        results = []
        

        for i, doc in enumerate(self.documents):
            content_lower = doc['content'].lower()
            title_lower = doc.get('title', '').lower()
            article_lower = doc.get('article', '').lower()
            
            score = 0.0
            

            for word in query_words:
                content_matches = content_lower.count(word)
                title_matches = title_lower.count(word)
                article_matches = article_lower.count(word)
                

                score += content_matches * 0.1
                score += title_matches * 0.5
                score += article_matches * 0.3
            

            query_phrase = ' '.join(query_words)
            if query_phrase in content_lower:
                score += 2.0
            if query_phrase in title_lower:
                score += 3.0
            

            doc_length = len(content_lower.split())
            if doc_length > 0:
                score = score / math.sqrt(doc_length)
            
            if score > 0:
                result = doc.copy()
                result['score'] = min(score, 0.95)  
                result['rank'] = i + 1
                results.append(result)
        
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:k]
    
    def _calculate_keyword_score(self, query: str, content: str) -> float:
        """Enhanced keyword matching score"""
        query_words = query.lower().split()
        content_lower = content.lower()
        
        matches = 0
        partial_matches = 0
        
        for word in query_words:
            if word in content_lower:
                matches += 1
            else:

                for content_word in content_lower.split():
                    if word in content_word or content_word in word:
                        partial_matches += 0.5
                        break
        
        total_score = (matches + partial_matches) / len(query_words) if query_words else 0.0
        return min(total_score, 0.9)  
    
    def load(self):
        embeddings_path = os.path.join(self.vector_store_path, "embeddings.pkl")
        docs_path = os.path.join(self.vector_store_path, "documents.json")
        vectorizer_path = os.path.join(self.vector_store_path, "vectorizer.pkl")
        
        if os.path.exists(embeddings_path) and os.path.exists(docs_path):
            with open(embeddings_path, 'rb') as f:
                self.embeddings = pickle.load(f)
            
            with open(docs_path, 'r', encoding='utf-8') as f:
                self.documents = json.load(f)
            

            if os.path.exists(vectorizer_path):
                with open(vectorizer_path, 'rb') as f:
                    self.embeddings_model.vectorizer = pickle.load(f)
                    self.embeddings_model.is_fitted = True
            
            print(f"Vector store loaded from {self.vector_store_path}")
            return True
        return False
    
    def save(self):
        embeddings_path = os.path.join(self.vector_store_path, "embeddings.pkl")
        docs_path = os.path.join(self.vector_store_path, "documents.json")
        vectorizer_path = os.path.join(self.vector_store_path, "vectorizer.pkl")
        
        with open(embeddings_path, 'wb') as f:
            pickle.dump(self.embeddings, f)
        
        with open(docs_path, 'w', encoding='utf-8') as f:
            json.dump(self.documents, f, indent=2, ensure_ascii=False)
        

        if self.embeddings_model.is_fitted:
            with open(vectorizer_path, 'wb') as f:
                pickle.dump(self.embeddings_model.vectorizer, f)
        
        print(f"Vector store saved to {self.vector_store_path}")