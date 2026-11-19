# TECHNICAL DECISION REGISTER

Project: AI Operations Intelligence Studio

Last Updated: 19 November 2026

## 1. DEVELOPMENT PHILOSOPHY

Decision:
Build the project using free tools and open-source technologies wherever practical.

Reason:
The project demonstrates how strong technical solutions can be developed despite limited financial resources.

Status: ACCEPTED

## 2. PROGRAMMING LANGUAGE

Decision:
Use Python as the primary programming language.

Reason:
Python will handle data processing, financial calculations, document extraction and application logic.

Status: ACCEPTED

## 3. APPLICATION FRAMEWORK

Decision:
Use Streamlit for the initial application interface.

Reason:
It allows rapid development of interactive data applications using Python.

Status: ACCEPTED

## 4. DATA PROCESSING

Decision:
Use Pandas for structured financial data analysis.

Use OpenPyXL for Excel workbook processing.

Use PyPDF for PDF text extraction.

Reason:
Each library will handle a specific data-processing responsibility.

Status: ACCEPTED - PACKAGE COMPATIBILITY TO BE TESTED

## 5. AI INTEGRATION STRATEGY

Decision:
Use a Manual AI Integration Bridge in the initial version.

Workflow:

1. Application prepares an optimized prompt.
2. User sends the prompt to ChatGPT or Claude.
3. AI generates its response.
4. User imports the response into the application.
5. Application performs available validation checks.

Reason:
Avoid paid API dependencies and preserve the ability to work within free AI usage limits.

Status: ACCEPTED FOR INITIAL VERSION

## 6. FINANCIAL CALCULATION POLICY

Decision:
Use Python-based deterministic calculations for financial metrics.

Do not depend on AI-generated arithmetic for final financial figures.

Reason:
Financial outputs must be reproducible and independently verifiable.

Status: ACCEPTED

## 7. HUMAN-IN-THE-LOOP POLICY

Decision:
Important AI-generated business outputs must remain reviewable by a human.

Reason:
AI-generated information may contain errors, unsupported claims or incomplete context.

Status: ACCEPTED

## 8. MODULAR ARCHITECTURE

Decision:
Develop three independent business modules.

1. Financial Research Intelligence
2. Business Development Intelligence
3. Customer Support Intelligence

Development priority:
Financial Research Intelligence first.

Reason:
Build and validate one working module before expanding the application.

Status: ACCEPTED

## 9. VERSION CONTROL

Decision:
Use Git for local version control and GitHub for remote backup.

Reason:
Preserve development history and support recovery from mistakes.

Status: ACCEPTED

## 10. PROJECT DOCUMENTATION

Decision:
Maintain permanent project-state, task, decision, error and change records.

Reason:
Prevent project knowledge from depending exclusively on AI conversation history.

Status: ACCEPTED

## 11. REPOSITORY VISIBILITY

Decision:
Keep the GitHub repository private during initial development.

Publish only after the MVP and security review are complete.

Reason:
Prevent accidental exposure of unfinished code or sensitive information.

Status: ACCEPTED

## 12. DEPENDENCY MANAGEMENT

Decision:
Use a dedicated Python virtual environment.

Test package compatibility before finalizing requirements.txt.

Reason:
Keep project dependencies isolated and reproducible.

Status: ACCEPTED