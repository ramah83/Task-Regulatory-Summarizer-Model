from transformers import pipeline
from config import MODEL_NAME

class ModelLoader:
    _instance = None
    _summarizer = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ModelLoader, cls).__new__(cls)
        return cls._instance
    
    def load_model(self):
        if self._summarizer is None:
            self._summarizer = pipeline("summarization", model=MODEL_NAME)
        return self._summarizer
    
    def get_summarizer(self):
        if self._summarizer is None:
            self.load_model()
        return self._summarizer
