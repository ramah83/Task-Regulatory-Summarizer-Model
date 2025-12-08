# Finsentsis Regulation Intelligence API - Documentation

## Table of Contents
1. [Overview](#overview)
2. [Quick Start](#quick-start)
3. [Architecture](#architecture)
4. [API Reference](#api-reference)
5. [Components](#components)
6. [Configuration](#configuration)
7. [Development Guide](#development-guide)
8. [Troubleshooting](#troubleshooting)

---

## Overview

### What is Finsentsis Regulation Intelligence?

An API service that automatically analyzes regulatory texts and extracts structured information including:
- Requirements
- Deadlines
- Responsibilities
- Penalties
- Data fields

### Key Features

- **Summarization** using Facebook's BART model
- **Intelligent Extraction** using regex patterns and NLP
- **RESTful API** with FastAPI
- **Modular Architecture** for easy maintenance
- **Single Model Loading** for optimal performance
- **Clean Web Interface** for testing

### Technology Stack

- **Backend:** FastAPI (Python)
- **AI Model:** HuggingFace Transformers (BART)
- **Frontend:** HTML/CSS/JavaScript
- **Architecture:** Modular Pipeline Pattern

---

## Quick Start

### For End Users

#### Installation

1. Install dependencies:
```bash
py -m pip install -r requirements.txt
```

2. Start the server:
```bash
py run.py
```

3. Open browser:
```
http://localhost:8000
```

#### Using the Web Interface

1. **Enter Regulation Text** - Paste your regulation text in the textarea
2. **Optional:** Add regulation name
3. **Click "Extract & Analyze"** - Get full analysis
4. **Or "Summarize Only"** - Get summary with extraction
5. **View Results** - See formatted output with statistics

### For Developers

#### Project Structure
```
├── api/                    # API routes
├── models/                 # Data models & model loader
├── extractors/            # Extraction logic
├── pipelines/             # Processing pipeline
├── utils/                 # Utilities
├── static/                # Frontend
├── main.py               # Application entry
├── config.py             # Configuration
└── requirements.txt      # Dependencies
```

#### Running in Development Mode
```bash
py run.py
```
Server runs with auto-reload on code changes.

---

## Architecture

### System Design

```
┌─────────────────────────────────────────────────┐
│                  User Interface                  │
│              (static/index.html)                 │
└────────────────────┬────────────────────────────┘
                     │ HTTP Request
                     ↓
┌─────────────────────────────────────────────────┐
│              FastAPI Application                 │
│                  (main.py)                       │
└────────────────────┬────────────────────────────┘
                     │
                     ↓
┌─────────────────────────────────────────────────┐
│               API Routes Layer                   │
│               (api/routes.py)                    │
│  • /api/extract  • /api/summarize  • /health   │
└────────────────────┬────────────────────────────┘
                     │
                     ↓
┌─────────────────────────────────────────────────┐
│            Extraction Pipeline                   │
│      (pipelines/extraction_pipeline.py)         │
└────────────────────┬────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        ↓                         ↓
┌──────────────┐         ┌──────────────────┐
│  Summarizer  │         │    Extractors    │
│   (AI BART)  │         │  • Requirements  │
└──────────────┘         │  • Deadlines     │
                         │  • Penalties     │
                         │  • Responsibilities│
                         │  • Data Fields   │
                         └──────────────────┘
```

### Design Patterns

#### 1. Singleton Pattern
**File:** `models/model_loader.py`

The AI model is loaded once and reused across all requests.

**Benefits:**
- Faster response times
- Lower memory usage
- Prevents model reloading overhead

#### 2. Pipeline Pattern
**File:** `pipelines/extraction_pipeline.py`

Sequential processing of text through multiple extractors.

**Benefits:**
- Modular and maintainable
- Easy to add new extractors
- Clear data flow

#### 3. Strategy Pattern
**Files:** `extractors/*.py`

Each extractor implements a specific extraction strategy.

**Benefits:**
- Single responsibility
- Easy to test
- Reusable components

---

## API Reference

### Base URL
```
http://localhost:8000/api
```

### Endpoints

#### 1. Extract Regulation
**Endpoint:** `POST /api/extract`

**Description:** Analyzes regulation text and extracts all information.

**Request Body:**
```json
{
  "text": "Your regulation text here...",
  "regulation_name": "Optional regulation name"
}
```

**Response:**
```json
{
  "regulation": "Regulation name",
  "summary": "AI generated summary",
  "requirements": ["requirement 1", "requirement 2"],
  "deadlines": ["deadline 1"],
  "responsibilities": ["responsibility 1"],
  "penalties": "Penalty information",
  "data_fields": ["field 1", "field 2"]
}
```

**Status Codes:**
- `200` - Success
- `400` - Invalid input
- `500` - Server error

#### 2. Summarize Regulation
**Endpoint:** `POST /api/summarize`

**Description:** Same as extract (both endpoints perform full analysis).

**Request/Response:** Same as extract endpoint.

#### 3. Health Check
**Endpoint:** `GET /api/health`

**Description:** Check API and model status.

**Response:**
```json
{
  "status": "healthy",
  "model": "loaded"
}
```

### Error Responses

```json
{
  "detail": "Error message description"
}
```

**Common Errors:**
- `400` - Text too short/long or empty
- `503` - Model service unavailable
- `504` - Request timeout
- `507` - Insufficient memory

---

## Components

### 1. Frontend (`static/index.html`)

**Purpose:** User interface for testing the API.

**Features:**
- Text input area
- Three action buttons
- Formatted results display
- Statistics cards
- Responsive design

**Color Scheme:**
- Background: Beige tones (#F5F1ED)
- Text: Dark gray/black (#1A1A1A)
- Accents: Brown (#8B4513)
- Cards: Light beige (#FAF8F6)

### 2. API Layer (`api/routes.py`)

**Purpose:** Handle HTTP requests and route to pipeline.

**Functions:**
- `initialize_pipeline()` - Loads pipeline once
- `extract_regulation()` - Main extraction endpoint
- `summarize_regulation()` - Summarization endpoint
- `health_check()` - Status endpoint

**Validation:**
- Text length (10-50,000 characters)
- Non-empty input
- Proper JSON format

### 3. Models (`models/`)

#### `schemas.py`
**Purpose:** Define data structures using Pydantic.

**Classes:**
- `RegulationInput` - Input validation
- `RegulationOutput` - Output structure
- `ErrorResponse` - Error format

#### `model_loader.py`
**Purpose:** Singleton loader for AI model.

**Key Method:**
- `get_summarizer()` - Returns cached model instance

### 4. Pipeline (`pipelines/`)

#### `extraction_pipeline.py`
**Purpose:** Orchestrate all extraction processes.

**Process Flow:**
1. Detect regulation name
2. Generate AI summary
3. Extract requirements
4. Extract deadlines
5. Extract responsibilities
6. Extract penalties
7. Extract data fields
8. Return structured output

#### `summarizer.py`
**Purpose:** text summarization.

**Model:** facebook/bart-large-cnn
**Parameters:**
- max_length: 150
- min_length: 50
- truncation: True

### 5. Extractors (`extractors/`)

#### `requirements_extractor.py`
**Purpose:** Extract regulatory requirements.

**Patterns:**
- Numbered items (1. 2. 3.)
- Obligation keywords: shall, must, required
- Action verbs: ensure, maintain, implement

**Output:** List of requirement statements

#### `deadlines_extractor.py`
**Purpose:** Extract time-related constraints.

**Patterns:**
- Time expressions: within X days/months
- Urgency keywords: immediately, without delay
- Deadline phrases: no later than, before

**Output:** List of deadline statements

#### `responsibilities_extractor.py`
**Purpose:** Extract assigned responsibilities.

**Patterns:**
- Role keywords: controller, processor, DPO
- Responsibility phrases: responsible for, accountable
- Duty keywords: obligation, duty

**Output:** List of responsibility statements

#### `penalties_extractor.py`
**Purpose:** Extract penalty information.

**Patterns:**
- Penalty keywords: fine, sanction, penalty
- Violation terms: breach, non-compliance
- Severity assessment: high/medium/low

**Features:**
- Severity classification
- Risk inference when penalties not explicit

**Output:** Penalty description with severity

#### `data_fields_extractor.py`
**Purpose:** Identify data types mentioned.

**Categories:**
- Personal data
- Sensitive data
- Biometric data
- Financial data
- Health data
- Location data
- Contact information
- Credentials

**Output:** List of data field types

### 6. Utilities (`utils/`)

#### `validators.py`
**Purpose:** Input validation.

**Checks:**
- Non-empty text
- Minimum length (10 chars)
- Maximum length (50,000 chars)

#### `error_handler.py`
**Purpose:** Centralized error handling.

**Error Types:**
- Memory errors → 507
- Timeout errors → 504
- Model errors → 503
- Generic errors → 500

---

## Configuration

### `config.py`

**Settings:**
```python
MODEL_NAME = "facebook/bart-large-cnn"
MAX_SUMMARY_LENGTH = 150
MIN_SUMMARY_LENGTH = 50
MAX_INPUT_LENGTH = 1024
API_HOST = "127.0.0.1"
API_PORT = 8000
```

**Customization:**
- Change model by updating `MODEL_NAME`
- Adjust summary length limits
- Modify host/port for deployment

---

## Development Guide

### Adding a New Extractor

1. Create new file in `extractors/`:
```python
class NewExtractor:
    def extract(self, text: str) -> List[str]:
        # Your extraction logic
        return results
```

2. Add to pipeline in `pipelines/extraction_pipeline.py`:
```python
from extractors.new_extractor import NewExtractor

class ExtractionPipeline:
    def __init__(self):
        self.new_extractor = NewExtractor()
    
    def process(self, text: str):
        new_data = self.new_extractor.extract(text)
        # Add to output
```

3. Update schema in `models/schemas.py`:
```python
class RegulationOutput(BaseModel):
    new_field: List[str]
```

### Testing

#### Manual Testing
```bash
py run.py
# Open http://localhost:8000
```

#### API Testing
```python
import requests

response = requests.post(
    "http://localhost:8000/api/extract",
    json={"text": "Your test text"}
)
print(response.json())
```

### Code Style

- Use type hints
- Follow PEP 8
- Add docstrings
- Keep functions small
- Use meaningful names

---

## Troubleshooting

### Common Issues

#### 1. Model Not Loading
**Symptom:** "Model service unavailable"

**Solutions:**
- Check internet connection (first run downloads model)
- Ensure sufficient disk space (~2GB)
- Verify transformers library installed

#### 2. Slow Performance
**Symptom:** Requests take too long

**Solutions:**
- Model loads on first request (normal)
- Subsequent requests should be fast
- Check system RAM (needs ~4GB)

#### 3. Port Already in Use
**Symptom:** "Address already in use"

**Solutions:**
```bash
# Change port in config.py
API_PORT = 8001
```

#### 4. Import Errors
**Symptom:** "ModuleNotFoundError"

**Solutions:**
```bash
py -m pip install -r requirements.txt
```

### Performance Optimization

1. **Model Caching:** Already implemented via Singleton
2. **Input Truncation:** Texts truncated to 1024 tokens
3. **Async Processing:** FastAPI handles concurrent requests
4. **Memory Management:** Model loaded once, reused

### Debugging

Enable debug mode:
```python
# In run.py
uvicorn.run("main:app", host=API_HOST, port=API_PORT, reload=True, log_level="debug")
```

Check logs for detailed error information.

---

## Deployment

### Production Checklist

- [ ] Set `reload=False` in production
- [ ] Configure proper host (0.0.0.0 for external access)
- [ ] Set up reverse proxy (nginx)
- [ ] Enable HTTPS
- [ ] Configure CORS properly
- [ ] Set up monitoring
- [ ] Configure logging
- [ ] Set resource limits

### Docker Deployment (Optional)

Create `Dockerfile`:
```dockerfile
FROM python:3.11
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "run.py"]
```

Build and run:
```bash
docker build -t regulation-api .
docker run -p 8000:8000 regulation-api
```

---

## Support

### Resources
- FastAPI Documentation: https://fastapi.tiangolo.com
- HuggingFace Transformers: https://huggingface.co/docs/transformers
- BART Model: https://huggingface.co/facebook/bart-large-cnn

### Contributing
1. Fork the repository
2. Create feature branch
3. Make changes
4. Test thoroughly
5. Submit pull request

---

## License

This project is part of Finsentsis OS - Regulatory Intelligence Engine.

---

## Version History

**v1.0.0** - Initial Release
- summarization
- Multi-pattern extraction
- RESTful API
- Web interface
- Modular architecture

---

**Last Updated:** 12 December 2025
