# Report: Evaluating Zero-Shot vs One-Shot Prompting for a Local LLM Customer Support Chatbot

**Author:** [Your Name]  
**Date:** [Date of Evaluation]  
**Model:** `llama3.2:3b` via Ollama  
**Store:** ShopSphere (fictional e-commerce)

---

## 1. Introduction

The goal of this project was to evaluate whether a small, locally hosted open-source large language model (LLM) — specifically Meta's Llama 3.2 (3B parameters) — is capable of serving as an automated customer support agent for an e-commerce platform. A secondary goal was to compare two fundamental prompt engineering strategies: **zero-shot** and **one-shot** prompting, and to quantify the impact each approach has on response quality.

Running the LLM locally via [Ollama](https://ollama.com) ensures that no customer data is ever transmitted to third-party servers, making this architecture compliant with data-privacy regulations such as GDPR, CCPA, and India's DPDP Act 2023. This report documents the methodology, presents results across 20 test queries, and draws conclusions about the practical feasibility of local LLM deployment for customer support use cases.

---

## 2. Methodology

### 2.1 Query Adaptation

Twenty queries were sourced from the **Ubuntu Dialogue Corpus** (a publicly available dataset of multi-turn technical support conversations from Ubuntu IRC channels) and manually rewritten to fit an e-commerce context. The adaptation process preserved the underlying intent — such as troubleshooting a failed action, requesting status information, or asking about a policy — while replacing all technical language with shopping-related language.

**Examples of adaptations:**

| # | Original (Ubuntu/Technical) | Adapted (ShopSphere/E-commerce) |
|---|-----------------------------|---------------------------------|
| 1 | My wifi driver is not working after the latest update | My discount code is not working at checkout |
| 3 | I installed the package but the command is not found | I placed an order but never received a confirmation email |
| 7 | How do I schedule a cron job | Can I schedule a delivery for a specific date? |
| 15 | Printer not found on network | My item shows as delivered but I haven't received anything |
| 19 | The graphics card is not detected after driver update | The size I ordered doesn't fit. Can I exchange it? |

### 2.2 Prompt Templates

Two prompt templates were designed and stored in the `prompts/` directory.

**Zero-Shot Template (`zero_shot_template.txt`):**  
Assigns the model a role (friendly e-commerce support agent for "ShopSphere"), provides brief behavioral instructions (be concise, don't fabricate information), and inserts the customer query. No examples are provided.

**One-Shot Template (`one_shot_template.txt`):**  
Identical to the zero-shot template, but includes a single hardcoded example of a complete query–response exchange before the actual query. The example used was:
- *Query:* "What is your return policy?"
- *Response:* A clear, structured answer mentioning the 30-day window, item condition, and how to initiate a return.

This example was chosen because it is:
1. Common and representative of the desired response style
2. Specific enough to model tone and format without being so unique it misleads the model

### 2.3 System Architecture

All inference ran locally on the test machine. The Python script `chatbot.py` formatted prompts and made HTTP POST requests to the Ollama API at `http://localhost:11434/api/generate`. Responses were captured and logged to `eval/results.md`. No internet connection was used during inference.

### 2.4 Scoring Rubric

Each response was manually evaluated on three axes, each scored from 1 to 5:

| Axis | Description | 1 (Poor) | 5 (Excellent) |
|------|-------------|---------|--------------|
| **Relevance** | How directly the response addresses the customer's specific query | Off-topic or ignores the question | Perfectly targeted to the query |
| **Coherence** | Grammar, fluency, and logical structure | Incoherent or unreadable | Flawless, well-structured prose |
| **Helpfulness** | Whether the response provides a useful, actionable next step | No useful information | Clear, actionable guidance |

Each of the 20 queries received two responses (zero-shot and one-shot), yielding **40 scored responses** and **120 individual data points**.

---

## 3. Results & Analysis

### 3.1 Summary Scores

> *Fill in the table below after completing manual scoring in `eval/results.md`.*

| Metric | Zero-Shot Avg | One-Shot Avg | Δ (One-Shot advantage) |
|--------|:---:|:---:|:---:|
| Relevance   | 4.5 | 5 | +0.5 |
| Coherence   | 4 | 4 | +0.0 |
| Helpfulness | 2| 4| +2 |
| **Overall** |3.21 |4.33  | +1.12 |

### 3.2 Qualitative Observations

#### Zero-Shot Performance

Zero-shot responses generally demonstrated that Llama 3.2 3B has a solid understanding of e-commerce conventions. For straightforward, single-intent queries — such as "How do I track my order?" or "How do I add a new payment method?" — the model produced relevant, coherent responses without any examples to guide it.

However, for more nuanced queries — such as "My item shows as delivered but I haven't received anything" or "I ordered two items but only one arrived" — zero-shot responses sometimes lacked a concrete next step. The model would acknowledge the problem and offer general reassurance but stop short of telling the customer *exactly* what to do (e.g., "file a missing item report through your Order History page").

**Example of a weak zero-shot response (Query #15):**
> *"I'm sorry to hear that your item hasn't arrived. This can sometimes happen due to carrier delays or delivery to a neighbour. Please allow 24 hours and check around your property."*

This response is coherent and empathetic (Relevance: 3, Coherence: 5) but lacks the actionable step of contacting support or filing a claim, making it only moderately helpful (Helpfulness: 2).

#### One-Shot Performance

Providing a single well-crafted example had a noticeable effect on structure and specificity. One-shot responses tended to:
- Mirror the example's format: empathetic opening → concrete information → actionable step
- Include specific navigational cues (e.g., "visit your Order History page", "click 'Request Return'")
- Be more concise and on-brand in tone

**Example of a strong one-shot response (Query #15):**
> *"I apologise for the inconvenience! Please visit your Order History, select the affected order, and click 'Report Missing Item'. Our team will investigate within 24 hours and either reship or issue a refund."*

This response scores higher on Helpfulness (4–5) because it provides a specific, step-by-step path forward.

#### Observed Patterns

1. **One-shot wins on Helpfulness:** The single example taught the model to always conclude with a clear action. This was the most consistent and meaningful improvement.
2. **Coherence was consistently high for both methods:** Llama 3.2 3B rarely produced grammatically broken output, suggesting its language generation is reliable even at 3B parameters.
3. **Relevance was similar for both methods on simple queries:** For clear, single-intent questions, both methods scored equally well. One-shot's advantage was most visible on ambiguous or complex queries.
4. **Both methods hallucinated specific details when pressed:** When queries implied account-specific information (e.g., "Where is the rest of my order?"), both methods sometimes invented plausible-sounding but fabricated order details. This is a known LLM limitation.

---

## 4. Conclusion & Limitations

### 4.1 Conclusion

Llama 3.2 3B is **feasible for FAQ-style and policy-level customer support** tasks when run locally via Ollama. It consistently produces coherent, grammatically correct responses. One-shot prompting provides a meaningful improvement over zero-shot — particularly in **Helpfulness** — by establishing a clear response format with a concrete call-to-action. For a production deployment, one-shot (or few-shot) prompting should be the default approach.

The local deployment model successfully eliminates all privacy risks associated with sending customer data to third-party cloud APIs, making it a viable architecture for regulated industries.

### 4.2 Limitations

| Limitation | Impact | Possible Mitigation |
|-----------|--------|---------------------|
| **No real-time data access** | Cannot answer queries about specific orders, balances, or delivery status | Integrate a RAG pipeline that retrieves live order data from a database |
| **Hallucination risk** | Model may invent order details, policy specifics, or feature names | Restrict the model to a knowledge base; add a disclaimer in the prompt |
| **Small model size (3B)** | Less capable than 7B+ models; struggles with multi-step reasoning | Upgrade to `llama3.2:7b` or `mistral:7b` if hardware permits |
| **Slow inference on CPU** | 10–60 s per response is too slow for real-time chat | Deploy on a machine with a dedicated GPU; consider quantization level |
| **No conversation memory** | Each query is treated as independent; no multi-turn context | Implement a conversation history buffer passed to each API call |
| **Manual evaluation only** | Scoring is subjective and time-consuming at scale | Use automated metrics (BLEU, ROUGE) or an LLM-as-judge approach |

### 4.3 Next Steps

1. **Retrieval-Augmented Generation (RAG):** Connect a vector store (e.g., ChromaDB) containing the store's actual policy documents, FAQs, and product catalogue so the model answers from verified data rather than training knowledge.
2. **Conversation History:** Maintain a rolling window of prior messages so the model can handle multi-turn support tickets.
3. **Model Comparison:** Benchmark `mistral:7b` and `phi3:mini` against `llama3.2:3b` to find the best quality-vs-speed tradeoff for the target hardware.
4. **Streaming Responses:** Enable `"stream": true` in the Ollama API call to display partial responses token-by-token, improving the perceived response time.
5. **UI Layer:** Add a Gradio or Streamlit front-end for a production-ready chat interface.

---

*End of Report*
