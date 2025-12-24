from pydantic import BaseModel, Field
from typing import List, Optional

class RegulationInput(BaseModel):
    text: str = Field(..., min_length=10)
    regulation_name: Optional[str] = None

class RegulationOutput(BaseModel):
    regulation: str
    summary: str
    requirements: List[str]
    deadlines: List[str]
    responsibilities: List[str]
    penalties: str
    data_fields: List[str]

class QuestionInput(BaseModel):
    question: str = Field(..., min_length=5)

class SourceInfo(BaseModel):
    regulation: str
    article: str
    title: str
    score: float

class AnswerOutput(BaseModel):
    question: str
    answer: str
    sources: List[SourceInfo]
    confidence: float
    
class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
