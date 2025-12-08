import re

class PenaltiesExtractor:
    
    PENALTY_PATTERNS = [
        r'\b(penalty|penalties|fine|fines|sanction|sanctions)\b',
        r'\b(punishment|consequence|enforcement\s+action)\b',
        r'\b(violation|breach|non-compliance|infringement)\b',
        r'\b(administrative\s+fine|monetary\s+penalty)\b',
        r'\b(up\s+to\s+.*?(million|billion|EUR|USD|\$|€))\b',
        r'\b(\d+%\s+of\s+(annual\s+)?turnover)\b'
    ]
    
    SEVERITY_KEYWORDS = {
        'high': ['criminal', 'imprisonment', 'severe', 'maximum', 'up to'],
        'medium': ['administrative', 'fine', 'monetary'],
        'low': ['warning', 'notice', 'corrective']
    }
    
    def extract(self, text: str) -> str:
        lines = text.split('\n')
        penalty_info = []
        
        for line in lines:
            line = line.strip()
            if self._contains_penalty(line):
                penalty_info.append(line)
        
        if penalty_info:
            severity = self._assess_severity(text)
            return f"{severity} - {' '.join(penalty_info[:3])}"
        
        if self._infer_penalty_risk(text):
            return "Penalties not explicitly stated but violations may result in regulatory enforcement action"
        
        return "Not specified in provided text"
    
    def _contains_penalty(self, line: str) -> bool:
        line_lower = line.lower()
        for pattern in self.PENALTY_PATTERNS:
            if re.search(pattern, line_lower):
                return True
        return False
    
    def _assess_severity(self, text: str) -> str:
        text_lower = text.lower()
        
        for severity, keywords in self.SEVERITY_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text_lower:
                    return severity.upper()
        
        return "MEDIUM"
    
    def _infer_penalty_risk(self, text: str) -> bool:
        risk_indicators = ['violation', 'breach', 'non-compliance', 'failure to', 'must', 'shall']
        text_lower = text.lower()
        return any(indicator in text_lower for indicator in risk_indicators)
