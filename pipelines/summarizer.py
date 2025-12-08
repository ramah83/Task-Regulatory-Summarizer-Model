from models.model_loader import ModelLoader
from config import MAX_SUMMARY_LENGTH, MIN_SUMMARY_LENGTH, MAX_INPUT_LENGTH

class Summarizer:
    
    def __init__(self):
        self.model_loader = ModelLoader()
        self.summarizer = self.model_loader.get_summarizer()
    
    def summarize(self, text: str) -> str:
        try:
            text_to_summarize = text[:MAX_INPUT_LENGTH]
            
            result = self.summarizer(
                text_to_summarize,
                max_length=MAX_SUMMARY_LENGTH,
                min_length=MIN_SUMMARY_LENGTH,
                do_sample=False,
                truncation=True
            )
            
            return result[0]['summary_text']
        except Exception as e:
            return f"Summary generation failed: {str(e)}"
