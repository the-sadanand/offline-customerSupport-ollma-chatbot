# 🛒 ShopSphere — Offline Customer Support Chatbot

> **Powered by Ollama + Llama 3.2 · Runs 100% locally · No data leaves your machine**

---

## Overview

This project builds a privacy-first customer support chatbot for a fictional e-commerce store **ShopSphere**. It runs entirely on your local hardware using [Ollama](https://ollama.com) to serve Meta's **Llama 3.2 (3B)** model — no API keys, no cloud, no data exposure.

The core engineering goal is to evaluate whether a small, locally hosted LLM is capable enough for real-world customer support scenarios, and to compare two fundamental prompting strategies:

| Strategy | Description |
|----------|-------------|
| **Zero-Shot** | Give the model a role and a question — no examples |
| **One-Shot** | Give the model a role, one worked example, then the question |

---

## Key Features

- **Fully offline** — uses Ollama's local REST API (`http://localhost:11434`)
- **20 real-world e-commerce queries** adapted from the [Ubuntu Dialogue Corpus](https://huggingface.co/datasets/rguo12/ubuntu_dialogue_corpus)
- **Side-by-side comparison** of zero-shot vs one-shot prompting
- **Structured Markdown evaluation log** with a 3-axis scoring rubric
- Clean, well-documented Python code with retry logic and error handling

---

## Quick Start

See **[setup.md](setup.md)** for the full step-by-step guide. TL;DR:

```bash
# 1. Install Ollama and pull the model
ollama pull llama3.2:3b

# 2. Create virtualenv and install deps
python3 -m venv venv && source venv/bin/activate
pip install requests datasets

# 3. Run the chatbot
python chatbot.py

# 4. Score responses in
open eval/results.md
```

---

## Project Structure

```
ollama-chatbot/
├── chatbot.py                   ← Main orchestration script
├── setup.md                     ← Environment setup guide
├── report.md                    ← Analysis & findings
├── README.md                    ← This file
├── prompts/
│   ├── zero_shot_template.txt   ← No-example prompt
│   └── one_shot_template.txt    ← Single-example prompt
└── eval/
    └── results.md               ← Auto-generated response + score log
```

---

## Architecture

```
chatbot.py  →  HTTP POST  →  Ollama Server  →  Llama 3.2  →  Response  →  eval/results.md
```

All components run on `localhost`. No network egress.

---

## Methodology

### Query Adaptation

Queries were sourced from the Ubuntu Dialogue Corpus (a large dataset of technical IRC support conversations) and rewritten to fit e-commerce scenarios. The adaptation preserves the intent and structure of the original query while replacing technical context with shopping context.

**Example:**
- **Original (Ubuntu):** *"My wifi driver is not working after the latest update."*
- **Adapted (ShopSphere):** *"My discount code is not working at checkout."*

### Scoring Rubric (1–5 per axis)

| Axis | 1 | 5 |
|------|---|---|
| **Relevance** | Off-topic | Directly addresses query |
| **Coherence** | Incoherent | Fluent, well-structured |
| **Helpfulness** | No useful action | Clear, actionable guidance |

---

## Key Findings

See **[report.md](report.md)** for the full analysis. Headline results:

- One-shot prompting consistently produced **more structured and on-brand** responses
- Zero-shot responses were occasionally too generic or lacked a clear call-to-action
- Llama 3.2 3B is **feasible for FAQ-style support** but struggles with multi-step account issues
- Main limitation: no access to real order/account data → responses are policy-level only

---

## Privacy Advantage

| Aspect | Cloud LLM | This Project |
|--------|-----------|-------------|
| Data leaves your network | ✅ Yes | ❌ No |
| GDPR / CCPA / DPDP risk | High | None |
| Ongoing API cost | Yes | Zero |
| Requires internet at runtime | Yes | No |

---

## Possible Extensions

- Integrate a **vector database** (e.g., ChromaDB) to retrieve real policy documents (RAG)
- Add a **Gradio or Streamlit UI** for a chat interface
- Compare with larger models: `llama3.2:7b`, `mistral:7b`, `phi3:mini`
- Stream responses for a real-time feel using `"stream": true` in the API payload

---

## License

MIT — free to use, modify, and distribute.
