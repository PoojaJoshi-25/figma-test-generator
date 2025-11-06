import os
import base64
from datetime import datetime
from typing import Optional
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Configure Gemini API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)


def generate_test_script(prompt: str, image_bytes: Optional[bytes], framework: str, page_header: str, num_tests: int = 1, use_stub: bool = False) -> dict:
    """Generate a test script using Google's Gemini API."""

    if not GEMINI_API_KEY:
        return {"error": "GEMINI_API_KEY is not set. Add it to a .env file or the environment and retry."}

    # Compose user prompt
    user_prompt = (
        f"You are an expert test engineer.\nTarget framework: {framework}.\n"
        f"Page Header (if detected): {page_header}\n"
        f"Generate {num_tests} runnable Python test scripts that verify UI components visible in the provided screenshot. "
        "Include imports, minimal setup, and concise comments. The tests should be realistic and aligned with the visual elements.\n\n"
        f"Additional context: {prompt}"
    )

    # If stub mode requested
    if use_stub:
        example = _generate_stub_script(framework, page_header, num_tests, prompt)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_framework = framework.lower().replace(" ", "_")
        filename = f"generated_test_{safe_framework}_{timestamp}.py"
        return {"script": example, "filename": filename}

    try:
        # Initialize Gemini model (fixed model name)
        model = genai.GenerativeModel('gemini-2.0-flash')

        # Prepare content parts for the API call
        if image_bytes:
            parts = [
                {"role": "user", "parts": [
                    {"text": user_prompt},
                    {"inline_data": {"mime_type": "image/png", "data": image_bytes}},
                ]}
            ]
        else:
            parts = [{"role": "user", "parts": [{"text": user_prompt}]}]

        # Generate response from Gemini
        response = model.generate_content(parts)

        # Handle response
        if not getattr(response, "text", None):
            return {"error": "No response text received from Gemini."}

        text = response.text.strip()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_framework = framework.lower().replace(" ", "_")
        filename = f"generated_test_{safe_framework}_{timestamp}.py"

        return {"script": text, "filename": filename}

    except Exception as e:
        return {"error": str(e)}


def _generate_stub_script(framework: str, page_header: str, num_tests: int, prompt: str) -> str:
    """Fallback stub script for offline/test mode."""
    return f'''"""
Stub Test Script for {framework}
Generated when Gemini model is in stub mode.
"""
import pytest

def test_placeholder():
    """Placeholder test generated without AI model."""
    assert True
'''
