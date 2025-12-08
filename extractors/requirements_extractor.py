import re
from typing import List

class RequirementsExtractor:
    
    OBLIGATION_PATTERNS = [
        r'\b(shall|must|required to|obliged to|need to)\b',
        r'\b(ensure|maintain|implement|establish|provide)\b',
        r'\b(comply with|adhere to|follow|observe)\b'
    ]
    
    def extract(self, text: str) -> List[str]:
        requirements = []
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or len(line) < 20:
                continue
            
            if self._is_numbered_requirement(line):
                requirements.append(line)
            elif self._contains_obligation(line):
                if line not in requirements and len(requirements) < 20:
                    requirements.append(line)
        
        return requirements if requirements else ["No specific requirements identified"]
    
    def _is_numbered_requirement(self, line: str) -> bool:
        return bool(re.match(r'^\d+[\.\)]\s+', line))
    
    def _contains_obligation(self, line: str) -> bool:
        line_lower = line.lower()
        for pattern in self.OBLIGATION_PATTERNS:
            if re.search(pattern, line_lower):
                return True
        return False
