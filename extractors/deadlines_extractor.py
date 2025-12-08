import re
from typing import List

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
    
    def _contains_time_reference(self, line: str) -> bool:
        line_lower = line.lower()
        for pattern in self.TIME_PATTERNS:
            if re.search(pattern, line_lower):
                return True
        return False
