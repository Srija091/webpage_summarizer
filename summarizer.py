"""
summarizer.py
Summarizes scraped webpage text using Ollama (local, free).
Returns structured output: bullets, takeaways, tldr.
"""

import json
import re
import ollama


SYSTEM_PROMPT = """You are an expert content summarizer. 
Your job is to read webpage content and produce clear, concise summaries.
Always respond with valid JSON only — no extra text, no markdown fences."""


def summarize_content(
    text: str,
    title: str,
    model: str = "llama3.2",
    num_bullets: int = 5,
    num_takeaways: int = 3
) -> dict:
    """
    Summarize webpage content using a local Ollama model.
    Returns: { bullets, takeaways, tldr, error }
    """
    result = {"bullets": [], "takeaways": [], "tldr": "", "error": None}

    if not text or len(text.strip()) < 100:
        result["error"] = "Not enough content to summarize."
        return result

    prompt = f"""Summarize the following webpage content.

Page title: {title}

Content:
{text}

Respond with ONLY a JSON object in this exact format:
{{
  "bullets": [
    "First key point about the page content",
    "Second key point",
    "... up to {num_bullets} bullet points total"
  ],
  "takeaways": [
    "Most important insight or conclusion",
    "... up to {num_takeaways} takeaways total"
  ],
  "tldr": "One single sentence summary of the entire page"
}}

Rules:
- Each bullet point must be a complete, informative sentence
- Bullets should cover different aspects of the content
- Takeaways should be the most important conclusions
- TL;DR must be ONE sentence only
- Do not include any text outside the JSON"""

    try:
        response = ollama.chat(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ]
        )
        raw = response["message"]["content"].strip()

        # Strip markdown fences if model adds them anyway
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)

        parsed = json.loads(raw)

        result["bullets"] = parsed.get("bullets", [])[:num_bullets]
        result["takeaways"] = parsed.get("takeaways", [])[:num_takeaways]
        result["tldr"] = parsed.get("tldr", "")

        # Fallback if parsing gives empty lists
        if not result["bullets"]:
            result["error"] = "Model returned empty summary. Try a different model."

    except json.JSONDecodeError:
        # If JSON fails, try to extract text as plain summary
        result = _fallback_summary(raw, num_bullets, result)
    except Exception as e:
        err = str(e)
        if "connection refused" in err.lower() or "connect" in err.lower():
            result["error"] = "Ollama is not running. Start it with: ollama serve"
        elif "model" in err.lower() and "not found" in err.lower():
            result["error"] = f"Model '{model}' not found. Run: ollama pull {model}"
        else:
            result["error"] = err

    return result


def _fallback_summary(raw_text: str, num_bullets: int, result: dict) -> dict:
    """Fallback: split plain text into bullets if JSON parsing fails."""
    lines = [l.strip() for l in raw_text.split("\n") if len(l.strip()) > 20]
    result["bullets"] = lines[:num_bullets] if lines else ["Could not parse summary."]
    result["takeaways"] = []
    result["tldr"] = lines[0] if lines else "Summary unavailable."
    result["error"] = None
    return result
