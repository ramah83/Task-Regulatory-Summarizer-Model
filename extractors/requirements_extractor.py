import re
from typing import List
from models.schemas import ExtractedItem, SeverityLevel
import hashlib

class RequirementsExtractor:
    
    OBLIGATION_PATTERNS = [
        r'\b(shall|must|required to|obliged to|need to)\b',
        r'\b(ensure|maintain|implement|establish|provide)\b',
        r'\b(comply with|adhere to|follow|observe)\b'
    ]
    
    SEVERITY_KEYWORDS = {
        SeverityLevel.CRITICAL: ['fine', 'penalty', 'criminal', 'prosecution', 'violation', 'breach'],
        SeverityLevel.HIGH: ['shall', 'must', 'required', 'mandatory', 'obligation'],
        SeverityLevel.MEDIUM: ['should', 'recommended', 'appropriate', 'adequate'],
        SeverityLevel.LOW: ['may', 'can', 'optional', 'consider']
    }
    
    def extract(self, text: str, regulation: str = "UNKNOWN") -> List[str]:
        requirements = []
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or len(line) < 15:  
                continue
            
            if self._is_numbered_requirement(line) or self._contains_obligation(line) or self._contains_regulatory_language(line):
                if len(requirements) < 30: 
                    requirements.append(line)
        
        return requirements if requirements else ["No specific requirements identified"]
    
    def extract_with_metadata(self, text: str, regulation: str = "UNKNOWN") -> List[ExtractedItem]:
        """Enhanced extraction with IDs, confidence, and severity"""
        requirements = []
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or len(line) < 15: 
                continue
            
            if self._is_numbered_requirement(line) or self._contains_obligation(line) or self._contains_regulatory_language(line):
                if len(requirements) < 30: 
                    item_id = self._generate_id(regulation, "REQ", line)
                    confidence = self._calculate_confidence(line)
                    severity = self._determine_severity(line)
                    
                    requirements.append(ExtractedItem(
                        item_id=item_id,
                        text=line,
                        confidence_score=confidence,
                        severity=severity
                    ))
        
        return requirements if requirements else [
            ExtractedItem(
                item_id=f"{regulation}_REQ_001",
                text="No specific requirements identified",
                confidence_score=0.1,
                severity=SeverityLevel.LOW
            )
        ]
    
    def _generate_id(self, regulation: str, category: str, text: str) -> str:
        """Generate unique ID for extracted item"""
        hash_obj = hashlib.md5(text.encode())
        hash_hex = hash_obj.hexdigest()[:6].upper()
        return f"{regulation.replace(' ', '_')}_{category}_{hash_hex}"
    
    def _calculate_confidence(self, text: str) -> float:
        """Calculate confidence score based on text patterns"""
        confidence = 0.5 
        
        strong_words = ['shall', 'must', 'required']
        for word in strong_words:
            if word in text.lower():
                confidence += 0.2
        
        if re.search(r'^\d+[\.\)]\s+', text): 
            confidence += 0.1
        
        if len(text) > 100:
            confidence += 0.1
        
        return min(confidence, 1.0)
    
    def _determine_severity(self, text: str) -> SeverityLevel:
        """Determine severity based on keywords"""
        text_lower = text.lower()
        
        for severity, keywords in self.SEVERITY_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text_lower:
                    return severity
        
        return SeverityLevel.MEDIUM  
    
    def _is_numbered_requirement(self, line: str) -> bool:
        return bool(re.match(r'^\d+[\.\)]\s+', line))
    
    def _contains_obligation(self, line: str) -> bool:
        line_lower = line.lower()
        for pattern in self.OBLIGATION_PATTERNS:
            if re.search(pattern, line_lower):
                return True
        return False
    
    def _contains_regulatory_language(self, line: str) -> bool:
        """Check for additional regulatory language patterns"""
        regulatory_keywords = [
            'controller', 'processor', 'data subject', 'personal data',
            'processing', 'consent', 'lawful', 'legitimate', 'necessary',
            'appropriate', 'adequate', 'relevant', 'accurate', 'security',
            'protection', 'rights', 'freedoms', 'supervisory authority',
            'compliance', 'breach', 'notification', 'assessment', 'impact'
        ]
        
        line_lower = line.lower()
        keyword_count = sum(1 for keyword in regulatory_keywords if keyword in line_lower)
        
        return keyword_count >= 2
