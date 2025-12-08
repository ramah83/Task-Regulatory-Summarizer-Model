import re
from typing import List

class ResponsibilitiesExtractor:
    
    ROLE_PATTERNS = [
        r'\b(controller|processor|data\s+protection\s+officer|DPO)\b',
        r'\b(organization|company|entity|business)\b',
        r'\b(responsible\s+for|accountable\s+for|in\s+charge\s+of)\b',
        r'\b(duty|obligation|responsibility)\b',
        r'\b(management|board|executive|officer)\b'
    ]
    
    def extract(self, text: str) -> List[str]:
        responsibilities = []
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or len(line) < 20:
                continue
            
            if self._contains_responsibility(line):
                if len(responsibilities) < 15:
                    responsibilities.append(line)
        
        return responsibilities if responsibilities else ["No specific responsibilities identified"]
    
    def _contains_responsibility(self, line: str) -> bool:
        line_lower = line.lower()
        for pattern in self.ROLE_PATTERNS:
            if re.search(pattern, line_lower):
                return True
        return False
