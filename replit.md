# LLM Evaluation Tool

## Overview

This project is an LLM (Large Language Model) evaluation tool that compares responses from different AI models on cooking-related questions. The system pits Claude Sonnet 4 against Groq Llama 3.3, with GPT-4 Turbo serving as the judge to evaluate response quality.

The evaluation uses a curated set of cooking questions across multiple categories (ingredient-based, dietary restrictions, cooking techniques, substitutions, and quick meals) to benchmark model performance in a practical domain.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Core Design Pattern
- **Single-file Python application**: The main logic resides in `main.py`, keeping the codebase simple and easy to understand
- **External data configuration**: Test questions are stored in a separate JSON file (`questions.json`) for easy modification without code changes

### API Integration Architecture
The system uses a multi-client architecture connecting to three different LLM providers:
- **Anthropic SDK**: For Claude Sonnet 4 responses
- **OpenAI SDK**: For GPT-4 Turbo as the evaluation judge
- **Groq SDK**: For Llama 3.3 responses

**Rationale**: Using official SDKs for each provider ensures reliability, proper error handling, and access to the latest API features.

### Configuration Management
- **Environment variables**: All API keys are stored as environment variables (Replit Secrets)
- **Validation on startup**: The application checks for required keys before proceeding

### Data Structure
Questions are organized with:
- Unique IDs for tracking
- Category labels for analysis (ingredient_based, dietary, technique, substitution, quick_meals)
- Plain text question content

## External Dependencies

### Required API Services
| Service | Purpose | Environment Variable |
|---------|---------|---------------------|
| Anthropic API | Claude Sonnet 4 model access | `ANTHROPIC_API_KEY` |
| OpenAI API | GPT-4 Turbo judge model | `OPENAI_API_KEY` |
| Groq API | Llama 3.3 model access | `GROQ_API_KEY` |

### Python Packages
- `anthropic`: Official Anthropic Python SDK
- `openai`: Official OpenAI Python SDK  
- `groq`: Official Groq Python SDK

### Data Files
- `questions.json`: Contains 49 cooking-related test questions across 5 categories