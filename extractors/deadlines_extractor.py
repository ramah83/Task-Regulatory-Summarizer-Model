import re
from typing import List
from models.schemas import ExtractedItem, SeverityLevel
import hashlib

class DeadlinesExtractor:
    
    TIME_PATTERNS = [
        r'\b(within\s+\d+\s+(days?|months?|years?|hours?|weeks?))\b',
        r'\b(immediately|promptly|without\s+delay|as\s+soon\s+as\s+possible)\b',
        r'\b(no\s+later\s+than|before|after|by)\b',
        r'\b(deadline|timeframe|time\s+limit|period\s+of)\b',
        r'\b(\d+\s+(days?|months?|years?|hours?|weeks?))\b'
    ]
    
    def extract(self, text: str) -> List[str]:
        deadlines = []
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or len(line) < 15:
                continue
            
            if self._contains_time_reference(line):
                if len(deadlines) < 10:
                    deadlines.append(line)
        
        return deadlines if deadlines else ["No specific deadlines mentioned"]
    
    def extract_with_metadata(self, text: str, regulation: str = "UNKNOWN") -> List[ExtractedItem]:
        """Enhanced extraction with IDs, confidence, and severity"""
        deadlines = []
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or len(line) < 15:
                continue
            
            if self._contains_time_reference(line):
                if len(deadlines) < 10:
                    item_id = self._generate_id(regulation, "DEADLINE", line)
                    confidence = self._calculate_confidence(line)
                    severity = self._determine_severity(line)
                    
                    deadlines.append(ExtractedItem(
                        item_id=item_id,
                        text=line,
                        confidence_score=confidence,
                        severity=severity
                    ))
        
        return deadlines if deadlines else [
            ExtractedItem(
                item_id=f"{regulation}_DEADLINE_001",
                text="No specific deadlines mentioned",
                confidence_score=0.1,
                severity=SeverityLevel.LOW
            )
        ]
    
    def _generate_id(self, regulation: str, category: str, text: str) -> str:
        hash_obj = hashlib.md5(text.encode())
        hash_hex = hash_obj.hexdigest()[:6].upper()
        return f"{regulation.replace(' ', '_')}_{category}_{hash_hex}"
    
    def _calculate_confidence(self, text: str) -> float:
        confidence = 0.4
        
        if re.search(r'\d+\s+(days?|hours?|months?)', text.lower()):
            confidence += 0.3
        
        urgency_words = ['immediately', 'without delay', 'promptly']
        for word in urgency_words:
            if word in text.lower():
                confidence += 0.2
        
        return min(confidence, 1.0)
    
    def _determine_severity(self, text: str) -> SeverityLevel:
        text_lower = text.lower()
        
        if any(word in text_lower for word in ['immediately', 'without delay', '72 hours']):
            return SeverityLevel.CRITICAL
        elif any(word in text_lower for word in ['days', 'weeks']):
            return SeverityLevel.HIGH
        elif any(word in text_lower for word in ['months', 'years']):
            return SeverityLevel.MEDIUM
        
        return SeverityLevel.MEDIUM
    
    def _contains_time_reference(self, line: str) -> bool:
        line_lower = line.lower()
        for pattern in self.TIME_PATTERNS:
            if re.search(pattern, line_lower):
                return True
        return False
