from extractors.requirements_extractor import RequirementsExtractor
from extractors.deadlines_extractor import DeadlinesExtractor
from extractors.responsibilities_extractor import ResponsibilitiesExtractor
from extractors.penalties_extractor import PenaltiesExtractor
from extractors.data_fields_extractor import DataFieldsExtractor
from pipelines.summarizer import Summarizer
from models.schemas import RegulationOutput, ExtractedItem, SeverityLevel
import hashlib
from datetime import datetime

class ExtractionPipeline:
    
    def __init__(self):
        self.summarizer = Summarizer()
        self.requirements_extractor = RequirementsExtractor()
        self.deadlines_extractor = DeadlinesExtractor()
        self.responsibilities_extractor = ResponsibilitiesExtractor()
        self.penalties_extractor = PenaltiesExtractor()
        self.data_fields_extractor = DataFieldsExtractor()
    
    def process(self, text: str, regulation_name: str = None, country: str = None, 
                region: str = None, regulator: str = None, industry: str = None) -> RegulationOutput:
        
        if not regulation_name:
            regulation_name = self._detect_regulation_name(text)
        
        if not country:
            country = self._detect_country(text, regulation_name)
        if not region:
            region = self._detect_region(country)
        if not regulator:
            regulator = self._detect_regulator(text, regulation_name, country)
        if not industry:
            industry = "All"
        
        summary = self.summarizer.summarize(text)
        
        requirements = self.requirements_extractor.extract_with_metadata(text, regulation_name)
        deadlines = self.deadlines_extractor.extract_with_metadata(text, regulation_name)
        
        responsibilities_raw = self.responsibilities_extractor.extract(text)
        penalties_raw = self.penalties_extractor.extract(text)
        data_fields_raw = self.data_fields_extractor.extract(text)
        
        responsibilities = self._convert_to_extracted_items(responsibilities_raw, regulation_name, "RESP")
        penalties = self._convert_to_extracted_items([penalties_raw], regulation_name, "PENALTY")
        data_fields = self._convert_to_extracted_items(data_fields_raw, regulation_name, "DATA")
        
        total_items = len(requirements) + len(deadlines) + len(responsibilities) + len(penalties) + len(data_fields)
        
        return RegulationOutput(
            regulation=regulation_name,
            summary=summary,
            requirements=requirements,
            deadlines=deadlines,
            responsibilities=responsibilities,
            penalties=penalties,
            data_fields=data_fields,
            country=country,
            region=region,
            regulator=regulator,
            industry=industry,
            timestamp=datetime.now(),
            total_items=total_items
        )
    
    def _convert_to_extracted_items(self, items: list, regulation: str, category: str) -> list[ExtractedItem]:
        """Convert string items to ExtractedItem format with IDs and scores"""
        extracted_items = []
        
        for item in items:
            if isinstance(item, str):
                item_id = self._generate_id(regulation, category, item)
                confidence = self._estimate_confidence(item)
                severity = self._estimate_severity(item, category)
                
                extracted_items.append(ExtractedItem(
                    item_id=item_id,
                    text=item,
                    confidence_score=confidence,
                    severity=severity
                ))
        
        return extracted_items
    
    def _generate_id(self, regulation: str, category: str, text: str) -> str:
        hash_obj = hashlib.md5(text.encode())
        hash_hex = hash_obj.hexdigest()[:6].upper()
        return f"{regulation.replace(' ', '_')}_{category}_{hash_hex}"
    
    def _estimate_confidence(self, text: str) -> float:
        """Estimate confidence for items"""
        if "not specified" in text.lower() or "no specific" in text.lower():
            return 0.3
        elif any(word in text.lower() for word in ['shall', 'must', 'required']):
            return 0.8
        elif len(text) > 50:
            return 0.7
        else:
            return 0.6
    
    def _estimate_severity(self, text: str, category: str) -> SeverityLevel:
        """Estimate severity for items"""
        text_lower = text.lower()
        
        if category == "PENALTY":
            return SeverityLevel.CRITICAL
        elif any(word in text_lower for word in ['fine', 'penalty', 'violation', 'shall', 'must']):
            return SeverityLevel.HIGH
        elif any(word in text_lower for word in ['should', 'recommended', 'appropriate']):
            return SeverityLevel.MEDIUM
        else:
            return SeverityLevel.LOW
    
    def _detect_regulation_name(self, text: str) -> str:
        first_line = text.strip().split('\n')[0]
        if len(first_line) < 200:
            return first_line.strip()
        return "Regulation Document"
    
    def _detect_country(self, text: str, regulation_name: str) -> str:
        """Auto-detect country based on regulation content"""
        text_lower = text.lower()
        regulation_lower = regulation_name.lower()
        
        if 'gdpr' in regulation_lower or 'european' in text_lower:
            return "EU"
        elif 'dpdp' in regulation_lower or 'india' in text_lower:
            return "India"
        elif 'ccpa' in regulation_lower or 'california' in text_lower:
            return "USA"
        elif 'pipeda' in regulation_lower or 'canada' in text_lower:
            return "Canada"
        elif 'lgpd' in regulation_lower or 'brazil' in text_lower:
            return "Brazil"
        elif 'iso' in regulation_lower or 'soc' in regulation_lower:
            return "Global"
        else:
            return "Unknown"
    
    def _detect_region(self, country: str) -> str:
        """Map country to region"""
        region_map = {
            "EU": "Europe",
            "USA": "North America",
            "Canada": "North America",
            "India": "Asia",
            "Brazil": "South America",
            "Global": "Global",
            "Unknown": "Unknown"
        }
        return region_map.get(country, "Unknown")
    
    def _detect_regulator(self, text: str, regulation_name: str, country: str) -> str:
        """Auto-detect regulator based on regulation and country"""
        regulation_lower = regulation_name.lower()
        
        if 'gdpr' in regulation_lower:
            return "European Data Protection Board"
        elif 'dpdp' in regulation_lower:
            return "Data Protection Board of India"
        elif 'ccpa' in regulation_lower:
            return "California Privacy Protection Agency"
        elif 'pipeda' in regulation_lower:
            return "Office of the Privacy Commissioner of Canada"
        elif 'lgpd' in regulation_lower:
            return "National Data Protection Authority"
        elif 'iso' in regulation_lower:
            return "ISO"
        elif 'soc' in regulation_lower:
            return "AICPA"
        else:
            return f"Regulatory Authority ({country})"
