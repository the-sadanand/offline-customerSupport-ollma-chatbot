# Setup & Run Guide

> **Platform support:** macOS · Windows · Linux  
> **Python version required:** 3.9 or higher

---

## Step 1 — Install Ollama

| OS | Instructions |
|----|-------------|
| **macOS** | Download the `.dmg` from [ollama.com](https://ollama.com) and drag it to Applications |
| **Windows** | Download the `.exe` installer from [ollama.com](https://ollama.com) and run it |
| **Linux** | Run `curl -fsSL https://ollama.com/install.sh \| sh` in your terminal |

Verify installation:

```bash
ollama --version
```

You should see a version number like `ollama version 0.x.x`.

---

## Step 2 — Pull the Llama 3.2 Model

This downloads the ~2 GB quantized model weights. Requires a one-time internet connection.

```bash
ollama pull llama3.2:3b
```

**Optional:** Test the model interactively:

```bash
ollama run llama3.2:3b
# Type a message and press Enter. Type /bye to exit.
```

---

## Step 3 — Start the Ollama Server

Ollama runs as a background service automatically on macOS and Windows after installation. On Linux, start it manually:

```bash
ollama serve
```

Confirm it is running by visiting `http://localhost:11434` in your browser — you should see `Ollama is running`.

---

## Step 4 — Clone / Download the Project

```bash
git clone https://github.com/<your-username>/ollama-chatbot.git
cd ollama-chatbot
```

Or simply unzip the downloaded archive and `cd` into the folder.

---

## Step 5 — Create a Python Virtual Environment

```bash
# macOS / Linux
python3 -m venv venv
source venv/bin/activate

# Windows (Command Prompt)
python -m venv venv
venv\Scripts\activate
```

---

## Step 6 — Install Python Dependencies

```bash
pip install requests datasets
```

| Package | Purpose |
|---------|---------|
| `requests` | HTTP client for talking to the Ollama REST API |
| `datasets` | Access the Ubuntu Dialogue Corpus (used for query inspiration) |

---

## Step 7 — Run the Chatbot

Make sure your virtual environment is active and Ollama is running, then:

```bash
python chatbot.py
```

The script will:
1. Load both prompt templates from `prompts/`
2. Send each of the 20 e-commerce queries to `llama3.2:3b` — once with the zero-shot template, once with the one-shot template
3. Write all responses to `eval/results.md`

Expected runtime: **5–20 minutes** depending on your hardware (CPU vs GPU).

---

## Step 8 — Score the Responses

Open `eval/results.md` and fill in the empty scoring columns (`Relevance`, `Coherence`, `Helpfulness`) for every row using the 1–5 rubric defined at the top of the file.

---

## Project File Structure

```
ollama-chatbot/
├── chatbot.py                  ← Main script
├── README.md                   ← Project overview
├── setup.md                    ← This file
├── report.md                   ← Analysis report
├── prompts/
│   ├── zero_shot_template.txt  ← Zero-shot prompt template
│   └── one_shot_template.txt   ← One-shot prompt template
└── eval/
    └── results.md              ← Generated after running chatbot.py
```

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `Connection refused` on port 11434 | Ollama is not running. Start it with `ollama serve` (Linux) or open the Ollama app (macOS/Windows) |
| `model not found` error | Run `ollama pull llama3.2:3b` first |
| Responses are very slow | Normal on CPU-only machines. Each query takes 10–60 s. Use a machine with a dedicated GPU for faster inference |
| `ModuleNotFoundError: requests` | Run `pip install requests datasets` inside your virtual environment |
