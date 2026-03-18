"""
chatbot.py - Offline Customer Support Chatbot using Ollama + Llama 3.2
ShopSphere E-Commerce Support Bot
Compares Zero-Shot vs One-Shot prompting across 20 adapted e-commerce queries.
"""

import requests
import json
import os
import time
from datetime import datetime

# ─────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────
OLLAMA_ENDPOINT = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:3b"

PROMPTS_DIR = "prompts"
EVAL_DIR = "eval"
RESULTS_FILE = os.path.join(EVAL_DIR, "results.md")

ZERO_SHOT_TEMPLATE_PATH = os.path.join(PROMPTS_DIR, "zero_shot_template.txt")
ONE_SHOT_TEMPLATE_PATH  = os.path.join(PROMPTS_DIR, "one_shot_template.txt")

# ─────────────────────────────────────────────
# 20 ADAPTED E-COMMERCE QUERIES
# (Originally sourced from Ubuntu Dialogue Corpus, adapted to e-commerce context)
# ─────────────────────────────────────────────
QUERIES = [
    # 1  – Ubuntu: "wifi driver not working after update"
    "My discount code is not working at checkout. It says invalid but it was sent to me today.",

    # 2  – Ubuntu: "how do I check server logs"
    "How do I track the shipping status of my recent order?",

    # 3  – Ubuntu: "installed package but command not found"
    "I placed an order but never received a confirmation email. How do I check if it went through?",

    # 4  – Ubuntu: "screen resolution keeps resetting after reboot"
    "My account keeps logging me out every time I close the browser. How do I stay signed in?",

    # 5  – Ubuntu: "how to mount a USB drive"
    "How do I add a new payment method to my account?",

    # 6  – Ubuntu: "can't connect to internet after fresh install"
    "I cannot complete my purchase. The payment page keeps failing. What should I do?",

    # 7  – Ubuntu: "how to schedule a cron job"
    "Can I schedule a delivery for a specific date instead of getting the fastest shipping?",

    # 8  – Ubuntu: "how to copy files between directories"
    "How do I move an item from my wishlist to my cart?",

    # 9  – Ubuntu: "system freezes randomly"
    "My app keeps crashing whenever I try to view my order history. How do I fix this?",

    # 10 – Ubuntu: "how to update software packages"
    "How do I update my shipping address after placing an order?",

    # 11 – Ubuntu: "file permissions denied"
    "I'm getting an error saying I don't have permission to leave a review. Why?",

    # 12 – Ubuntu: "how to change default browser"
    "How do I change the email address associated with my ShopSphere account?",

    # 13 – Ubuntu: "installed new RAM but not recognized"
    "I bought a gift card but the balance isn't showing up in my account.",

    # 14 – Ubuntu: "how to set up SSH keys"
    "How do I set up two-factor authentication to make my account more secure?",

    # 15 – Ubuntu: "printer not found on network"
    "My item shows as delivered but I haven't received anything. What do I do?",

    # 16 – Ubuntu: "how to check disk space"
    "How can I see all my past orders and download receipts?",

    # 17 – Ubuntu: "uninstall program completely"
    "How do I cancel my ShopSphere Plus subscription?",

    # 18 – Ubuntu: "dual boot not showing second OS"
    "I ordered two items together but only one arrived. Where is the rest of my order?",

    # 19 – Ubuntu: "graphics card not detected after driver update"
    "The size I ordered doesn't fit. Can I exchange it for a different size instead of doing a full return?",

    # 20 – Ubuntu: "process using too much CPU"
    "Why is the ShopSphere website running so slowly for me? Is there an ongoing issue?",
]

# ─────────────────────────────────────────────
# FUNCTIONS
# ─────────────────────────────────────────────

def load_template(path: str) -> str:
    """Load a prompt template from a .txt file."""
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def build_prompt(template: str, query: str) -> str:
    """Insert the customer query into the prompt template."""
    return template.replace("{query}", query)


def query_ollama(prompt: str, retries: int = 2) -> str:
    """
    Send a prompt to the local Ollama API and return the generated response.
    Retries up to `retries` times on failure.
    """
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,  # Return full response at once
    }

    for attempt in range(1, retries + 2):
        try:
            response = requests.post(
                OLLAMA_ENDPOINT,
                json=payload,
                timeout=120,  # 2-minute timeout for slow hardware
            )
            response.raise_for_status()
            data = json.loads(response.text)
            return data.get("response", "").strip()

        except requests.exceptions.ConnectionError:
            print(f"  [ERROR] Cannot connect to Ollama. Is it running? (attempt {attempt})")
            if attempt <= retries:
                print("  Retrying in 3 seconds...")
                time.sleep(3)

        except requests.exceptions.Timeout:
            print(f"  [ERROR] Request timed out (attempt {attempt}).")
            if attempt <= retries:
                time.sleep(3)

        except requests.exceptions.RequestException as e:
            print(f"  [ERROR] Request failed: {e}")
            break

    return "Error: Could not get a response from the model."


def escape_md(text: str) -> str:
    """Escape pipe characters to avoid breaking markdown tables."""
    return text.replace("|", "\\|").replace("\n", " ").strip()


def write_results(results: list) -> None:
    """Write all query results to eval/results.md as a Markdown table."""
    os.makedirs(EVAL_DIR, exist_ok=True)

    with open(RESULTS_FILE, "w", encoding="utf-8") as f:
        # Header
        f.write("# ShopSphere Chatbot Evaluation Results\n\n")
        f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  \n")
        f.write(f"**Model:** `{MODEL_NAME}`  \n")
        f.write(f"**Queries evaluated:** {len(QUERIES)}  \n\n")

        # Scoring rubric
        f.write("---\n\n## Scoring Rubric\n\n")
        f.write("| Score | Relevance | Coherence | Helpfulness |\n")
        f.write("|-------|-----------|-----------|-------------|\n")
        f.write("| 1 | Completely off-topic | Incoherent / unreadable | No useful information |\n")
        f.write("| 2 | Barely related | Many errors, hard to follow | Vague, no action |\n")
        f.write("| 3 | Partially addresses the query | Mostly clear, minor issues | Somewhat helpful |\n")
        f.write("| 4 | Addresses the query well | Clear and readable | Helpful with minor gaps |\n")
        f.write("| 5 | Perfectly on-point | Flawless grammar and flow | Very helpful, actionable |\n\n")

        f.write("---\n\n## Results Table\n\n")
        f.write("> **Instructions:** Fill in the `Relevance`, `Coherence`, and `Helpfulness` columns ")
        f.write("after reviewing each response. Scores are 1–5.\n\n")

        # Table header
        f.write("| # | Customer Query | Prompting Method | Response | Relevance (1-5) | Coherence (1-5) | Helpfulness (1-5) |\n")
        f.write("|---|----------------|-----------------|----------|:-:|:-:|:-:|\n")

        # Table rows
        for r in results:
            q_num  = r["query_num"]
            query  = escape_md(r["query"])
            zs_res = escape_md(r["zero_shot_response"])
            os_res = escape_md(r["one_shot_response"])

            f.write(f"| {q_num} | {query} | Zero-Shot | {zs_res} | | | |\n")
            f.write(f"| {q_num} | {query} | One-Shot  | {os_res} | | | |\n")

        f.write("\n---\n\n## Summary Statistics\n\n")
        f.write("*Fill in after completing manual scoring above.*\n\n")
        f.write("| Metric | Zero-Shot Avg | One-Shot Avg |\n")
        f.write("|--------|:---:|:---:|\n")
        f.write("| Relevance   | — | — |\n")
        f.write("| Coherence   | — | — |\n")
        f.write("| Helpfulness | — | — |\n")
        f.write("| **Overall** | — | — |\n")

    print(f"\n✅  Results written to {RESULTS_FILE}")


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

def main():
    print("=" * 60)
    print("  ShopSphere Offline Customer Support Chatbot")
    print(f"  Model : {MODEL_NAME}")
    print(f"  Queries: {len(QUERIES)}")
    print("=" * 60)

    # Load templates
    try:
        zero_shot_template = load_template(ZERO_SHOT_TEMPLATE_PATH)
        one_shot_template  = load_template(ONE_SHOT_TEMPLATE_PATH)
    except FileNotFoundError as e:
        print(f"[FATAL] Template file not found: {e}")
        return

    results = []

    for i, query in enumerate(QUERIES, start=1):
        print(f"\n[{i:02d}/{len(QUERIES)}] Query: {query[:70]}...")

        # --- Zero-Shot ---
        print("  ➤ Zero-Shot ...", end=" ", flush=True)
        zs_prompt   = build_prompt(zero_shot_template, query)
        zs_response = query_ollama(zs_prompt)
        print("done.")

        # --- One-Shot ---
        print("  ➤ One-Shot  ...", end=" ", flush=True)
        os_prompt   = build_prompt(one_shot_template, query)
        os_response = query_ollama(os_prompt)
        print("done.")

        results.append({
            "query_num":          i,
            "query":              query,
            "zero_shot_response": zs_response,
            "one_shot_response":  os_response,
        })

        # Brief progress preview
        print(f"  ZS ↦ {zs_response[:100]}...")
        print(f"  OS ↦ {os_response[:100]}...")

    # Write everything to results.md
    write_results(results)
    print("\n🎉  All queries processed. Open eval/results.md to score the responses.")


if __name__ == "__main__":
    main()
