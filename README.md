# 🛒 Dukaan Dost 

**Dukaan Dost** is a voice-first, multi-lingual assistant for Indian kirana shopkeepers. It combines real-time regional speech interaction, smart product alias lookups, and a safety-gated *Udhaar* (ledger) management system. 

---

## 🌟 Key Features

1. **Mobile-First 4-Tab Navigation:**
   * **Counter:** Real-time push-to-talk voice interface, editable transcripts, response cards, and pending entry confirmations.
   * **Multi-Vocal:** Regional product alias matching across 6 languages (Hindi, Hinglish, Marathi, Gujarati, Punjabi, English) with instant voice rate queries.
   * **Udhaar:** Customer credit ledger management, staged transaction forms, and WhatsApp balance reminder links.
   * **Safety:** In-depth documentation of offline privacy, confirmation gates, and fallback logic.
2. **Confirmation-Gated Ledger System:**
   * AI intent parsing **never** auto-commits entries to the database. All credit (`ADD_UDHAAR`) and payment (`RECORD_PAYMENT`) actions enter a *Pending Confirmation* queue.
   * Shopkeepers manually tap **Confirm & Save** to commit transactions, updating customer balances and daily metrics safely.
3. **Multi-Lingual & Ambiguity Resolution:**
   * Built-in multi-lingual parsing for regional names (e.g., *Kothimbir*, *Aloo*, *Batata*, *Gehu Atta/Lot*, *Gur/Gul*).
   * Interactive clarification flows for ambiguous voice inputs (e.g., prompting whether *"Dhaniya"* refers to fresh leaves or dry seeds).
4. **Zero-Key Local Fallback Guarantee:**
   * Works fully offline or without API keys by leveraging browser `SpeechRecognition` / Web Speech synthesis + local rule parsers.
   * When keys are supplied in `.env`, it seamlessly upgrades to cloud-based Wispr Flow STT and LLM intent parsing.

---

## 🚀 Quick Start Guide

### Prerequisites
* Python 3.9 or higher
* Pip (Python package manager)

### Option 1: Running Locally (VS Code / Terminal)

1. **Extract and navigate to the project directory:**
   ```bash
   cd dukaan-dost-python-upgraded
   ```

2. **(Optional) Create and activate a virtual environment:**
   * **Windows (Command Prompt):**
     ```cmd
     python -m venv .venv
     .venv\Scripts\activate.bat
     ```
   * **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install lightweight dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Launch the Flask application:**
   ```bash
   python app.py
   ```
   Open your browser and navigate to **`http://localhost:3000`** (or `http://127.0.0.1:3000`).

---

### Option 2: Running with Docker

```bash
docker compose up --build
```
Open **`http://localhost:3000`** in your browser.

---

## 🔑 Environment & API Key Configuration

Copy `.env.example` to create your custom `.env` file in the root folder:

```bash
cp .env.example .env
```

Edit `.env` to supply your API keys if available:

```env
# Wispr Flow API Key (Speech-to-Text)
WISPR_API_KEY=fl-your_actual_wispr_flow_api_key

# LLM Configuration (OpenAI, Groq, or Anthropic compatible endpoint)
LLM_API_KEY=sk-your_actual_llm_api_key
LLM_API_URL=https://api.openai.com/v1/chat/completions
LLM_MODEL=gpt-4o-mini
```

### Where to Obtain API Keys:
* **LLM Key (`LLM_API_KEY`):**
  * **Groq:** Sign in at [console.groq.com](https://console.groq.com), navigate to **API Keys**, and generate a key. Set `LLM_API_URL=https://api.groq.com/openai/v1/chat/completions`.
  * **OpenAI:** Sign in at [platform.openai.com](https://platform.openai.com/api-keys) and generate a secret key (`sk-...`).
* **Wispr Flow Key (`WISPR_API_KEY`):**
  * Wispr Flow Developer API (`platform-api.wisprflow.ai`) access is generated from [platform.wisprflow.ai](https://platform.wisprflow.ai).

> 💡 **Note:** If `.env` is left empty or keys are missing, the app automatically runs in **Zero-Key Local Mode**, ensuring 100% functionality and zero crash risks during demos.

---

## 📂 Project Structure

```text
Dukaan-Dost/
│
├── app.py                # Main Flask server, backend endpoints, & NLU rule parser
├── requirements.txt      # Python dependencies (Flask, Gunicorn)
├── .env.example          # Template for environment configuration
├── Dockerfile            # Container definition
├── docker-compose.yml    # Docker service layout (Port 3000)
└── templates/
    └── index.html        # Mobile-first 4-tab UI with Tailwind CSS & speech scripts
```

---

## 🛡️ Security & Privacy Core Principles

1. **Local-First Privacy:** Voice audio remains in the browser or inside the local Flask session. Financial ledgers are stored locally in memory or local storage.
2. **Manual DB Gate:** Structured intents (`ADD_UDHAAR`, `RECORD_PAYMENT`) require explicit manual confirmation before committing to customer balances.
3. **Number Sanitization:** Regex normalization (`extract_number`) strips spoken word phrases (e.g., *"paanch sau"*, *"500"*) to strict integers, protecting against injection attacks.

---

## 🛠️ API Reference

* `GET /api/state` — Retrieves global application state (today's totals, customer ledgers, pending actions, activity feed).
* `POST /api/parse` — Accepts `{ transcript, language }` and returns extracted intent, entities, and confidence.
* `POST /api/pending/stage` — Stages an unconfirmed credit or payment transaction into the pending queue.
* `POST /api/pending/confirm` — Commits a pending transaction to customer ledgers and daily totals.
* `POST /api/pending/reject` — Dismisses a staged transaction.
* `POST /api/reset` — Resets ledger data back to default demo data.
