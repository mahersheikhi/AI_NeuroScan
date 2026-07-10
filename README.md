# 🧠 NeuroScan AI — Brain Tumor Detection

An AI-powered web application that analyzes brain MRI/CT scans and detects 
potential tumors using Claude Vision API and computer vision techniques.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Flask](https://img.shields.io/badge/Flask-3.x-green)
![Anthropic](https://img.shields.io/badge/Claude-Vision%20API-orange)

## Demo
> Upload a brain MRI or CT scan → get an instant diagnostic report

## Features
- Upload MRI / CT brain scan images (JPG, PNG, WEBP, TIFF)
- AI analysis powered by Claude claude-sonnet-4-6 Vision model
- Returns: tumor verdict, confidence score, tumor characteristics,
  urgency level, and clinical recommendations
- Auto-retry on API overload with exponential back-off
- Clean clinical dark-theme UI

## Tech Stack
| Layer    | Technology              |
|----------|------------------------|
| Backend  | Python, Flask           |
| AI Model | Anthropic Claude Vision |
| Image    | Pillow (PIL)            |
| Frontend | HTML, CSS, JavaScript   |

## Setup & Run

### 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/neuroscan-ai.git
cd neuroscan-ai

### 2. Install dependencies
pip install -r requirements.txt

### 3. Add your API key
cp .env.example .env
# Edit .env and paste your Anthropic API key
# Get one at: https://console.anthropic.com

### 4. Run
python app.py
# Open http://localhost:5000

## Project Structure
brainscan/
├── app.py              # Flask backend + Claude Vision API
├── templates/
│   └── index.html      # Frontend UI
├── requirements.txt
├── .env.example
└── README.md

## Disclaimer
This tool is for educational purposes only and does not constitute 
medical advice. Always consult a qualified radiologist.