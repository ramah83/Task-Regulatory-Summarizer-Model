from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum

class SeverityLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class RegulationInput(BaseModel):
    text: str = Field(..., min_length=10)
    regulation_name: Optional[str] = None
    country: Optional[str] = None
    region: Optional[str] = None
    regulator: Optional[str] = None
    industry: Optional[str] = None

class ExtractedItem(BaseModel):
    item_id: str
    text: str
    confidence_score: float = Field(ge=0.0, le=1.0)
    severity: SeverityLevel

class RegulationOutput(BaseModel):
    regulation: str
    summary: str
    requirements: List[ExtractedItem]
    deadlines: List[ExtractedItem]
    responsibilities: List[ExtractedItem]
    penalties: List[ExtractedItem]
    data_fields: List[ExtractedItem]
    country: Optional[str] = None
    region: Optional[str] = None
    regulator: Optional[str] = None
    industry: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)
    total_items: int = 0

class QuestionInput(BaseModel):
    question: str = Field(..., min_length=5)
    country: Optional[str] = None
    regulation_type: Optional[str] = None

class SourceInfo(BaseModel):
    regulation: str
    article: str
    title: str
    score: float
    country: Optional[str] = None
    regulator: Optional[str] = None

class AnswerOutput(BaseModel):
    question: str
    answer: str
    sources: List[SourceInfo]
    confidence: float
    timestamp: datetime = Field(default_factory=datetime.now)

class PaginationParams(BaseModel):
    page: int = Field(default=1, ge=1)
    limit: int = Field(default=10, ge=1, le=100)
    
class FilterParams(BaseModel):
    country: Optional[str] = None
    regulation: Optional[str] = None
    severity: Optional[SeverityLevel] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    
class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
