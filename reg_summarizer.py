import json
import sys
import os
from transformers import pipeline

reg_text = """
GDPR Article 5 – Principles relating to processing of personal data:

1. Personal data shall be processed lawfully, fairly and in a transparent manner in relation to the data subject.

2. Personal data shall be collected for specified, explicit and legitimate purposes and not further processed in a manner that is incompatible with those purposes.

3. Personal data shall be adequate, relevant and limited to what is necessary in relation to the purposes for which they are processed.

4. Personal data shall be accurate and, where necessary, kept up to date; every reasonable step must be taken to ensure that personal data that are inaccurate are erased or rectified without delay.

5. Personal data shall be kept in a form which permits identification of data subjects for no longer than is necessary for the purposes for which the personal data are processed.

6. Personal data shall be processed in a manner that ensures appropriate security, including protection against unauthorised or unlawful processing and against accidental loss, destruction or damage, using appropriate technical or organisational measures.

The controller shall be responsible for, and able to demonstrate compliance with, these principles.
"""

def extract_requirements(text):
    """Extract requirements from regulation text"""
    requirements = []
    lines = text.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        if line and line[0].isdigit() and '.' in line[:5]:
            requirements.append(line)
        elif ('shall' in line.lower() or 'must' in line.lower()) and len(line) > 30:
            if line not in requirements:
                requirements.append(line)
    
    return requirements if requirements else ["See regulation text"]

def extract_deadlines(text):
    """Extract time-related requirements"""
    deadlines = []
    time_keywords = ['delay', 'immediately', 'within', 'deadline', 'days', 'months', 'without delay']
    
    for line in text.split('\n'):
        line = line.strip()
        if any(keyword in line.lower() for keyword in time_keywords):
            deadlines.append(line)
    
    return deadlines if deadlines else ["No specific deadlines mentioned"]

def extract_responsibilities(text):
    """Extract responsibilities"""
    responsibilities = []
    keywords = ['responsible', 'controller', 'processor', 'shall', 'must', 'obligation']
    
    for line in text.split('\n'):
        line = line.strip()
        if any(keyword in line.lower() for keyword in keywords) and len(line) > 20:
            if len(responsibilities) < 8:
                responsibilities.append(line)
    
    return responsibilities if responsibilities else ["Not specified"]

def extract_penalties(text):
    """Extract penalty information"""
    penalty_keywords = ['penalty', 'fine', 'sanction', 'punishment', 'violation']
    
    for line in text.split('\n'):
        if any(keyword in line.lower() for keyword in penalty_keywords):
            return line
    
    return "Not specified in provided text"

def extract_data_fields(text):
    """Extract data field mentions"""
    data_fields = set()
    data_keywords = {
        'personal data': 'personal data',
        'data subject': 'data subject information',
        'identifier': 'identifiers',
        'information': 'information',
        'records': 'records'
    }
    
    text_lower = text.lower()
    for keyword, field_name in data_keywords.items():
        if keyword in text_lower:
            data_fields.add(field_name)
    
    return list(data_fields) if data_fields else ["personal data"]

def main():
    print("=" * 70)
    print("Regulation Summarizer - HuggingFace Free Version")
    print("=" * 70)
    print("\nLoading AI model from HuggingFace...")
    print("   Model: facebook/bart-large-cnn")
    print("   Note: First run downloads model (~1.6GB) - Already downloaded!")
    print("   Loading from cache...\n")
    
    try:
        print("⏳ Loading model from cache...")
        summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
        print("Model loaded successfully!\n")
        
        print("Generating AI summary...")
        
        max_length = 1000
        text_to_summarize = reg_text[:max_length]
        
        summary_result = summarizer(
            text_to_summarize,
            max_length=150,
            min_length=50,
            do_sample=False,
            truncation=True
        )
        
        summary = summary_result[0]['summary_text']
        
        print("\n" + "=" * 70)
        print("AI-Generated Summary")
        print("=" * 70)
        print(summary)
        print()
        
        print("Extracting structured information...")
        
        requirements = extract_requirements(reg_text)
        deadlines = extract_deadlines(reg_text)
        responsibilities = extract_responsibilities(reg_text)
        penalties = extract_penalties(reg_text)
        data_fields = extract_data_fields(reg_text)
        
        result = {
            "regulation": "GDPR Article 5 - Principles relating to processing of personal data",
            "summary": summary,
            "requirements": requirements,
            "deadlines": deadlines,
            "responsibilities": responsibilities,
            "penalties": penalties,
            "data_fields": data_fields
        }
        
        os.makedirs("results", exist_ok=True)
        output_file = os.path.join("results", "reg_output.json")
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=4, ensure_ascii=False)
        
        print(f"\n Saved to {output_file}")
        
        print("\n" + "=" * 70)
        print("Analysis Summary")
        print("=" * 70)
        print(f"Regulation: {result['regulation']}")
        print(f"Requirements: {len(result['requirements'])} found")
        print(f"Deadlines: {len(result['deadlines'])} found")
        print(f"Responsibilities: {len(result['responsibilities'])} found")
        print(f"Data fields: {len(result['data_fields'])} found")
        
        print("\n" + "=" * 70)
        print("Processing complete!")
        print("=" * 70)
        
        return 0
        
    except Exception as e:
        print(f"\nError: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure you have internet connection (for first run)")
        print("2. Install required packages: py -m pip install transformers torch")
        print("3. Make sure you have enough disk space (~2GB)")
        return 1

if __name__ == "__main__":
    sys.exit(main())
