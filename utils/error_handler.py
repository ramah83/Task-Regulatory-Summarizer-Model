from fastapi import HTTPException

def handle_extraction_error(error: Exception):
    error_message = str(error)
    
    if "out of memory" in error_message.lower():
        raise HTTPException(status_code=507, detail="Insufficient memory to process request")
    
    if "timeout" in error_message.lower():
        raise HTTPException(status_code=504, detail="Request timeout")
    
    if "model" in error_message.lower():
        raise HTTPException(status_code=503, detail="Model service unavailable")
    
    raise HTTPException(status_code=500, detail=f"Internal error: {error_message}")
