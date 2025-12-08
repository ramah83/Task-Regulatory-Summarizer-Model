from fastapi import APIRouter, HTTPException
from models.schemas import RegulationInput, RegulationOutput, ErrorResponse
from pipelines.extraction_pipeline import ExtractionPipeline
from utils.validators import validate_text_input
from utils.error_handler import handle_extraction_error
import json
import os
from datetime import datetime

router = APIRouter()
pipeline = None

def initialize_pipeline():
    global pipeline
    if pipeline is None:
        pipeline = ExtractionPipeline()

@router.post("/summarize", response_model=RegulationOutput)
async def summarize_regulation(input_data: RegulationInput):
    initialize_pipeline()
    
    is_valid, message = validate_text_input(input_data.text)
    if not is_valid:
        raise HTTPException(status_code=400, detail=message)
    
    try:
        result = pipeline.process(input_data.text, input_data.regulation_name)
        
        try:
            os.makedirs("results", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = os.path.join("results", f"regulation_{timestamp}.json")
            
            result_dict = result.model_dump() if hasattr(result, 'model_dump') else result.dict()
            
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(result_dict, f, indent=4, ensure_ascii=False)
            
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
        result = pipeline.process(input_data.text, input_data.regulation_name)
        
        try:
            os.makedirs("results", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = os.path.join("results", f"regulation_{timestamp}.json")
            
            result_dict = result.model_dump() if hasattr(result, 'model_dump') else result.dict()
            
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(result_dict, f, indent=4, ensure_ascii=False)
            
            print(f"[SUCCESS] JSON saved: {output_file}")
        except Exception as save_error:
            print(f"[ERROR] Failed to save JSON: {save_error}")
        
        return result
    except Exception as e:
        handle_extraction_error(e)

@router.get("/health")
async def health_check():
    return {"status": "healthy", "model": "loaded" if pipeline else "not_loaded"}
