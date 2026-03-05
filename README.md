# Clara AI Pipeline — Automated Agent Configuration

> Zero-cost automation pipeline that converts customer call transcripts into configured AI voice agent specifications.

## 🎯 What This Does

This pipeline automates the process of configuring **Clara Answers**, an AI voice receptionist for trades businesses. It takes raw call transcripts and produces structured, deploy-ready agent configurations.

```
Demo Call Transcript  ──→  Pipeline A  ──→  v1 Agent Config
                                                  │
Onboarding Call Transcript ──→  Pipeline B ──→  v2 Agent Config + Changelog
```

## 📁 Project Structure

```
├── scripts/
│   ├── pipeline.py              # Main orchestrator (run this!)
│   ├── extractor.py             # LLM-based transcript → structured JSON
│   ├── prompt_generator.py      # Account memo → Retell agent spec
│   ├── merger.py                # v1 memo + onboarding → v2 memo
│   ├── changelog_generator.py   # v2 changelog → markdown
│   ├── transcribe.py            # Audio → text via Gemini API
│   └── utils.py                 # Shared utilities
├── data/
│   ├── transcripts/
│   │   ├── demo/                # Demo call transcripts
│   │   └── onboarding/          # Onboarding call transcripts
│   └── mappings/                # Account mappings
├── outputs/
│   └── accounts/
│       └── bens_electric/
│           ├── v1/              # Demo-derived config
│           │   ├── account_memo.json
│           │   └── agent_spec.json
│           └── v2/              # Onboarding-refined config
│               ├── account_memo.json
│               └── agent_spec.json
├── changelog/
│   └── bens_electric_v1_to_v2.md
├── workflows/
│   └── clara_pipeline.json      # n8n workflow export
├── dashboard/
│   └── index.html               # Visual diff viewer (bonus)
├── .env                         # API keys (not committed)
├── .gitignore
└── README.md
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Google Gemini API key (free at [aistudio.google.com](https://aistudio.google.com/apikey))

### Setup

```bash
# 1. Clone the repo
git clone https://github.com/AnuragSaish23/clara-ai-pipeline.git
cd clara-ai-pipeline

# 2. Install dependencies
pip install google-genai python-dotenv pydantic requests

# 3. Create .env file
echo "GEMINI_API_KEY=your_key_here" > .env
```

### Run the Full Pipeline

```bash
# Process a single account end-to-end
python scripts/pipeline.py \
  --account-id bens_electric \
  --demo data/transcripts/demo/Ben_Electric_Demo.txt \
  --onboarding data/transcripts/onboarding/Ben_Electric_Onboarding.txt

# Or run individual pipelines
python scripts/pipeline.py --pipeline a --account-id bens_electric --demo data/transcripts/demo/Ben_Electric_Demo.txt --onboarding data/transcripts/onboarding/Ben_Electric_Onboarding.txt
python scripts/pipeline.py --pipeline b --account-id bens_electric --demo data/transcripts/demo/Ben_Electric_Demo.txt --onboarding data/transcripts/onboarding/Ben_Electric_Onboarding.txt
```

### Transcribe Audio (if needed)

```bash
python scripts/transcribe.py
```

### View the Dashboard

```bash
# From project root
python -m http.server 8080 --directory .
# Open http://localhost:8080/dashboard/
```

## 🔧 Pipeline Details

### Pipeline A: Demo Call → v1 Configuration
1. **Extractor** reads the demo transcript
2. Uses **Gemini API** (structured output mode) to extract business details into an `AccountMemo` schema
3. **Prompt Generator** converts the memo into a Retell-compatible agent spec with system prompt

### Pipeline B: Onboarding Call → v2 Configuration
1. Loads the **v1 memo** from Pipeline A
2. **Merger** sends both v1 memo + onboarding transcript to Gemini
3. Gemini returns an updated v2 memo with a **changelog** documenting every field change
4. **Prompt Generator** creates the v2 agent spec
5. **Changelog Generator** formats changes into readable markdown

## 📊 Output Formats

### Account Memo (JSON)
Contains: company name, business hours, services, emergency definitions, routing rules, transfer rules, integration constraints, call flow summaries.

### Agent Spec (JSON)
Contains: agent name, voice config, full system prompt, key variables, tool invocations, transfer/fallback protocols, version tag.

### Changelog (Markdown)
Documents every field that changed between v1 and v2, including old value, new value, and the reason for the change.

## 🛠️ Tech Stack

| Component | Tool | Cost |
|-----------|------|------|
| Language | Python 3 | Free |
| LLM | Google Gemini API (free tier) | Free |
| Transcription | Gemini API (audio input) | Free |
| Automation | n8n (self-hosted) | Free |
| Dashboard | Vanilla HTML/CSS/JS | Free |
| Version Control | Git + GitHub | Free |

**Total cost: $0**

## 📋 n8n Workflow

The `workflows/clara_pipeline.json` file can be imported into a self-hosted n8n instance. It mirrors the Python pipeline with visual nodes:

`Start → Read Demo → Extract Memo (Gemini) → Save v1 → Read Onboarding → Merge v2 (Gemini) → Save v2 + Changelog`

## 🧪 Testing

```bash
# Run Pipeline A only
python scripts/extractor.py

# Run Pipeline B only  
python scripts/merger.py

# Generate changelog
python scripts/changelog_generator.py

# Full end-to-end
python scripts/pipeline.py --account-id bens_electric \
  --demo data/transcripts/demo/Ben_Electric_Demo.txt \
  --onboarding data/transcripts/onboarding/Ben_Electric_Onboarding.txt
```

## 📝 License

This project was created as part of the Clara AI internship assignment.
