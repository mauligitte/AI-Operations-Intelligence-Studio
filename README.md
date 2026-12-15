# AI Operations Intelligence Studio

### AI-powered business intelligence and workflow assistance

AI Operations Intelligence Studio is a portfolio project that demonstrates how Python-based data processing and AI assistance can support practical business operations and analysis.

## Core Workspaces

### 1. Financial Research
- Processes PDF, CSV and Excel financial files.
- Calculates financial metrics using Python.
- Supports AI-assisted financial reporting.
- Designed to avoid unsupported financial figures and assumptions.

### 2. Business Development
- Applies BANT-based lead scoring.
- Identifies lead priorities and missing information.
- Generates evidence-based recommendations.

### 3. Customer Support
- Classifies customer queries into defined categories.
- Assigns query priorities.
- Performs rule-based sentiment analysis.

### 4. AI Integration Bridge
- Connects local Qwen3 through Ollama.
- Generates copy-ready prompts for ChatGPT and Claude.
- Validates AI-generated reports against predefined checks.
- Keeps Python-generated calculations and classifications authoritative.

## Technology Stack
- Python
- Streamlit
- Pandas
- OpenPyXL
- PyPDF
- Ollama and Qwen3
- Pytest
- Git and GitHub

## Run Locally

1. Clone or download the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies:

   pip install -r requirements.txt

4. Start the application:

   streamlit run app.py

## Run Tests

   python -m pytest -v

The project has previously passed 58 automated tests.

## Important Limitations
- Scanned PDFs are not supported through OCR.
- ChatGPT and Claude workflows use copy-ready prompts, not direct API integrations.
- Report validation checks predefined unsupported-claim patterns; it is not comprehensive fact verification.
- Local Qwen3 functionality requires Ollama and a compatible downloaded model.

## Responsible AI Approach
- Python remains the source of truth for deterministic calculations.
- AI outputs require human review.
- Unsupported facts and assumptions should be avoided.
- Free tools are preferred wherever practical.

## Project Status
Portfolio Build | Version 1.0
