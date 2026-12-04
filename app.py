"""Streamlit UI for the Exam Question Generator with Quality Check — modern, interactive edition."""

import json
import os
import sys

import streamlit as st

# Ensure src/ is importable when running `streamlit run app.py` from project root
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.pipeline import run_pipeline  # noqa: E402


st.set_page_config(
    page_title="Exam Question Generator",
    page_icon=":memo:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------- dark/light mode
if "theme" not in st.session_state:
    st.session_state["theme"] = "light"


def theme_css(theme: str) -> str:
    """Return CSS with a light or dark palette via CSS variables."""
    if theme == "dark":
        bg, card, border, text, muted = "#0f172a", "#1e293b", "#334155", "#f1f5f9", "#94a3b8"
        primary, primary_hover = "#6366f1", "#4f46e5"
        answer_bg, answer_border = "#1e1b4b", "#4338ca"
    else:
        bg, card, border, text, muted = "#f8fafc", "#ffffff", "#e2e8f0", "#0f172a", "#64748b"
        primary, primary_hover = "#4f46e5", "#4338ca"
        answer_bg, answer_border = "#f0f9ff", "#bae6fd"

    return f"""
<style>
:root{{
  --primary:{primary};
  --primary-hover:{primary_hover};
  --success:#10b981;
  --danger:#ef4444;
  --warning:#f59e0b;
  --bg:{bg};
  --card:{card};
  --border:{border};
  --text:{text};
  --muted:{muted};
}}
html {{ color-scheme: {theme}; }}
body {{ background: var(--bg); color: var(--text); }}
[data-testid="stAppViewContainer"] {{ background: var(--bg); }}
[data-testid="stSidebar"] {{ background: var(--card); }}

/* hide streamlit chrome */
#MainMenu {{visibility: hidden;}}
footer {{visibility: hidden;}}
header {{visibility: hidden;}}
.stDeployButton {{display: none;}}

/* --- app shell --- */
.block-container{{
  padding-top: 1.5rem;
  padding-bottom: 3rem;
  max-width: 1200px;
  background: var(--bg);
}}

/* --- typography --- */
h1, h2, h3 {{color: var(--text); letter-spacing: -0.02em;}}
.app-title{{
  font-size: 2rem;
  font-weight: 800;
  letter-spacing: -0.03em;
  margin: 0 0 0.25rem 0;
  background: linear-gradient(135deg, var(--primary) 0%, #7c3aed 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}}
.app-subtitle{{
  color: var(--muted);
  font-size: 0.95rem;
  margin: 0 0 1.5rem 0;
}}
p, span, div {{ color: var(--text); }}
.label, .stCaption, caption {{ color: var(--muted); }}

/* --- cards --- */
.card{{
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 1.25rem 1.5rem;
  margin-bottom: 1rem;
  box-shadow: 0 1px 3px rgba(0,0,0,0.04);
  transition: box-shadow 0.2s ease, border-color 0.2s ease;
}}
.card:hover{{
  box-shadow: 0 8px 24px rgba(0,0,0,0.06);
  border-color: var(--primary);
}}
.card-title{{
  font-size: 0.85rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--muted);
  margin: 0 0 0.75rem 0;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}}

/* --- badges --- */
.badge{{
  display: inline-block;
  padding: 0.2rem 0.65rem;
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}}
.badge-pass{{background:#dcfce7; color:#15803d; border:1px solid #86efac;}}
.badge-fail{{background:#fee2e2; color:#b91c1c; border:1px solid #fca5a5;}}
.badge-info{{background:#dbeafe; color:#1d4ed8; border:1px solid #bfdbfe;}}

/* --- metrics --- */
.metric-card{{
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 1rem;
  text-align: center;
  transition: transform 0.15s ease;
}}
.metric-card:hover{{transform: translateY(-2px);}}
.metric-value{{font-size: 1.5rem; font-weight: 800; color: var(--text);}}
.metric-label{{font-size: 0.75rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.05em;}}

/* --- buttons --- */
.stButton > button{{
  background: var(--primary);
  color: white;
  border: none;
  border-radius: 8px;
  padding: 0.6rem 1.5rem;
  font-weight: 700;
  font-size: 0.95rem;
  width: 100%;
  transition: background 0.2s ease, transform 0.1s ease;
}}
.stButton > button:hover{{background: var(--primary-hover);}}
.stButton > button:active{{transform: scale(0.98);}}

/* --- tabs --- */
.stTabs [data-baseweb="tab-list"]{{gap: 0.5rem;}}
.stTabs [data-baseweb="tab"]{{
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: 8px 8px 0 0;
  color: var(--muted);
  font-weight: 600;
  padding: 0.6rem 1.25rem;
}}
.stTabs [aria-selected="true"]{{
  background: var(--primary);
  color: white;
  border-color: var(--primary);
}}

/* --- sidebar --- */
section[data-testid="stSidebar"] .stSelectbox > div > div,
section[data-testid="stSidebar"] .stNumberInput > div > div,
section[data-testid="stSidebar"] .stTextInput > div > div{{
  border-radius: 8px;
  background: var(--card);
  color: var(--text);
  border: 1px solid var(--border);
}}
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] .stMarkdown p,
section[data-testid="stSidebar"] .stCaption{{
  color: var(--text);
}}
.stSidebar h2, .stSidebar h3, .stSidebar h4 {{ color: var(--text); }}

/* widget labels everywhere */
.stSelectbox label, .stNumberInput label, .stTextInput label,
.stRadio label, .stToggle label, .stSlider label{{
  color: var(--text) !important;
  font-weight: 600;
}}
.stSelectbox > div > div > div,
.stSelectbox [data-baseweb="select"] span,
.stNumberInput input, .stTextInput input{{
  color: var(--text) !important;
  background: var(--card) !important;
}}

/* dropdown menu items (open list) */
.stSelectbox [data-baseweb="menu"] {{
  background: var(--card) !important;
  border: 1px solid var(--border) !important;
}}
.stSelectbox [data-baseweb="menu"] li {{
  background: var(--card) !important;
}}
.stSelectbox [data-baseweb="menu"] li span {{
  color: var(--text) !important;
}}
.stSelectbox [data-baseweb="menu"] li[aria-selected="true"] {{
  background: var(--primary) !important;
}}
.stSelectbox [data-baseweb="menu"] li[aria-selected="true"] span {{
  color: white !important;
}}
.stSelectbox [data-baseweb="menu"] li:hover {{
  background: var(--border) !important;
}}
.stSelectbox [data-baseweb="menu"] li:hover span {{
  color: var(--text) !important;
}}

/* --- markdown question styling --- */
.question-text{{
  font-size: 1.15rem;
  line-height: 1.6;
  color: var(--text);
  padding: 1rem 1.25rem;
  background: var(--card);
  border: 1px solid var(--border);
  border-left: 4px solid var(--primary);
  border-radius: 8px;
  margin: 0.5rem 0;
}}
.question-text * {{ color: var(--text); }}
.answer-key{{
  background: {answer_bg};
  border: 1px solid {answer_border};
  border-radius: 8px;
  padding: 1rem 1.25rem;
  color: var(--text);
}}
.mark-table{{width: 100%; border-collapse: collapse; margin-top: 0.5rem;}}
.mark-table th{{
  text-align: left; font-size: 0.8rem; color: var(--muted);
  border-bottom: 2px solid var(--border); padding: 0.5rem 0.75rem;
}}
.mark-table td{{
  border-bottom: 1px solid var(--border); padding: 0.5rem 0.75rem; font-size: 0.95rem; color: var(--text);
}}
.mark-total{{font-weight: 800; color: var(--primary);}}

/* --- reactive status strip --- */
.status-strip{{
  display: flex; gap: 0.75rem; margin-top: 1rem; flex-wrap: wrap;
}}
.status-item{{
  flex: 1; min-width: 150px;
  background: var(--card); border: 1px solid var(--border);
  border-radius: 10px; padding: 0.85rem 1rem;
}}
.status-item .label{{font-size: 0.75rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em;}}
.status-item .value{{font-size: 1.1rem; font-weight: 800; margin-top: 0.25rem; color: var(--text);}}
</style>
""".strip()


st.markdown(theme_css(st.session_state["theme"]), unsafe_allow_html=True)

# ---------------------------------------------------------------- course data
COURSE_TOPICS = {
    "Operating Systems": [
        "Process states", "Deadlock prevention", "Banker's algorithm",
        "Thrashing diagnosis", "Scheduling algorithm comparison",
    ],
    "Database Management Systems": [
        "Normal forms", "ACID properties", "Query optimization",
        "Deadlock detection", "Schema design",
    ],
    "Computer Networks": [
        "TCP/IP layers", "Congestion control", "Subnetting",
    ],
    "Design & Analysis of Algorithms": [
        "Algorithm selection",
    ],
    "Prompt Engineering": [
        "Prompt chain design",
    ],
}

COURSE_SUBTOPICS = {
    "Operating Systems": "Deadlock avoidance, resource allocation",
    "Database Management Systems": "Transactions, normalization, indexes",
    "Computer Networks": "Routing, congestion, addressing",
    "Design & Analysis of Algorithms": "Time complexity, algorithm design",
    "Prompt Engineering": "Prompt chaining, few-shot, CoT",
}

# ---------------------------------------------------------------- session state
if "result" not in st.session_state:
    st.session_state["result"] = None
if "mode" not in st.session_state:
    st.session_state["mode"] = "v3"
if "_last_inputs" not in st.session_state:
    st.session_state["_last_inputs"] = None

# ---------------------------------------------------------------- header
st.markdown('<div class="app-title">Exam Question Generator</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="app-subtitle">Multi-step prompt chaining (Generator &rarr; Reviewer) with Bloom&#8217;s Taxonomy alignment &amp; rubric-based quality assurance</div>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.markdown("### Configuration")
    course = st.selectbox("Course", list(COURSE_TOPICS.keys()), index=0)
    topic = st.selectbox("Syllabus Topic", COURSE_TOPICS[course], index=0)
    default_subtopics = COURSE_SUBTOPICS.get(course, "")
    subtopics = st.text_input("Sub-topics / Context", value=default_subtopics)
    bloom_level = st.selectbox(
        "Bloom's Level",
        ["Remember", "Understand", "Apply", "Analyze", "Evaluate", "Create"],
        index=2,
    )
    question_type = st.selectbox(
        "Question Type",
        ["MCQ", "Short Answer", "Analytical/Numerical", "Case Study"],
        index=2,
    )
    marks = st.number_input("Max Marks", min_value=1, max_value=50, value=10, step=1)
    mode = st.radio("Mode", ["v1 Baseline", "v3 Generator + Reviewer Chain"], index=1)
    use_mock = st.toggle("Offline Mock Mode (no API key)", value=True)
    st.divider()
    theme_label = "🌙 Dark Mode" if st.session_state["theme"] == "light" else "☀️ Light Mode"
    if st.button(theme_label, use_container_width=True):
        st.session_state["theme"] = "dark" if st.session_state["theme"] == "light" else "light"
        st.rerun()
    st.caption("Add `LLM_API_KEY` to `.env` and disable Mock Mode for live generation.")

generate = st.button("Generate Question", type="primary", use_container_width=True)

# ---------------------------------------------------------------- tabs
tab_gen, tab_prompts, tab_eval = st.tabs([
    "Live Generator & Auditor",
    "Prompt Evolution",
    "Evaluation Dashboard",
])

# ---------------------------------------------------------------- Tab 1
with tab_gen:
    current_inputs = (course, topic, subtopics, bloom_level, question_type, marks, mode, use_mock)
    if generate or st.session_state["_last_inputs"] != current_inputs:
        st.session_state["_last_inputs"] = current_inputs
        if not topic:
            st.error("Please select a syllabus topic.")
        else:
            pipeline_mode = "v1" if mode == "v1 Baseline" else "v3"
            with st.spinner("Generating question..."):
                try:
                    result = run_pipeline(
                        mode=pipeline_mode,
                        topic=topic,
                        bloom_level=bloom_level,
                        marks=float(marks),
                        course=course,
                        subtopics=subtopics,
                        use_mock=use_mock,
                    )
                    st.session_state["result"] = result
                    st.session_state["mode"] = pipeline_mode
                    st.toast("Question generated successfully!", icon="✅")
                except Exception as exc:  # noqa: BLE001
                    if not use_mock:
                        # Live API failed — fall back to offline mock so the UI stays usable.
                        st.warning(
                            "Live generation failed (NVIDIA API unreachable / malformed response). "
                            "Falling back to offline mock mode."
                        )
                        try:
                            result = run_pipeline(
                                mode=pipeline_mode,
                                topic=topic,
                                bloom_level=bloom_level,
                                marks=float(marks),
                                course=course,
                                subtopics=subtopics,
                                use_mock=True,
                            )
                            st.session_state["result"] = result
                            st.session_state["mode"] = pipeline_mode
                            st.toast("Generated with mock fallback.", icon="⚠️")
                        except Exception as exc2:  # noqa: BLE001
                            st.error(f"Generation failed: {exc2}")
                            st.session_state["result"] = None
                    else:
                        st.error(f"Generation failed: {exc}")
                        st.session_state["result"] = None

    if st.session_state["result"]:
        result = st.session_state["result"]
        draft = result["initial_draft"]
        audit = result["audit"]
        final = result["final_output"]

        st.divider()

        # --- status strip (reactive badges) ---
        b1 = "PASS" if audit["bloom_alignment_pass"] else "FAIL"
        b2 = "PASS" if audit["answer_accuracy_pass"] else "FAIL"
        b3 = "PASS" if audit["marks_sum_valid"] else "FAIL"
        c1, c2, c3 = st.columns(3)
        with c1:
            cls = "badge-pass" if b1 == "PASS" else "badge-fail"
            st.markdown(
                f'<div class="status-item"><div class="label">Bloom&#8217;s Alignment</div>'
                f'<span class="badge {cls}">{b1}</span></div>',
                unsafe_allow_html=True,
            )
        with c2:
            cls = "badge-pass" if b2 == "PASS" else "badge-fail"
            st.markdown(
                f'<div class="status-item"><div class="label">Answer Accuracy</div>'
                f'<span class="badge {cls}">{b2}</span></div>',
                unsafe_allow_html=True,
            )
        with c3:
            cls = "badge-pass" if b3 == "PASS" else "badge-fail"
            st.markdown(
                f'<div class="status-item"><div class="label">Marks Sum Valid</div>'
                f'<span class="badge {cls}">{b3}</span></div>',
                unsafe_allow_html=True,
            )

        if audit.get("ambiguity_issues"):
            st.warning("Ambiguity issues detected: " + "; ".join(audit["ambiguity_issues"]))
        else:
            st.info("No ambiguity issues detected.")
        st.caption(f"Revision applied: {audit.get('revision_applied', False)}")

        st.markdown("---")

        # --- initial draft card ---
        st.markdown('<div class="card"><div class="card-title">Initial Draft</div>', unsafe_allow_html=True)
        st.json(draft)
        st.markdown('</div>', unsafe_allow_html=True)

        # --- final output ---
        st.markdown('<div class="card"><div class="card-title">Final Approved Question</div>', unsafe_allow_html=True)

        st.markdown(
            f'<div class="question-text">{final["question_text"]}</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f'<div style="margin-top:0.5rem;"><span style="color:var(--muted);font-size:0.85rem;">Bloom&#8217;s Level:</span> '
            f'<strong>{final["bloom_level_target"]}</strong> &nbsp;|&nbsp; '
            f'<span style="color:var(--muted);font-size:0.85rem;">Verb:</span> '
            f'<strong>{final["cognitive_verb_used"]}</strong></div>',
            unsafe_allow_html=True,
        )

        st.markdown("**Answer Key:**")
        st.markdown(
            f'<div class="answer-key">{final["answer_key"]}</div>',
            unsafe_allow_html=True,
        )

        st.markdown("**Marking Scheme:**")
        total = 0.0
        rows = ""
        for step in final["marking_scheme"]:
            rows += (
                f"<tr><td>{step['step_number']}</td>"
                f"<td>{step['criterion']}</td>"
                f"<td style='text-align:right;font-variant-numeric:tabular-nums;'>{step['marks']}</td></tr>"
            )
            total += step["marks"]
        st.markdown(
            f'<table class="mark-table">'
            f"<thead><tr><th>Step</th><th>Criterion</th><th>Marks</th></tr></thead>"
            f"<tbody>{rows}</tbody>"
            f"<tfoot><tr><th>Total</th><th></th><th class='mark-total'>{total}</th></tr></tfoot>"
            f"</table>",
            unsafe_allow_html=True,
        )
        st.caption(f"Target: {final['total_marks']} marks")

        st.markdown('</div>', unsafe_allow_html=True)

        # --- downloads ---
        st.markdown("### Export")
        col_dl1, col_dl2 = st.columns(2)
        with col_dl1:
            st.download_button(
                "Download JSON",
                data=json.dumps(result, indent=2),
                file_name="exam_question.json",
                mime="application/json",
                use_container_width=True,
            )
        with col_dl2:
            md = (
                f"# Exam Question\n\n"
                f"**Question:** {final['question_text']}\n\n"
                f"**Bloom's Level:** {final['bloom_level_target']}\n\n"
                f"**Verb:** {final['cognitive_verb_used']}\n\n"
                f"**Answer Key:** {final['answer_key']}\n\n"
                f"**Marking Scheme:**\n"
                + "\n".join(f"{s['step_number']}. {s['criterion']} — {s['marks']} marks" for s in final["marking_scheme"])
                + f"\n\n**Total:** {final['total_marks']} marks\n"
            )
            st.download_button(
                "Download Markdown",
                data=md,
                file_name="exam_question.md",
                mime="text/markdown",
                use_container_width=True,
            )
    else:
        # empty state
        st.markdown(
            '<div class="card" style="text-align:center;padding:3rem 1rem;">'
            '<div style="font-size:2.5rem;margin-bottom:1rem;">❓</div>'
            '<div class="card-title">Ready to generate</div>'
            '<p style="color:var(--muted);margin:0;">Configure your question in the sidebar and click <strong>Generate Question</strong>.</p>'
            '</div>',
            unsafe_allow_html=True,
        )

# ---------------------------------------------------------------- Tab 2
with tab_prompts:
    st.markdown("### Prompt Evolution & Diff Viewer")
    st.caption("See how constraints were layered across v1 &rarr; v2 &rarr; v3.")
    prompts_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prompts")
    versions = [
        ("v1_baseline.txt", "v1 — Zero-Shot Baseline"),
        ("v2_structured_fewshot.txt", "v2 — Structured + Few-Shot"),
        ("v3_generator.txt", "v3 — Generator (Chain-of-Thought)"),
        ("v3_reviewer.txt", "v3 — Reviewer / Critic"),
    ]
    cols = st.columns(2)
    for i, (fname, label) in enumerate(versions):
        with open(os.path.join(prompts_dir, fname), "r", encoding="utf-8") as f:
            content = f.read()
        with cols[i % 2]:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown(f'<div class="card-title">{label}</div>', unsafe_allow_html=True)
            st.code(content, language="text")
            st.markdown('</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------- Tab 3
with tab_eval:
    st.markdown("### Evaluation & Error Analysis Dashboard")
    csv_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "data", "results", "evaluation_report.csv"
    )
    if os.path.exists(csv_path):
        import pandas as pd

        df = pd.read_csv(csv_path)
        st.dataframe(df, use_container_width=True, hide_index=True)

        if not df.empty and "mean_score" in df.columns:
            import matplotlib.pyplot as plt

            pivot = df.groupby("mode")["mean_score"].mean()
            fig, ax = plt.subplots(figsize=(7, 3.5))
            pivot.plot(kind="bar", ax=ax, color=["#4f46e5", "#7c3aed", "#10b981"])
            ax.set_ylabel("Mean Score (1–5)")
            ax.set_title("Comparative Scores: v1 vs v2 vs v3")
            ax.set_ylim(0, 5)
            plt.tight_layout()
            st.pyplot(fig, use_container_width=True)
        st.caption("Regenerate results by running: `python src/evaluator.py --mock`")
    else:
        st.info("No evaluation report found.")
        st.code("python src/evaluator.py --mock", language="bash")

    st.markdown("---")
    st.markdown("### Responsible AI Guardrails")
    st.markdown(
        "- **Hallucination mitigation:** Reviewer independently verifies answer keys before approval.\n"
        "- **Human-in-the-loop:** Faculty sign-off required before deploying questions to students.\n"
        "- **Bias check:** Reviewer flags ambiguous or unfair wording.\n"
        "- **Mark-sum validation:** Pydantic schema enforces marking scheme totals exactly."
    )