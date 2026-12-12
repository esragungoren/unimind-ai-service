# UniMind AI Analysis Service

Structured text-to-insight analysis module built for the **UniMind** team project (*Agent Orchestration & Multimodal Systems*). It uses the **Google Gemini API** (`google-genai`) and **Pydantic** structured outputs to convert raw meeting notes, lecture notes, and project updates into a strict 5-category JSON schema without hallucinating unstated facts.

## Features
- **Strict Structured Output:** Enforces a deterministic JSON schema (`summary`, `key_points`, `action_items`, `decisions`, `missing_info`) via Pydantic models.
- **Anti-Hallucination Guardrails:** Explicitly preserves `"Not specified"` for missing owners/priorities and `[]` when no decisions are made, while retaining stated task deadlines inside task descriptions.
- **Backend-Ready Integration:** Exposes a single clean entry point (`analyze_text(text: str) -> dict`) designed for FastAPI/REST backend integration.

## Project Structure
- `ai_service.py`: Core Gemini client, Pydantic schemas, and `analyze_text()` service
- `test_samples.py`: Validation suite with real-world project, meeting, and lecture notes
- `AI_SERVICE.md`: Detailed integration & contract documentation
- `.gitignore`: Excludes local `.env` secrets and virtual environments

## Setup & Usage

1. **Install dependencies:**
   ```bash
   pip install google-genai pydantic python-dotenv
   ```

2. **Configure environment variable:**
   Create a `.env` file in the root directory (excluded from Git):
   ```env
   GEMINI_API_KEY="your_api_key_here"
   ```

3. **Run in Python:**
   ```python
   from ai_service import analyze_text

   result = analyze_text("We agreed to finalize the prototype by Friday. Efe will handle the UI.")
   print(result)
   ```

4. **Run validation tests:**
   ```bash
   python test_samples.py
   pip install pytest
   python -m pytest -q test_ai_service.py
   ```
