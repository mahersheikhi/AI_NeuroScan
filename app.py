"""
NeuroScan AI — Brain Tumor Detection System
Flask web application powered by Anthropic Claude Vision API
"""

from dotenv import load_dotenv
load_dotenv()

import os
import base64
import json
import time
from io import BytesIO
from datetime import datetime
from flask import Flask, render_template, request, jsonify
from PIL import Image
import anthropic

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16MB max upload

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif", "bmp", "tiff"}

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")

SYSTEM_PROMPT = """You are an expert neuroradiologist AI assistant specializing in brain MRI and CT scan analysis. 
Your task is to analyze brain scan images and provide a detailed diagnostic assessment.

IMPORTANT DISCLAIMER: This is an AI-assisted screening tool only. All findings MUST be confirmed by a qualified radiologist and treating physician. This tool does not replace professional medical diagnosis.

When analyzing a brain scan, you MUST respond with a valid JSON object (no markdown, no extra text) in this exact structure:

{
  "verdict": "NO_TUMOR" | "TUMOR_DETECTED" | "UNCERTAIN" | "NOT_A_BRAIN_SCAN",
  "confidence": <integer 0-100>,
  "summary": "<one-sentence summary of finding>",
  "scan_type": "<MRI T1/T2/FLAIR/CT/Unknown>",
  "brain_region": "<region of interest or N/A>",
  "tumor_type_suspected": "<type if detected, else null>",
  "tumor_characteristics": {
    "size_estimate": "<small/medium/large or N/A>",
    "location": "<specific brain region or N/A>",
    "appearance": "<description or N/A>",
    "mass_effect": "<yes/no/possible/N/A>"
  },
  "key_observations": ["<observation 1>", "<observation 2>", "<observation 3>"],
  "abnormalities_noted": ["<abnormality 1 or empty list>"],
  "recommendation": "<clinical recommendation>",
  "urgency": "ROUTINE" | "SOON" | "URGENT" | "EMERGENCY",
  "image_quality": "GOOD" | "ADEQUATE" | "POOR"
}

Be thorough, accurate, and clinically precise. If the image is not a brain scan, set verdict to NOT_A_BRAIN_SCAN."""


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def preprocess_image(file_data: bytes, max_size: int = 1024) -> tuple[bytes, str]:
    """Resize and optimize image for API submission."""
    img = Image.open(BytesIO(file_data))

    # Convert to RGB if necessary
    if img.mode in ("RGBA", "P", "LA"):
        background = Image.new("RGB", img.size, (0, 0, 0))
        if img.mode == "P":
            img = img.convert("RGBA")
        background.paste(img, mask=img.split()[-1] if img.mode in ("RGBA", "LA") else None)
        img = background
    elif img.mode != "RGB":
        img = img.convert("RGB")

    # Resize if too large
    if max(img.size) > max_size:
        img.thumbnail((max_size, max_size), Image.LANCZOS)

    # Save as JPEG
    buffer = BytesIO()
    img.save(buffer, format="JPEG", quality=90)
    buffer.seek(0)
    return buffer.read(), "image/jpeg"


def analyze_brain_scan(image_data: bytes, media_type: str, retries: int = 3) -> dict:
    """Send image to Claude for analysis and parse the response. Retries on overload."""
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    image_b64 = base64.standard_b64encode(image_data).decode("utf-8")

    payload = {
        "model": "claude-sonnet-4-6",   # faster, less likely to be overloaded
        "max_tokens": 1024,
        "system": SYSTEM_PROMPT,
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": media_type,
                            "data": image_b64,
                        },
                    },
                    {
                        "type": "text",
                        "text": "Please analyze this brain scan image and provide your diagnostic assessment in the specified JSON format.",
                    },
                ],
            }
        ],
    }

    for attempt in range(1, retries + 1):
        try:
            message = client.messages.create(**payload)
            break  # success — exit retry loop
        except anthropic.RateLimitError:
            raise   # surface immediately, no point retrying
        except anthropic.APIStatusError as e:
            # 529 = overloaded; retry with exponential back-off
            if e.status_code == 529 and attempt < retries:
                wait = 2 ** attempt   # 2s, 4s, 8s …
                print(f"[NeuroScan] API overloaded — retrying in {wait}s (attempt {attempt}/{retries})")
                time.sleep(wait)
            else:
                raise

    response_text = message.content[0].text.strip()

    # Strip markdown code fences if present
    if response_text.startswith("```"):
        lines = response_text.split("\n")
        response_text = "\n".join(lines[1:-1])

    result = json.loads(response_text)
    result["analyzed_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
    return result


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": f"Unsupported file type. Allowed: {', '.join(ALLOWED_EXTENSIONS).upper()}"}), 400

    if not ANTHROPIC_API_KEY:
        return jsonify({"error": "ANTHROPIC_API_KEY environment variable not set"}), 500

    try:
        file_data = file.read()
        processed_data, media_type = preprocess_image(file_data)
        result = analyze_brain_scan(processed_data, media_type)
        return jsonify({"success": True, "result": result})

    except json.JSONDecodeError as e:
        return jsonify({"error": f"Failed to parse AI response: {str(e)}"}), 500
    except anthropic.AuthenticationError:
        return jsonify({"error": "Invalid Anthropic API key. Please check your ANTHROPIC_API_KEY."}), 401
    except anthropic.APIStatusError as e:
        if e.status_code == 529:
            return jsonify({"error": "Anthropic API is overloaded right now. Please wait 10–20 seconds and try again."}), 503
        return jsonify({"error": f"API error {e.status_code}: {str(e)}"}), 500
    except anthropic.RateLimitError:
        return jsonify({"error": "Rate limit reached. Please wait a moment and try again."}), 429
    except Exception as e:
        return jsonify({"error": f"Analysis failed: {str(e)}"}), 500


@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "api_configured": bool(ANTHROPIC_API_KEY),
        "timestamp": datetime.now().isoformat()
    })


if __name__ == "__main__":
    if not ANTHROPIC_API_KEY:
        print("\n⚠️  WARNING: ANTHROPIC_API_KEY is not set!")
        print("   Export it before running: export ANTHROPIC_API_KEY='your-key-here'\n")
    else:
        print("\n✅ Anthropic API key detected.")

    print("🧠 NeuroScan AI starting on http://localhost:5000\n")
    app.run(debug=True, host="0.0.0.0", port=5000)