from fastapi import APIRouter, HTTPException, Query
from models.schemas import RegulationInput, RegulationOutput, ErrorResponse, QuestionInput, AnswerOutput, SeverityLevel
from pipelines.extraction_pipeline import ExtractionPipeline
from pipelines.rag_pipeline import RAGPipeline
from utils.validators import validate_text_input
from utils.error_handler import handle_extraction_error
import json
import os
from datetime import datetime
from typing import Optional

router = APIRouter()
pipeline = None
rag_pipeline = None

def initialize_pipeline():
    global pipeline
    if pipeline is None:
        pipeline = ExtractionPipeline()

def initialize_rag_pipeline():
    global rag_pipeline
    if rag_pipeline is None:
        rag_pipeline = RAGPipeline()

@router.post("/summarize", response_model=RegulationOutput)
async def summarize_regulation(input_data: RegulationInput):
    initialize_pipeline()
    
    is_valid, message = validate_text_input(input_data.text)
    if not is_valid:
        raise HTTPException(status_code=400, detail=message)
    
    try:
        result = pipeline.process(
            input_data.text, 
            input_data.regulation_name,
            input_data.country,
            input_data.region,
            input_data.regulator,
            input_data.industry
        )
        
        try:
            os.makedirs("results", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = os.path.join("results", f"regulation_{timestamp}.json")
            
            result_dict = result.model_dump() if hasattr(result, 'model_dump') else result.dict()
            
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(result_dict, f, indent=4, ensure_ascii=False, default=str)
            
            print(f"[SUCCESS] JSON saved: {output_file}")
        except Exception as save_error:
            print(f"[ERROR] Failed to save JSON: {save_error}")
        
        return result
    except Exception as e:
        handle_extraction_error(e)


@router.post("/extract", response_model=RegulationOutput)
async def extract_regulation(input_data: RegulationInput):
    initialize_pipeline()
    
    is_valid, message = validate_text_input(input_data.text)
    if not is_valid:
        raise HTTPException(status_code=400, detail=message)
    
    try:
        result = pipeline.process(
            input_data.text, 
            input_data.regulation_name,
            input_data.country,
            input_data.region,
            input_data.regulator,
            input_data.industry
        )
        
        try:
            os.makedirs("results", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = os.path.join("results", f"regulation_{timestamp}.json")
            
            result_dict = result.model_dump() if hasattr(result, 'model_dump') else result.dict()
            
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(result_dict, f, indent=4, ensure_ascii=False, default=str)
            
            print(f"[SUCCESS] JSON saved: {output_file}")
        except Exception as save_error:
            print(f"[ERROR] Failed to save JSON: {save_error}")
        
        return result
    except Exception as e:
        handle_extraction_error(e)

@router.get("/health")
async def health_check():
    return {
        "status": "healthy", 
        "extraction_model": "loaded" if pipeline else "not_loaded",
        "qa_model": "ready"
    }

@router.post("/ask", response_model=AnswerOutput)
async def ask_question(input_data: QuestionInput):
    initialize_rag_pipeline()
    
    if not input_data.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    
    try:
        result = rag_pipeline.answer_question(input_data.question)
        
        try:
            os.makedirs("results", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = os.path.join("results", f"qa_{timestamp}.json")
            
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(result, f, indent=4, ensure_ascii=False)
            
            print(f"[SUCCESS] Q&A saved: {output_file}")
        except Exception as save_error:
            print(f"[ERROR] Failed to save Q&A: {save_error}")
        
        return AnswerOutput(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")

@router.get("/results")
async def get_results(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    country: Optional[str] = Query(None),
    regulation: Optional[str] = Query(None),
    severity: Optional[SeverityLevel] = Query(None)
):
    """Get paginated and filtered results from previous extractions"""
    try:
        results_dir = "results"
        if not os.path.exists(results_dir):
            return {"results": [], "total": 0, "page": page, "limit": limit}
        
        files = [f for f in os.listdir(results_dir) if f.endswith('.json')]
        files.sort(reverse=True)  
        
        start_idx = (page - 1) * limit
        end_idx = start_idx + limit
        paginated_files = files[start_idx:end_idx]
        
        results = []
        for file in paginated_files:
            try:
                with open(os.path.join(results_dir, file), 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                    if country and data.get('country') != country:
                        continue
                    if regulation and regulation.lower() not in data.get('regulation', '').lower():
                        continue
                    
                    results.append({
                        "filename": file,
                        "timestamp": data.get('timestamp'),
                        "regulation": data.get('regulation'),
                        "country": data.get('country'),
                        "total_items": data.get('total_items', 0),
                        "summary": data.get('summary', '')[:200] + "..." if len(data.get('summary', '')) > 200 else data.get('summary', '')
                    })
            except Exception as e:
                print(f"Error reading {file}: {e}")
                continue
        
        return {
            "results": results,
            "total": len(files),
            "page": page,
            "limit": limit,
            "has_next": end_idx < len(files),
            "has_prev": page > 1
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving results: {str(e)}")

@router.get("/results/{filename}")
async def get_result_detail(filename: str):
    """Get detailed result by filename"""
    try:
        file_path = os.path.join("results", filename)
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="Result not found")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return data
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving result: {str(e)}")
@router.get("/sample-questions")
async def get_sample_questions():
    return {
        "sample_questions": [
            "What does GDPR Article 15 require?",
            "Who needs to appoint a DPO under GDPR?",
            "What happens if a company violates the GDPR?",
            "What are the penalties under DPDP Act?",
            "What is the right to be forgotten?",
            "When is a DPO required under GDPR?",
            "What are the maximum fines under GDPR?",
            "What are the duties of a Data Fiduciary under DPDP Act?",
            "What does ISO 27001 say about information security policies?",
            "What are SOC 2 access control requirements?",
            "How much can GDPR fines be?",
            "What is GDPR Article 17 about?",
            "What are the requirements for data processing under DPDP Act?",
            "When must personal data be erased under GDPR?",
            "What are the conditions for GDPR administrative fines?",
            "What is data protection by design?",
            "What are the lawful bases for processing under GDPR?",
            "What is a data protection impact assessment?",
            "What are the data subject rights under GDPR?",
            "What is the right to data portability?",
            "What are the notification requirements for data breaches?",
            "What is the right to rectification?",
            "What are the consent requirements under GDPR?",
            "What is the principle of data minimization?",
            "What are the security requirements under ISO 27001?"
        ]
    }
