# Quickstart Guide — Exam Question Generator (Problem ID: C3)

Get the Streamlit app running locally in under 5 minutes. The app works in **offline mock mode** with no API key, so you can demo everything immediately.

---

## 1. Prerequisites

- Python 3.9+
- `pip` (or `uv`)

---

## 2. Install dependencies

From the project root:

```bash
python -m venv .venv
source .venv/bin/activate        # macOS/Linux
# .venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

---

## 3. Configure environment (optional)

Create a `.env` file at the project root. An **API key is optional** — the app runs in offline mock mode without one.

```bash
cp .env.example .env
```

Edit `.env` and add your key only if you want live LLM generation:

```ini
# .env (you control this file — never commit it)
LLM_API_KEY=nvapi-your_key_here
MODEL_NAME=nvidia/nemotron-3.5-lightning-30b-a3b
LLM_PROVIDER=nvidia   # openai | google | anthropic | nvidia
```

> **Security:** `.env` is excluded from version control. Only `.env.example` is tracked. Never paste real keys into docs, slides, or commit history.

---

## 4. Run the app

```bash
streamlit run app.py
```

Open the URL Streamlit prints (usually `http://localhost:8501`).

### What you'll see

| Tab | Purpose |
|-----|---------|
| **Live Generator & Auditor** | Configure course, topic, Bloom's level, marks, and mode in the sidebar. Click **Generate Question** to produce a question with an answer key, marking scheme, and a Reviewer audit (Bloom's alignment, answer accuracy, marks-sum validity, ambiguity). |
| **Prompt Evolution** | Read the full text of all four prompt files (`v1`, `v2`, `v3 generator`, `v3 reviewer`) side by side to see how constraints were layered. |
| **Evaluation Dashboard** | View `data/results/evaluation_report.csv` (comparative v1/v2/v3 scores) plus a bar chart of mean scores per mode. |

### Modes
- **v1 Baseline** — single-pass generation, no Reviewer.
- **v3 Generator + Reviewer Chain** — Generator drafts, Reviewer audits and revises if any check fails (recommended).
- **Offline Mock Mode** — deterministic fake responses; works with no API key and no network.

Toggle **Dark Mode / Light Mode** from the sidebar button.

---

## 5. Regenerate the evaluation report

The CSV at `data/results/evaluation_report.csv` is pre-populated. To regenerate it from scratch:

```bash
python src/evaluator.py --mock
```

Use `--mock` for offline. Drop `--mock` (and set `LLM_API_KEY` in `.env`) for live generation.

---

## 6. Export a generated question

From Tab 1, after generating a question, use the **Download JSON** or **Download Markdown** buttons to save the question, answer key, and marking scheme.

---

## 7. Troubleshooting

| Symptom | Fix |
|---------|-----|
| `streamlit: command not found` | Activate the venv first: `source .venv/bin/activate` |
| `ModuleNotFoundError: openai` | `pip install -r requirements.txt` |
| Live generation fails / empty response | App auto-falls back to mock mode. For live, set `LLM_API_KEY` in `.env` and disable Mock Mode toggle. |
| CSV not found in Tab 3 | Run `python src/evaluator.py --mock` to create it. |
| Dark/light toggle not reflecting | Click the sidebar theme button; the app reruns automatically. |

---

## 8. Project layout (relevant files)

```
app.py                 # Streamlit UI (3 tabs + dark/light theme)
src/pipeline.py        # run_pipeline (v1 / v3 modes)
src/evaluator.py       # run_evaluation (rubric scoring → CSV)
src/llm_client.py      # Multi-provider LLM client (mock + live providers)
schemas/exam_schema.py # Pydantic models + mark-sum validator
prompts/*.txt          # v1/v2/v3 generator/v3 reviewer prompt files
data/test_inputs.json  # 17 test cases across 6 courses
data/results/evaluation_report.csv  # Comparative evaluation results
.env.example           # Environment variable template (no secrets)
.env                   # Your local config (create this; never commit)
```

---

### Next steps for submission

- Feed `report.md` to Gemini to generate the final report PDF (named `TeamID_Batch.pdf`).
- Feed `slide_map.md` to Gemini to build the presentation slide deck.
- Fill in Team ID, member names/enrollment/phone, and contribution % in both documents before submission.
