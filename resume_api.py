import os

from flask import Flask, request, jsonify, Response, stream_with_context
from flask_cors import CORS
from dotenv import load_dotenv
from openai import OpenAI


# =========================
# Load environment variables
# =========================

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

if not OPENROUTER_API_KEY:
    raise ValueError(
        "OPENROUTER_API_KEY is not set. "
        "Please add it to your .env file."
    )


# =========================
# OpenRouter Client
# =========================

client = OpenAI(
    api_key=OPENROUTER_API_KEY,
    base_url="https://openrouter.ai/api/v1",
    timeout=60.0,
    max_retries=0,
)

# Fastest verified non-reasoning free model first, with automatic fallbacks
MODEL_CANDIDATES = [
    ("nvidia/nemotron-3.5-lightning:free", {"reasoning": {"enabled": False}}),
    ("openrouter/free", {"reasoning": {"enabled": False}}),
    ("google/gemma-4-26b-a4b-it:free", {}),
    ("google/gemma-4-31b-it:free", {}),
]

SYSTEM_MESSAGE = (
    "You are a professional ATS Resume Analyzer "
    "and HR Interview Evaluator. "
    "Respond directly with the analysis and no preamble."
)


# =========================
# Flask Application
# =========================

app = Flask(__name__)

CORS(app)


# =========================
# Resume Analyzer Prompt
# =========================

def resume_analyzer_prompt(text, role):

    return f"""
You are a professional ATS Resume Analyzer and HR Interview Evaluator.

Evaluate the following resume for the role of {role}.

Resume:
{text}

Provide output strictly in this format:

1. Resume Summary Quality (0-10)

2. Job Role Match Score (0-10)

3. Key Strengths Observed

4. Weak Areas and Points to Improve

5. Suggested Projects to Add

6. A Fully Improved Resume Version
Rewrite the resume professionally while preserving truthful information.
Do not invent education, experience, certifications, projects, or achievements.

7. Top 10 Interview Questions to Prepare for this role

Keep the analysis practical, concise, specific to the target role,
and useful for improving the candidate's chances.
"""


def _validate_request():
    data = request.get_json(silent=True)

    if not data:
        return None, None, (jsonify({"error": "Request body is required."}), 400)

    resume = str(data.get("resume", "")).strip()
    role = str(data.get("role", "")).strip()

    if not resume:
        return None, None, (jsonify({"error": "Resume text is required."}), 400)

    if not role:
        return None, None, (jsonify({"error": "Job role is required."}), 400)

    return resume, role, None


def _build_messages(resume, role):
    return [
        {"role": "system", "content": SYSTEM_MESSAGE},
        {"role": "user", "content": resume_analyzer_prompt(resume, role)},
    ]


# =========================
# Favicon (prevents 404 in browser console)
# =========================

@app.route("/favicon.ico")
def favicon():
    return "", 204


# =========================
# Analyze Resume (Streaming)
# =========================

@app.route("/analyze/stream", methods=["POST"])
def analyze_resume_stream():
    resume, role, error_resp = _validate_request()
    if error_resp:
        return error_resp

    messages = _build_messages(resume, role)

    def generate():
        last_error = None
        for model_name, extra_body in MODEL_CANDIDATES:
            emitted_any = False
            try:
                stream = client.chat.completions.create(
                    model=model_name,
                    messages=messages,
                    temperature=0.2,
                    max_tokens=2000,
                    stream=True,
                    extra_body=extra_body or None,
                )
                for chunk in stream:
                    if not chunk.choices:
                        continue
                    delta = chunk.choices[0].delta
                    content = getattr(delta, "content", None)
                    if content:
                        emitted_any = True
                        yield content
                if emitted_any:
                    return
                last_error = f"Model {model_name} returned an empty response."
            except Exception as e:
                last_error = str(e)
                if emitted_any:
                    yield f"\n\n[Stream interrupted: {last_error}]"
                    return
                continue

        yield f"[ERROR] All OpenRouter models failed. Last error: {last_error}"

    return Response(
        stream_with_context(generate()),
        mimetype="text/plain; charset=utf-8",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


# =========================
# Analyze Resume (JSON)
# =========================

@app.route("/analyze", methods=["POST"])
def analyze_resume():
    resume, role, error_resp = _validate_request()
    if error_resp:
        return error_resp

    messages = _build_messages(resume, role)
    last_error = None

    for model_name, extra_body in MODEL_CANDIDATES:
        try:
            response = client.chat.completions.create(
                model=model_name,
                messages=messages,
                temperature=0.2,
                max_tokens=2000,
                extra_body=extra_body or None,
            )
            result = response.choices[0].message.content
            if result and result.strip():
                return jsonify({
                    "result": result,
                    "model": model_name,
                })
            last_error = f"Model {model_name} returned an empty response."
        except Exception as e:
            last_error = str(e)
            continue

    return jsonify({
        "error": f"All OpenRouter models failed. Last error: {last_error}"
    }), 502


# =========================
# Run Application
# =========================

if __name__ == "__main__":

    app.run(
        port=8000,
        debug=True
    )
