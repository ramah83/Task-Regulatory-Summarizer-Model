import re
from typing import List
from sklearn.feature_extraction.text import TfidfVectorizer

class EmbeddingsModel:
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=1000, 
            stop_words='english',
            ngram_range=(1, 2), 
            min_df=1, 
            max_df=0.95,  
            lowercase=True,
            strip_accents='ascii'
        )
        self.is_fitted = False
        self.all_documents = []
        print("Enhanced TF-IDF embeddings model initialized")
    
    def preprocess_text(self, text: str) -> str:
        """Enhanced text preprocessing"""

        text = re.sub(r'\s+', ' ', text)
        

        text = re.sub(r'\b(shall|must|should|may|will)\b', 'requirement', text, flags=re.IGNORECASE)
        text = re.sub(r'\b(data subject|individual|person)\b', 'data_subject', text, flags=re.IGNORECASE)
        text = re.sub(r'\b(controller|fiduciary|processor)\b', 'data_controller', text, flags=re.IGNORECASE)
        text = re.sub(r'\b(personal data|personal information)\b', 'personal_data', text, flags=re.IGNORECASE)
        text = re.sub(r'\b(processing|process)\b', 'data_processing', text, flags=re.IGNORECASE)
        
        return text.strip()
    
    def fit_on_documents(self, texts: List[str]):
        """Fit the vectorizer on all documents with preprocessing"""
        processed_texts = [self.preprocess_text(text) for text in texts]
        self.all_documents = processed_texts
        self.vectorizer.fit(processed_texts)
        self.is_fitted = True
        print(f"Fitted enhanced vectorizer on {len(texts)} documents")
    
    def encode_texts(self, texts: List[str]) -> List[List[float]]:
        if not self.is_fitted:
            self.fit_on_documents(texts)
        
        processed_texts = [self.preprocess_text(text) for text in texts]
        embeddings = self.vectorizer.transform(processed_texts)
        return embeddings.toarray().tolist()
    
    def encode_single(self, text: str) -> List[float]:
        if not self.is_fitted:
            print("Warning: Vectorizer not fitted, returning zero vector")
            return [0.0] * 1000
        
        processed_text = self.preprocess_text(text)
        embedding = self.vectorizer.transform([processed_text])
        return embedding.toarray()[0].tolist()