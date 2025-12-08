def validate_text_input(text: str) -> tuple[bool, str]:
    if not text or not text.strip():
        return False, "Text cannot be empty"
    
    if len(text.strip()) < 10:
        return False, "Text is too short (minimum 10 characters)"
    
    if len(text) > 50000:
        return False, "Text is too long (maximum 50000 characters)"
    
    return True, "Valid"
