<div align="center">

# 🧠 NeuroScan AI

### AI-assisted brain MRI / CT analysis with Claude Vision

Upload a brain scan and get a structured, AI-generated report draft in seconds.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)
![Claude Vision](https://img.shields.io/badge/Claude-Vision%20API-D97757)
![Status](https://img.shields.io/badge/status-research%20prototype-orange)
![Not a medical device](https://img.shields.io/badge/medical%20device-no-red)

</div>

---

> ⚠️ **Research prototype, not a medical device.** NeuroScan AI is for educational and demonstration purposes only. It does not provide a diagnosis or medical advice. Every scan must be reviewed by a qualified radiologist or physician.

## ✨ Overview

NeuroScan AI is a full-stack web application that sends brain MRI/CT images to the **Anthropic Claude Vision API** and turns the response into a clear, structured report draft: tumor verdict, confidence, characteristics, urgency and recommendations. It was built to explore how multimodal LLMs can support clinical image-review workflows, always with a human expert in the loop.

## 🔄 How it works

```
 Upload scan  ──▶  Flask backend  ──▶  Claude Vision API  ──▶  Structured report
 (JPG/PNG/…)       validates &         analyzes the image        shown in the
                   prepares image                                dark clinical UI
```

1. The user uploads an MRI or CT image in the browser.
2. The Flask backend validates and prepares the image (Pillow).
3. The image is analyzed by the Claude Vision model.
4. The result is returned as a structured report and rendered in the UI.

## 🧪 Demo: example report

![Animated NeuroScan workflow: load a synthetic image, analyze it offline, then review the mocked report.](docs/neuroscan-workflow.gif)

*17-second workflow demo using the app’s interface. The input is synthetic and the report is mocked; no patient data or API calls.*

**Fictional example.** This is a hand-written mock report for one simulated MRI slice. No scan was uploaded and no model was called. The example shows the report format, not diagnostic accuracy.

| Report field | Example output |
| --- | --- |
| Verdict | `UNCERTAIN` |
| Scan type | MRI T2 (simulated) |
| Summary | A single low-quality slice is insufficient to assess the finding. |
| Image quality | `POOR` |
| Suspected tumor type | Not specified |
| Size, location and mass effect | Not assessed |
| Review | Human review required. No diagnosis or triage decision is made. |

**Try the app locally:** Follow the [Quick start](#-quick-start), open `http://localhost:5000`, and upload only a synthetic test image. This live path requires an Anthropic API key and sends the image to the API. No setup or API key is needed to read the sample above.

## 🚀 Features

| | |
|---|---|
| 🖼️ **Multiple formats** | JPG, PNG, WEBP and TIFF brain scans |
| 🤖 **Vision-LLM analysis** | Powered by Claude Sonnet Vision |
| 📋 **Structured report** | Tumor verdict, confidence score, tumor characteristics, urgency level, clinical recommendations |
| 🔁 **Resilient API calls** | Automatic retry with exponential back-off when the API is overloaded |
| 🌙 **Clinical dark UI** | Clean, distraction-free interface |

## 🛠️ Tech stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask |
| AI model | Anthropic Claude Vision API |
| Image handling | Pillow (PIL) |
| Frontend | HTML, CSS, JavaScript |

## ⚡ Quick start

**Prerequisites:** Python 3.10+ and an [Anthropic API key](https://console.anthropic.com).

```bash
# 1. Clone the repository
git clone https://github.com/mahersheikhi/AI_NeuroScan.git
cd AI_NeuroScan

# 2. (Optional) create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add your API key
cp .env.example .env
# open .env and paste your Anthropic API key

# 5. Run the app
python app.py
```

Then open **http://localhost:5000** in your browser and upload a scan.

## 📁 Project structure

```
AI_NeuroScan/
├── app.py                                # Flask backend + Claude Vision API calls
├── templates/                            # HTML templates for the web UI
├── neuroscan_brain_tumor_detector.html   # Standalone frontend version
├── requirements.txt                      # Python dependencies
├── .env.example                          # Template for your API key
└── README.md
```

## 🔐 Privacy & security

- Your API key lives only in a local `.env` file, which is excluded from Git via `.gitignore`.
- Uploaded images are sent to the Anthropic API for analysis. **Do not upload real patient data** unless you have the legal basis, consent and agreements required (e.g. GDPR / HIPAA).

## 🗺️ Roadmap

- [ ] DICOM upload support
- [ ] Side-by-side image viewer with highlighted regions
- [ ] Exportable PDF report
- [ ] Evaluation against a labelled public dataset
- [ ] Docker setup for one-command deployment

## 👤 Author

**Maher Sheikhi Aboumasoudi**
Clinical Engineer & Medical Device Consultant · Munich, Germany

[Website](https://mahersheikhi.com) · [GitHub](https://github.com/mahersheikhi)

## 📄 Disclaimer

This software is provided for educational and research purposes only and has not been validated for clinical use. It must not be used to diagnose, treat or make decisions about any patient. Always consult a qualified radiologist or physician.
