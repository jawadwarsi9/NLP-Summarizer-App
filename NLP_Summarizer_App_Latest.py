"""
Abstractive News Summarization — Streamlit App
NLP Course Project | Iqra University | BS CS | FEST
"""

import re
import time
import streamlit as st

# ─── Page config (must be first Streamlit call) ────────────────
st.set_page_config(
    page_title="NewsSum AI",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ───────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@700&display=swap');

/* ── Base ── */
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* ── Background ── */
.stApp { background: #0f1117; color: #e8eaf0; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #161a24 !important;
    border-right: 1px solid #262d3d;
}
[data-testid="stSidebar"] .block-container { padding-top: 2rem; }

/* ── Hero banner ── */
.hero {
    background: linear-gradient(135deg, #0d1b2a 0%, #1a2744 50%, #0d1b2a 100%);
    border: 1px solid #2a3a5c;
    border-radius: 16px;
    padding: 2.5rem 2.8rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: "";
    position: absolute;
    top: -60px; right: -60px;
    width: 240px; height: 240px;
    background: radial-gradient(circle, rgba(59,130,246,0.18) 0%, transparent 70%);
    pointer-events: none;
}
.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: 2.6rem;
    font-weight: 700;
    color: #ffffff;
    margin: 0 0 0.4rem 0;
    line-height: 1.15;
}
.hero-title span { color: #3b82f6; }
.hero-sub {
    font-size: 0.95rem;
    color: #8896b3;
    margin: 0;
    letter-spacing: 0.02em;
}

/* ── Cards ── */
.card {
    background: #161a24;
    border: 1px solid #262d3d;
    border-radius: 12px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1.2rem;
}
.card-title {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #3b82f6;
    margin-bottom: 0.6rem;
}

/* ── Result box ── */
.result-box {
    background: #111827;
    border-left: 4px solid #3b82f6;
    border-radius: 0 10px 10px 0;
    padding: 1.2rem 1.4rem;
    font-size: 1.02rem;
    line-height: 1.75;
    color: #d1d8eb;
    margin-top: 0.6rem;
}
.result-box.pegasus { border-left-color: #f59e0b; }

/* ── Metric chips ── */
.metrics-row { display: flex; gap: 1rem; margin-top: 1rem; flex-wrap: wrap; }
.metric-chip {
    background: #1e2535;
    border: 1px solid #2a3a5c;
    border-radius: 8px;
    padding: 0.55rem 1.1rem;
    text-align: center;
    min-width: 100px;
}
.metric-chip .label { font-size: 0.68rem; color: #6b7a99; letter-spacing: 0.08em; text-transform: uppercase; }
.metric-chip .value { font-size: 1.4rem; font-weight: 700; color: #3b82f6; }
.metric-chip.orange .value { color: #f59e0b; }

/* ── Model badge ── */
.model-badge {
    display: inline-block;
    font-size: 0.72rem;
    font-weight: 600;
    padding: 0.2rem 0.7rem;
    border-radius: 20px;
    margin-bottom: 0.5rem;
}
.badge-t5     { background: rgba(59,130,246,0.15); color: #3b82f6; border: 1px solid #3b82f6; }
.badge-pegasus{ background: rgba(245,158,11,0.15); color: #f59e0b; border: 1px solid #f59e0b; }

/* ── Textarea & buttons ── */
textarea {
    background: #1a1f2e !important;
    color: #d1d8eb !important;
    border: 1px solid #2a3a5c !important;
    border-radius: 8px !important;
    font-size: 0.95rem !important;
}
textarea:focus { border-color: #3b82f6 !important; box-shadow: 0 0 0 2px rgba(59,130,246,0.2) !important; }

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #1d4ed8, #3b82f6) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 0.6rem 1.8rem !important;
    font-weight: 600 !important;
    font-size: 0.95rem !important;
    letter-spacing: 0.01em !important;
    transition: all 0.2s !important;
}
.stButton > button:hover { filter: brightness(1.1) !important; transform: translateY(-1px) !important; }

/* ── Selectbox, sliders ── */
[data-testid="stSelectbox"] > div > div,
[data-testid="stMultiSelect"] > div > div {
    background: #1a1f2e !important;
    border-color: #2a3a5c !important;
    color: #d1d8eb !important;
}
.stSlider > div { color: #8896b3; }

/* ── Progress bar ── */
.stProgress > div > div { background: #3b82f6 !important; }

/* ── Divider ── */
hr { border-color: #262d3d !important; }

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] { background: #161a24; border-radius: 8px; gap: 4px; }
.stTabs [data-baseweb="tab"] { color: #8896b3; border-radius: 6px; }
.stTabs [aria-selected="true"] { background: #1d4ed8 !important; color: white !important; }

/* ── Info / warning ── */
.stAlert { border-radius: 10px !important; }

/* ── Spinner ── */
.stSpinner > div { border-top-color: #3b82f6 !important; }
</style>
""", unsafe_allow_html=True)


# ─── Lazy model loader (cached) ───────────────────────────────
@st.cache_resource(show_spinner=False)
def load_t5():
    from transformers import pipeline
    return pipeline(
        "summarization",
        model="t5-small",
        tokenizer="t5-small",
        max_length=128,
        min_length=30,
        truncation=True,
    )

@st.cache_resource(show_spinner=False)
def load_pegasus():
    from transformers import pipeline
    return pipeline(
        "summarization",
        model="google/pegasus-cnn_dailymail",
        max_length=128,
        min_length=30,
        truncation=True,
    )

@st.cache_resource(show_spinner=False)
def load_rouge():
    import evaluate
    return evaluate.load("rouge")


# ─── Text cleaning ────────────────────────────────────────────
def clean_text(text: str) -> str:
    text = re.sub(r"^\s*\(CNN\)\s*[-–]?\s*", "", text)
    text = re.sub(r"http\S+|www\.\S+", "", text)
    text = re.sub(r"\S+@\S+\.\S+", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"[^\w\s.,!?;:'\"\-]", "", text)
    return text


def compute_rouge(pred: str, ref: str) -> dict:
    rouge = load_rouge()
    scores = rouge.compute(predictions=[pred], references=[ref], use_stemmer=True)
    return {k: round(v * 100, 1) for k, v in scores.items()}


# ─── Sample articles ──────────────────────────────────────────
SAMPLES = {
    "Climate Change Summit": """World leaders gathered in Geneva this week for the annual Climate Action Summit, where representatives from over 190 countries debated binding emissions targets for 2035. The United Nations Secretary-General opened proceedings with a stark warning that current pledges put the planet on track for 2.7 degrees Celsius of warming by the end of the century, well above the 1.5-degree threshold scientists say is critical. The European Union presented a landmark proposal to cut greenhouse gas emissions by 65 percent compared to 1990 levels, a significant increase over its previous 55 percent commitment. Meanwhile, a coalition of small island nations called for an immediate phase-out of coal power, arguing that rising sea levels already threaten their existence. The United States delegation acknowledged the urgency but stopped short of committing to a coal phase-out timeline, citing domestic political constraints. China, the world's largest emitter, pledged to reach peak carbon emissions before 2030 but declined to accelerate the timeline despite pressure from European counterparts. Environmental groups protested outside the summit venue, calling the negotiations inadequate given accelerating glacier melt and record ocean temperatures recorded this year.""",

    "AI in Healthcare": """Researchers at Stanford Medical Center have published results of a landmark clinical trial in which an artificial intelligence diagnostic system outperformed experienced radiologists in detecting early-stage lung cancer from CT scans. The AI model, trained on 1.2 million anonymised scans from hospitals across five countries, achieved a sensitivity of 94.1 percent compared to 83.7 percent for the panel of 12 radiologists, while also producing significantly fewer false positives that lead to unnecessary biopsies. The study followed 12,000 high-risk patients over three years and found the AI identified malignant nodules an average of 14 months earlier than the human specialists. Dr. Sarah Chen, the trial's principal investigator, called the results a potential turning point in oncology, noting that early detection at stage one carries a five-year survival rate above 90 percent compared to just 15 percent at stage four. However, the research team cautioned that the technology is designed to augment rather than replace physicians, and that a human clinician should always make the final diagnosis. Regulatory approval from the FDA is expected within six months, which would make it the most advanced AI diagnostic tool cleared for clinical use in the United States.""",

    "Electric Vehicle Market": """Global sales of electric vehicles surpassed 18 million units in the first half of this year, a 42 percent increase compared to the same period twelve months ago, according to data published by the International Energy Agency. China continued to dominate the market, accounting for roughly 60 percent of all EV sales, driven by aggressive government subsidies and an increasingly competitive domestic manufacturing sector. In Europe, sales grew 28 percent year-on-year despite the expiry of several national purchase incentive schemes, suggesting that consumer demand is becoming less dependent on government support. The United States recorded its strongest ever quarterly EV sales figures, with Tesla, General Motors and Ford collectively delivering over 800,000 battery electric vehicles. Battery costs have fallen to an average of 97 dollars per kilowatt-hour, below the threshold analysts consider the break-even point with internal combustion engines on a total cost of ownership basis. However, charging infrastructure remains a significant barrier to adoption in rural areas, and grid capacity constraints in several major cities have prompted utility companies to call for coordinated investment from both public and private sectors.""",
}


# ─── Sidebar ─────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    st.markdown("---")

    model_choice = st.selectbox(
        "Model",
        ["T5-small (fine-tuned)", "PEGASUS (zero-shot)", "Both — compare side by side"],
        index=2,
    )

    st.markdown("**Decoding parameters**")
    max_len = st.slider("Max summary length (tokens)", 50, 200, 128)
    min_len = st.slider("Min summary length (tokens)", 10, 80, 30)
    num_beams = st.slider("Beam search width", 1, 8, 4)

    st.markdown("---")
    show_rouge = st.toggle("Show ROUGE scores", value=True)
    show_reference = st.toggle("Show reference (if provided)", value=True)

    st.markdown("---")
    st.markdown("""
    <div style='font-size:0.75rem; color:#6b7a99; line-height:1.6'>
    <b style='color:#8896b3'>About</b><br>
    NLP Course Project<br>
    Iqra University · FEST<br>
    BS Computer Science · 2026<br><br>
    <b style='color:#8896b3'>Models</b><br>
    T5-small — 60M params<br>
    PEGASUS-CNN/DM — 568M params
    </div>
    """, unsafe_allow_html=True)


# ─── Hero ─────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <p class="hero-title">📰 NewsSum <span>AI</span></p>
    <p class="hero-sub">Abstractive News Summarization &nbsp;·&nbsp; T5 &amp; PEGASUS &nbsp;·&nbsp; NLP Course Project &nbsp;·&nbsp; Iqra University</p>
</div>
""", unsafe_allow_html=True)


# ─── Tabs ─────────────────────────────────────────────────────
tab_demo, tab_batch, tab_evaluate, tab_about = st.tabs([
    "🔍  Live Demo", "📋  Batch Summarize", "📊  Evaluate & Compare", "📖  Project Info"
])


# ══════════════════════════════════════════════════
# TAB 1 — Live Demo
# ══════════════════════════════════════════════════
with tab_demo:
    col_input, col_output = st.columns([1, 1], gap="large")

    with col_input:
        st.markdown('<div class="card-title">Input Article</div>', unsafe_allow_html=True)

        sample_choice = st.selectbox("Load a sample article", ["— paste your own —"] + list(SAMPLES.keys()))
        default_text = SAMPLES.get(sample_choice, "")
        article_input = st.text_area(
            "Article text",
            value=default_text,
            height=340,
            placeholder="Paste a news article here…",
            label_visibility="collapsed",
        )

        reference_input = ""
        if show_reference:
            reference_input = st.text_area(
                "Reference summary (optional — for ROUGE scoring)",
                height=100,
                placeholder="Paste the reference/gold summary here if available…",
            )

        word_count = len(article_input.split()) if article_input.strip() else 0
        st.caption(f"{word_count} words  ·  {len(article_input)} chars")

        run_btn = st.button("▶  Summarize", use_container_width=True)

    with col_output:
        st.markdown('<div class="card-title">Generated Summary</div>', unsafe_allow_html=True)

        if run_btn:
            if not article_input.strip():
                st.warning("Please paste an article first.")
            else:
                cleaned = clean_text(article_input)
                use_t5      = model_choice in ["T5-small (fine-tuned)", "Both — compare side by side"]
                use_pegasus = model_choice in ["PEGASUS (zero-shot)", "Both — compare side by side"]

                if use_t5:
                    with st.spinner("Loading T5-small…"):
                        t5_pipe = load_t5()
                    with st.spinner("T5 summarizing…"):
                        t0 = time.time()
                        t5_out = t5_pipe(
                            "summarize: " + cleaned,
                            max_length=max_len,
                            min_length=min_len,
                            num_beams=num_beams,
                            no_repeat_ngram_size=3,
                        )[0]["summary_text"]
                        t5_time = time.time() - t0

                    st.markdown('<span class="model-badge badge-t5">T5-small</span>', unsafe_allow_html=True)
                    st.markdown(f'<div class="result-box">{t5_out}</div>', unsafe_allow_html=True)
                    st.caption(f"Generated in {t5_time:.1f}s · {len(t5_out.split())} words")

                    if show_rouge and reference_input.strip():
                        r = compute_rouge(t5_out, reference_input)
                        st.markdown(f"""
                        <div class="metrics-row">
                            <div class="metric-chip"><div class="label">ROUGE-1</div><div class="value">{r['rouge1']}</div></div>
                            <div class="metric-chip"><div class="label">ROUGE-2</div><div class="value">{r['rouge2']}</div></div>
                            <div class="metric-chip"><div class="label">ROUGE-L</div><div class="value">{r['rougeL']}</div></div>
                        </div>
                        """, unsafe_allow_html=True)

                if use_pegasus:
                    if use_t5:
                        st.markdown("<br>", unsafe_allow_html=True)
                    with st.spinner("Loading PEGASUS (large model — may take ~30s first time)…"):
                        peg_pipe = load_pegasus()
                    with st.spinner("PEGASUS summarizing…"):
                        t0 = time.time()
                        peg_out = peg_pipe(
                            cleaned[:1024],
                            max_length=max_len,
                            min_length=min_len,
                            num_beams=num_beams,
                            no_repeat_ngram_size=3,
                        )[0]["summary_text"]
                        peg_time = time.time() - t0

                    st.markdown('<span class="model-badge badge-pegasus">PEGASUS</span>', unsafe_allow_html=True)
                    st.markdown(f'<div class="result-box pegasus">{peg_out}</div>', unsafe_allow_html=True)
                    st.caption(f"Generated in {peg_time:.1f}s · {len(peg_out.split())} words")

                    if show_rouge and reference_input.strip():
                        r = compute_rouge(peg_out, reference_input)
                        st.markdown(f"""
                        <div class="metrics-row">
                            <div class="metric-chip orange"><div class="label">ROUGE-1</div><div class="value">{r['rouge1']}</div></div>
                            <div class="metric-chip orange"><div class="label">ROUGE-2</div><div class="value">{r['rouge2']}</div></div>
                            <div class="metric-chip orange"><div class="label">ROUGE-L</div><div class="value">{r['rougeL']}</div></div>
                        </div>
                        """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style='height:300px; display:flex; align-items:center; justify-content:center;
                        border:1px dashed #2a3a5c; border-radius:12px; color:#4a5568; font-size:0.9rem;'>
                ← Paste an article and click Summarize
            </div>
            """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════
# TAB 2 — Batch Summarize
# ══════════════════════════════════════════════════
with tab_batch:
    st.markdown("#### Summarize multiple articles at once")
    st.caption("Paste each article separated by a blank line, or upload a .txt file with articles separated by `---`")

    upload_col, paste_col = st.columns([1, 2], gap="large")

    with upload_col:
        uploaded = st.file_uploader("Upload .txt file", type=["txt"])

    with paste_col:
        batch_text = st.text_area(
            "Or paste articles (blank line between each)",
            height=220,
            placeholder="Article 1...\n\nArticle 2...\n\nArticle 3...",
        )

    batch_model = st.selectbox("Model for batch", ["T5-small", "PEGASUS"], key="batch_model")
    batch_btn = st.button("▶  Run Batch Summarization", use_container_width=False)

    if batch_btn:
        # Parse articles
        raw_text = ""
        if uploaded:
            raw_text = uploaded.read().decode("utf-8")
            articles = [a.strip() for a in raw_text.split("---") if a.strip()]
        elif batch_text.strip():
            articles = [a.strip() for a in re.split(r"\n{2,}", batch_text) if a.strip()]
        else:
            articles = []

        if not articles:
            st.warning("No articles detected. Paste text or upload a file.")
        else:
            if batch_model == "T5-small":
                with st.spinner("Loading T5-small…"):
                    pipe = load_t5()
                prefix = "summarize: "
            else:
                with st.spinner("Loading PEGASUS…"):
                    pipe = load_pegasus()
                prefix = ""

            results = []
            progress = st.progress(0, text="Summarizing…")
            for i, art in enumerate(articles):
                clean = clean_text(art)
                inp = prefix + clean if prefix else clean[:1024]
                out = pipe(inp, max_length=128, min_length=30, num_beams=4)[0]["summary_text"]
                results.append({"Article #": i + 1, "Original (first 100 chars)": art[:100] + "…", "Summary": out})
                progress.progress((i + 1) / len(articles), text=f"Summarized {i+1}/{len(articles)}")

            progress.empty()
            st.success(f"✅ Summarized {len(results)} articles")

            import pandas as pd
            df = pd.DataFrame(results)
            st.dataframe(df, use_container_width=True, height=380)

            csv = df.to_csv(index=False).encode()
            st.download_button("⬇️  Download results CSV", csv, "summaries.csv", "text/csv")


# ══════════════════════════════════════════════════
# TAB 3 — Evaluate & Compare
# ══════════════════════════════════════════════════
with tab_evaluate:
    st.markdown("#### Head-to-head ROUGE evaluation")
    st.caption("Enter an article and its reference summary to compare T5 vs PEGASUS with full metrics.")

    eval_article = st.text_area("Article", height=200, placeholder="Paste article…", key="eval_art")
    eval_ref     = st.text_area("Reference summary", height=100, placeholder="Paste gold/reference summary…", key="eval_ref")
    eval_btn     = st.button("▶  Run Evaluation", use_container_width=False)

    if eval_btn:
        if not eval_article.strip() or not eval_ref.strip():
            st.warning("Both article and reference summary are required.")
        else:
            cleaned = clean_text(eval_article)
            results = {}

            col_t5, col_peg = st.columns(2, gap="large")

            with col_t5:
                with st.spinner("T5-small summarizing…"):
                    pipe_t5 = load_t5()
                    t5_sum = pipe_t5("summarize: " + cleaned, max_length=128, min_length=30, num_beams=4)[0]["summary_text"]
                r_t5 = compute_rouge(t5_sum, eval_ref)
                results["T5-small"] = r_t5

                st.markdown('<span class="model-badge badge-t5">T5-small</span>', unsafe_allow_html=True)
                st.markdown(f'<div class="result-box">{t5_sum}</div>', unsafe_allow_html=True)
                st.markdown(f"""
                <div class="metrics-row">
                    <div class="metric-chip"><div class="label">ROUGE-1</div><div class="value">{r_t5['rouge1']}</div></div>
                    <div class="metric-chip"><div class="label">ROUGE-2</div><div class="value">{r_t5['rouge2']}</div></div>
                    <div class="metric-chip"><div class="label">ROUGE-L</div><div class="value">{r_t5['rougeL']}</div></div>
                </div>
                """, unsafe_allow_html=True)

            with col_peg:
                with st.spinner("PEGASUS summarizing…"):
                    pipe_peg = load_pegasus()
                    peg_sum = pipe_peg(cleaned[:1024], max_length=128, min_length=30, num_beams=4)[0]["summary_text"]
                r_peg = compute_rouge(peg_sum, eval_ref)
                results["PEGASUS"] = r_peg

                st.markdown('<span class="model-badge badge-pegasus">PEGASUS</span>', unsafe_allow_html=True)
                st.markdown(f'<div class="result-box pegasus">{peg_sum}</div>', unsafe_allow_html=True)
                st.markdown(f"""
                <div class="metrics-row">
                    <div class="metric-chip orange"><div class="label">ROUGE-1</div><div class="value">{r_peg['rouge1']}</div></div>
                    <div class="metric-chip orange"><div class="label">ROUGE-2</div><div class="value">{r_peg['rouge2']}</div></div>
                    <div class="metric-chip orange"><div class="label">ROUGE-L</div><div class="value">{r_peg['rougeL']}</div></div>
                </div>
                """, unsafe_allow_html=True)

            # Winner banner
            st.markdown("<br>", unsafe_allow_html=True)
            winner_r1 = "T5-small" if results["T5-small"]["rouge1"] >= results["PEGASUS"]["rouge1"] else "PEGASUS"
            winner_rL = "T5-small" if results["T5-small"]["rougeL"] >= results["PEGASUS"]["rougeL"] else "PEGASUS"
            color = "#3b82f6" if winner_rL == "T5-small" else "#f59e0b"
            st.markdown(f"""
            <div style='background:#1a1f2e; border:1px solid {color}; border-radius:10px;
                        padding:1rem 1.4rem; text-align:center; color:{color}; font-weight:600; font-size:1.05rem;'>
                🏆 &nbsp; {winner_rL} wins on ROUGE-L for this example
            </div>
            """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════
# TAB 4 — Project Info
# ══════════════════════════════════════════════════
with tab_about:
    c1, c2 = st.columns([3, 2], gap="large")

    with c1:
        st.markdown("### Project Overview")
        st.markdown("""
This application is the interactive deliverable for the **NLP Course Project** at Iqra University (FEST, BS CS).
It implements **Abstractive News Summarization** using two transformer-based seq2seq architectures:

| Model | Parameters | Strategy | Objective |
|---|---|---|---|
| **T5-small** | 60M | Fine-tuned on CNN/DailyMail | Text-to-Text span corruption |
| **PEGASUS** | 568M | Zero-shot baseline | Gap-sentence generation |

### Pipeline Architecture
```
Raw Article
    │
    ▼
clean_text()          ← strip bylines, URLs, special chars
    │
    ▼
Tokenizer             ← SentencePiece (T5) / BPE (PEGASUS)
    │
    ▼
Encoder               ← Multi-head self-attention × N layers
    │
    ▼
Decoder               ← Masked self-attention + cross-attention
    │
    ▼
Summary tokens        ← Beam search (width=4, no_repeat_ngram=3)
    │
    ▼
Decoded Summary
```

### Evaluation Metrics (ROUGE)
- **ROUGE-1** — unigram overlap (vocabulary coverage)
- **ROUGE-2** — bigram overlap (phrasal fluency)
- **ROUGE-L** — longest common subsequence (structural coherence)
        """)

    with c2:
        st.markdown("### Project Details")
        st.markdown("""
<div class="card">
<div class="card-title">Submission Info</div>
<table style='width:100%; font-size:0.9rem; color:#c8d0e0; border-collapse:collapse;'>
<tr><td style='padding:4px 0; color:#6b7a99'>University</td><td>Iqra University</td></tr>
<tr><td style='padding:4px 0; color:#6b7a99'>Department</td><td>FEST</td></tr>
<tr><td style='padding:4px 0; color:#6b7a99'>Program</td><td>BS Computer Science</td></tr>
<tr><td style='padding:4px 0; color:#6b7a99'>Course</td><td>Natural Language Processing</td></tr>
<tr><td style='padding:4px 0; color:#6b7a99'>Due Date</td><td>22-06-2026</td></tr>
<tr><td style='padding:4px 0; color:#6b7a99'>Marks</td><td>10</td></tr>
</table>
</div>

<div class="card">
<div class="card-title">Tech Stack</div>
<table style='width:100%; font-size:0.9rem; color:#c8d0e0; border-collapse:collapse;'>
<tr><td style='padding:4px 0; color:#6b7a99'>Language</td><td>Python 3.10</td></tr>
<tr><td style='padding:4px 0; color:#6b7a99'>Framework</td><td>Streamlit</td></tr>
<tr><td style='padding:4px 0; color:#6b7a99'>Models</td><td>HuggingFace Transformers</td></tr>
<tr><td style='padding:4px 0; color:#6b7a99'>Metrics</td><td>evaluate (ROUGE)</td></tr>
<tr><td style='padding:4px 0; color:#6b7a99'>Dataset</td><td>CNN/DailyMail 3.0.0</td></tr>
</table>
</div>
        """, unsafe_allow_html=True)

        st.markdown("### References")
        st.caption("""
Raffel et al. (2020) — T5: Exploring the limits of transfer learning
Zhang et al. (2020) — PEGASUS: Pre-training with extracted gap-sentences
Vaswani et al. (2017) — Attention is all you need
Lin (2004) — ROUGE: A package for automatic evaluation
        """)
