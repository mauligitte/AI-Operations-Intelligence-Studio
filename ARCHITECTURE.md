# System Architecture

## Project
AI Operations Intelligence Studio

## Application Structure

The application uses Streamlit as its user interface and Python modules for business logic and data processing.

### 1. Financial Research
- Accepts PDF, CSV and Excel inputs.
- Uses Python to calculate financial metrics.
- Supports AI-assisted interpretation.
- Does not provide OCR for scanned PDFs.

### 2. Business Development
- Uses BANT-based lead scoring.
- Calculates scores and priorities through Python.
- Identifies missing lead information.
- Produces evidence-based recommendations.

### 3. Customer Support
- Classifies queries into predefined categories.
- Assigns priorities.
- Performs rule-based sentiment analysis.

### 4. AI Integration Bridge
- Builds prompts using domain-specific instructions.
- Supports local Qwen3 through Ollama.
- Provides copy-ready prompts for ChatGPT and Claude.
- Validates reports using predefined checks.
- Requires human review of generated reports.

## Technology
- Python
- Streamlit
- Pandas
- OpenPyXL
- PyPDF
- Ollama / Qwen3
- Pytest

## Reliability Principles
- Python calculations remain authoritative.
- AI must not invent missing figures or facts.
- Business scores and classifications are determined by application logic.
- Validation warnings support review but do not guarantee factual correctness.

## Current Status
All four workspaces are implemented. The project has previously passed 58 automated tests.
