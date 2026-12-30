<div align="center">

# Nexus CarClaim AI — Multimodal Insurance Claim Triage

A driver submits an accident report, up to three photos and a short description. Specialised agents read them, a **Corrective RAG agent** checks them against the insurance contract, and fixed rules route the claim to standard processing, a claims handler or an expert.

<img src="https://img.shields.io/badge/ESPRIT-Team_project-14B8A6?style=flat-square" alt="ESPRIT · Team project"> <img src="https://img.shields.io/badge/Python-0B2233?style=flat-square&logo=python&logoColor=5EEAD4" alt="Python"> <img src="https://img.shields.io/badge/Donut-0B2233?style=flat-square&logo=huggingface&logoColor=5EEAD4" alt="Donut"> <img src="https://img.shields.io/badge/YOLOv8--seg-0B2233?style=flat-square" alt="YOLOv8-seg"> <img src="https://img.shields.io/badge/Qwen2.5--VL-0B2233?style=flat-square" alt="Qwen2.5-VL"> <img src="https://img.shields.io/badge/BGE--M3-0B2233?style=flat-square" alt="BGE-M3"> <img src="https://img.shields.io/badge/BM25-0B2233?style=flat-square" alt="BM25"> <img src="https://img.shields.io/badge/ChromaDB-0B2233?style=flat-square" alt="ChromaDB"> <img src="https://img.shields.io/badge/Gemini-0B2233?style=flat-square&logo=googlegemini&logoColor=5EEAD4" alt="Gemini"> <img src="https://img.shields.io/badge/n8n-0B2233?style=flat-square&logo=n8n&logoColor=5EEAD4" alt="n8n"> <img src="https://img.shields.io/badge/Flask-0B2233?style=flat-square&logo=flask&logoColor=5EEAD4" alt="Flask"> <img src="https://img.shields.io/badge/Streamlit-0B2233?style=flat-square&logo=streamlit&logoColor=5EEAD4" alt="Streamlit">

<a href="https://youtu.be/6I13wFk5pX4"><img src="https://img.shields.io/badge/Watch_the_demo-FF0000?style=for-the-badge&logo=youtube&logoColor=white" alt="Watch the demo on YouTube"></a>

[Demo](#-demo) · [How it works](#how-it-works) · [My part](#my-part-the-corrective-rag-agent) · [Results](#results) · [Limits](#known-limits) · [Run it](#run-it) · [Layout](#repository-layout)

</div>

<p align="center"><img src="https://capsule-render.vercel.app/api?type=rect&color=0:06131F,50:14B8A6,100:34D399&height=3&section=header" width="100%" alt=""></p>

## 🎬 Demo

<a href="https://youtu.be/6I13wFk5pX4"><img src="docs/images/demo.gif" width="100%" alt="CarClaim AI demo: triage result, vision agent, verified citations, legal assistant"></a>

<details>
<summary><b>📸 Screenshots</b></summary>

<br>

| Triage result | Vision agent |
|---|---|
| <img src="docs/images/triage-result.jpg" alt="Triage result"> | <img src="docs/images/vision-agent.jpg" alt="Vision agent"> |
| **Coverage with verified citations** | **Legal assistant (Q&A)** |
| <img src="docs/images/rag-citations.jpg" alt="Verified citations"> | <img src="docs/images/legal-assistant.jpg" alt="Legal assistant"> |

</details>

## How it works

```mermaid
flowchart LR
    U[Streamlit app] --> N[n8n webhook]
    N --> A[Flask API]
    U -. direct mode .-> A
    A --> D["Document agent<br/>fine-tuned Donut, Gemini fallback"]
    A --> V["Vision agent<br/>YOLO-seg + Qwen2.5-VL"]
    D --> R["RAG agent<br/>BM25 + BGE-M3 + RRF"]
    V --> R
    R --> C["Cross-check + fixed routing rules"]
    C --> S[Standard processing]
    C --> H[Claims handler]
    C --> E[Expert review]
```

| Agent | Role |
|---|---|
| **Document** | Reads the accident report into 23 structured fields with a fine-tuned **Donut** model. Low-confidence reads fall back to Gemini and are flagged for review. |
| **Vision** | Finds damage with **YOLO-seg**, then **Qwen2.5-VL-3B** confirms or rejects each detection and describes it as validated JSON. |
| **RAG** | Finds the contract clauses that apply and returns a typed coverage status with checked citations. |
| **Orchestrator** | Compares the report with the photos (for example, rear impact declared but front damage visible) and routes the claim. **No LLM takes the routing decision.** |

The system assists a pre-triage. It never refuses a claim or triggers a payment.

## My part: the Corrective RAG agent

- **Layout-aware extraction** — the contract is an 88-page, two-column PDF. Reading it linearly mixes the ÉCO and CONFORT guarantees, so columns are extracted separately using block coordinates.
- **Hybrid retrieval** — BM25 and BGE-M3 rankings merged with Reciprocal Rank Fusion.
- **Corrective loop** — the agent rewrites the query, judges the passages and retries when the evidence is weak.
- **Verified citations** — every quote from the LLM must appear word for word in the contract, or it is rejected.
- **Typed output** — `couvert_probable`, `exclusion_possible`, `non_couvert_formule` or `non_determinable`.

## Results

| What was measured | Result |
|---|---|
| Donut on 50 held-out **synthetic** reports | **49 / 50** read correctly |
| Donut on degraded scans (3 images each) | noise 2/3 · rotation 0/3 · blur 0/3 · low resolution 0/3 |
| Retrieval with BGE-M3, fixed-size → per-article chunks | MRR **0.542 → 0.789**, Recall@5 0.833 → 0.944 |

<details>
<summary><b>Chunking strategies compared (BM25)</b></summary>

<br>

| Chunking | Hit@5 | MRR | Right plan at rank 1 |
|---|---|---|---|
| A · fixed size (80 passages) | 0.736 | **0.661** | — |
| B · per article (128 passages) | 0.755 | 0.637 | — |
| C · layout-aware (151 passages) | **0.811** | 0.625 | **0.857** |

Layout-aware chunks find the right clause more often and tell the two plans apart; fixed-size chunks rank slightly better.

<img src="docs/images/chunking-comparison.jpg" width="100%" alt="Comparison of the chunking strategies">

</details>

## Known limits

- In `orchestration_master.ipynb`, vision runs through a **placeholder adapter** that infers damage from the file name. The full YOLO + Qwen2.5-VL agent is in `agent_vision.ipynb` and still has to be wired into that notebook.
- Donut was trained on synthetic reports and is not robust to blurred, rotated or low-resolution scans.
- The vision agent has only had exploratory tests, so there is no global accuracy figure.
- The n8n expert and handler alerts are placeholders (`noOp` nodes).

## Run it

1. Open `notebooks/orchestration_master.ipynb` in Google Colab with a GPU. Add your Gemini key as `GEMINI_API_KEY`, then run every cell: the last one starts the Flask API and prints a public Cloudflare URL.
2. Start the interface and paste that URL followed by `/claim`:

```bash
pip install -r app/requirements.txt
streamlit run app/app_streamlit.py
```

3. Optional: import `workflow/workflow_n8n.json` into n8n and replace the two `http://localhost:5000` addresses with your API URL.

**Not in this repository:** the model weights, the training images, the insurance contract (third-party document) and the helper modules the orchestrator imports from Google Drive. Without them, the orchestrator uses its built-in fallbacks.

## Repository layout

```text
notebooks/   agent_document · agent_vision · agent_rag · orchestration_master
app/         Streamlit interface
workflow/    n8n workflow
docs/        test scenarios (French) and images
```

## Team

Advanced Deep Learning project, ESPRIT, 2026: Wissal Bahar, Wissem Bahar, Wiem Mhedhbi, Oussama Ouarghi, Mohamed Yassine Abidi, Rachid Traore.

<p align="center"><img src="https://capsule-render.vercel.app/api?type=rect&color=0:06131F,50:14B8A6,100:34D399&height=3&section=header" width="100%" alt=""></p>

<div align="center">

**Mohamed Yassine Abidi** — Data Science & AI Engineering student at ESPRIT

<a href="https://github.com/Yacineeeen"><img src="https://img.shields.io/badge/More_projects-0B2233?style=for-the-badge&logo=github&logoColor=5EEAD4" alt="More projects"></a>
<a href="https://www.linkedin.com/in/mohamed-yassine-abidi/"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn"></a>

</div>
