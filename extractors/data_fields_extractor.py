import re
from typing import List, Set

class DataFieldsExtractor:
    
    DATA_FIELD_PATTERNS = {
        'personal_data': r'\b(personal\s+data|personal\s+information|PII)\b',
        'sensitive_data': r'\b(sensitive\s+(data|information)|special\s+categories)\b',
        'identifiers': r'\b(identifier|identification|ID\s+number)\b',
        'biometric': r'\b(biometric|fingerprint|facial\s+recognition)\b',
        'financial': r'\b(financial\s+(data|information)|payment\s+data|credit\s+card)\b',
        'health': r'\b(health\s+(data|information)|medical\s+records|PHI)\b',
        'location': r'\b(location\s+data|geolocation|GPS\s+data)\b',
        'contact': r'\b(email|phone\s+number|address|contact\s+information)\b',
        'demographic': r'\b(age|gender|race|ethnicity|nationality)\b',
        'behavioral': r'\b(browsing\s+history|behavioral\s+data|usage\s+data)\b',
        'credentials': r'\b(password|username|login\s+credentials|authentication)\b'
    }
    
    def extract(self, text: str) -> List[str]:
        data_fields: Set[str] = set()
        text_lower = text.lower()
        
        for field_name, pattern in self.DATA_FIELD_PATTERNS.items():
            if re.search(pattern, text_lower):
                data_fields.add(field_name.replace('_', ' '))
        
        if 'data subject' in text_lower:
            data_fields.add('data subject information')
        
        if 'records' in text_lower:
            data_fields.add('records')
        
        return sorted(list(data_fields)) if data_fields else ["personal data"]
