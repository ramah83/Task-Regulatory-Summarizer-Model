from extractors.requirements_extractor import RequirementsExtractor
from extractors.deadlines_extractor import DeadlinesExtractor
from extractors.responsibilities_extractor import ResponsibilitiesExtractor
from extractors.penalties_extractor import PenaltiesExtractor
from extractors.data_fields_extractor import DataFieldsExtractor
from pipelines.summarizer import Summarizer
from models.schemas import RegulationOutput

class ExtractionPipeline:
    
    def __init__(self):
        self.summarizer = Summarizer()
        self.requirements_extractor = RequirementsExtractor()
        self.deadlines_extractor = DeadlinesExtractor()
        self.responsibilities_extractor = ResponsibilitiesExtractor()
        self.penalties_extractor = PenaltiesExtractor()
        self.data_fields_extractor = DataFieldsExtractor()
    
    def process(self, text: str, regulation_name: str = None) -> RegulationOutput:
        
        if not regulation_name:
            regulation_name = self._detect_regulation_name(text)
        
        summary = self.summarizer.summarize(text)
        requirements = self.requirements_extractor.extract(text)
        deadlines = self.deadlines_extractor.extract(text)
        responsibilities = self.responsibilities_extractor.extract(text)
        penalties = self.penalties_extractor.extract(text)
        data_fields = self.data_fields_extractor.extract(text)
        
        return RegulationOutput(
            regulation=regulation_name,
            summary=summary,
            requirements=requirements,
            deadlines=deadlines,
            responsibilities=responsibilities,
            penalties=penalties,
            data_fields=data_fields
        )
    
    def _detect_regulation_name(self, text: str) -> str:
        first_line = text.strip().split('\n')[0]
        if len(first_line) < 200:
            return first_line.strip()
        return "Regulation Document"
