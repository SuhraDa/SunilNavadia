import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import base64

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="AI Usage – Enterprise Enablement",
    layout="wide"
)

# --- IMAGE FILES (EDIT NAMES/EXTENSIONS IF NEEDED) ---
BG_HERO = "Slide1.jpeg"   # blue tunnel
BG_BLUE = "Slide1.jpeg"   # blue gradient
BG_WHITE = "Slide1.jpeg"  # white tech with arm logo

# --- GLOBAL STYLES -----------------------------------------------------------
st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.2rem;
        padding-bottom: 2.5rem;
    }

    .arm-card {
        background: rgba(255,255,255,0.94);
        padding: 24px 28px;
        border-radius: 18px;
        box-shadow: 0 10px 32px rgba(15,23,42,0.12);
        margin-top: 12px;
        margin-bottom: 28px;
    }

    .arm-metric {
        background:#ffffff;
        border-radius:14px;
        padding:14px 10px;
        box-shadow:0 4px 12px rgba(15,23,42,0.06);
        text-align:center;
    }
    .arm-metric-title {
        font-size:13px;
        color:#64748b;
        margin-bottom:4px;
    }
    .arm-metric-value {
        font-size:26px;
        font-weight:600;
        color:#020617;
    }

    .stTabs [data-baseweb="tab-list"] button[aria-selected="true"] {
        border-bottom: 3px solid #ff4b4b;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- HELPERS -----------------------------------------------------------------
def encode_image(image_file: str) -> str:
    img_path = Path(__file__).parent / image_file
    if not img_path.exists():
        return ""
    with open(img_path, "rb") as f:
        return base64.b64encode(f.read()).decode()


def section_banner(
    image_file: str,
    title: str,
    subtitle: str | None = None,
    height: int = 160,
    darken: bool = True,
):
    """
    Full-width banner with background image and overlaid text.
    """
    data = encode_image(image_file)
    if not data:
        st.warning(f"Banner image not found: {image_file}")
        return

    subtitle_html = ""
    if subtitle:
        subtitle_html = (
            "<div style='font-size:14px; opacity:0.9; margin-top:4px;'>"
            f"{subtitle}"
            "</div>"
        )

    filter_css = "brightness(0.75)" if darken else "none"

    html = f"""
    <div style="
        position: relative;
        height: {height}px;
        border-radius: 18px;
        overflow: hidden;
        margin-top: 0.6rem;
        margin-bottom: -40px;">
        <div style="
            position: absolute;
            inset: 0;
            background-image: url('data:image/png;base64,{data}');
            background-size: cover;
            background-position: center;
            filter: {filter_css};
        "></div>
        <div style="
            position: absolute;
            left: 26px;
            bottom: 20px;
            color: #ffffff;
            text-shadow: 0 3px 8px rgba(0,0,0,0.6);
        ">
            <div style="font-size:26px; font-weight:600;">{title}</div>
            {subtitle_html}
        </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)
    st.markdown("<div style='height: 40px;'></div>", unsafe_allow_html=True)


def card_start():
    st.markdown("<div class='arm-card'>", unsafe_allow_html=True)


def card_end():
    st.markdown("</div>", unsafe_allow_html=True)


def metric_card(title: str, value: str):
    st.markdown(
        f"""
        <div class="arm-metric">
            <div class="arm-metric-title">{title}</div>
            <div class="arm-metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def classify(value, avg, tol=0.05):
    if value > avg * (1 + tol):
        return "above overall average"
    elif value < avg * (1 - tol):
        return "below overall average"
    else:
        return "around the overall average"


def bar_chart(df_in, value_col, y_label, title=""):
    fig, ax = plt.subplots(figsize=(6, 3))
    sorted_df = df_in.sort_values(value_col, ascending=False)
    x = range(len(sorted_df))
    ax.bar(x, sorted_df[value_col])
    ax.set_xticks(x)
    ax.set_xticklabels(sorted_df["function"], rotation=70, ha="right")
    ax.set_ylabel(y_label)
    ax.set_title(title)
    plt.tight_layout()
    st.pyplot(fig)


# --- DATA LOADING ------------------------------------------------------------
@st.cache_data
def load_data():
    data_path = Path(__file__).parent / "Data.xlsx"
    return pd.read_excel(data_path)

df = load_data()

# --- TITLE -------------------------------------------------------------------
st.title("AI Usage & Impact – Enablement Exercise")
st.caption("Prepared by: Sunil Navadia")

st.markdown(
    """
This app follows the 4-part structure from the exercise:

1. **Data Analysis** – Internal AI usage & impact  
2. **External Trends** – Context from the outside world  
3. **Recommendations** – So what? What should we do?  
4. **Stakeholder View** – Tailored story for a specific function  
"""
)

# --- SIDEBAR FILTERS (GLOBAL) -----------------------------------------------
st.sidebar.header("Global Filters")

functions = ["All"] + sorted(df["function"].dropna().unique().tolist())
selected_function = st.sidebar.selectbox("Filter by Function", functions)

if selected_function != "All":
    data = df[df["function"] == selected_function].copy()
else:
    data = df.copy()

st.sidebar.write(f"Rows selected: **{len(data)}**")

if data.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

# --- COMMON AGGREGATIONS -----------------------------------------------------
func = (
    data.groupby("function", as_index=False)
        .agg({
            "active_users": "mean",
            "estimated_hours_saved": "mean",
            "roi_estimate": "mean",
            "sentiment_score": "mean",
            "ai_incidents": "mean",
            "governance_flags": "mean"
        })
)

overall_means = func[[
    "active_users",
    "estimated_hours_saved",
    "roi_estimate",
    "sentiment_score",
    "ai_incidents",
    "governance_flags"
]].mean()

# --- TABS --------------------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs(
    [
        "Part 1 – Data Analysis",
        "Part 2 – External Trends",
        "Part 3 – Recommendations",
        "Part 4 – Stakeholder View"
    ]
)

# -------------------------------------------------------------------
# PART 1 – DATA ANALYSIS (INTERNAL)
# -------------------------------------------------------------------
with tab1:
    section_banner(
        BG_HERO,
        "Part 1 – Internal AI Usage & Impact",
        "Where AI is adopted, delivering value, and where risk is emerging",
        darken=True,
    )

    card_start()
    st.markdown(
        """
Here I focus on what the internal data is telling us about:

- Where AI is being adopted  
- Where it’s generating value  
- Where users are confident vs. hesitant  
- Where risk and governance friction is emerging  
"""
    )

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        metric_card("Active users (avg)", f"{data['active_users'].mean():.1f}")
    with col2:
        metric_card("Estimated hours saved (avg)", f"{data['estimated_hours_saved'].mean():.1f}")
    with col3:
        metric_card("ROI estimate (avg)", f"{data['roi_estimate'].mean():.2f}")
    with col4:
        metric_card("Sentiment score (avg, 1–5)", f"{data['sentiment_score'].mean():.2f}")

    st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Adoption – Active users by function")
        bar_chart(func, "active_users", "Active users (avg)")

    with c2:
        st.markdown("#### Value – Hours saved vs ROI (by function)")
        fig, ax = plt.subplots(figsize=(6, 3))
        ax.scatter(func["estimated_hours_saved"], func["roi_estimate"])
        for _, row in func.iterrows():
            ax.text(
                row["estimated_hours_saved"],
                row["roi_estimate"],
                row["function"],
                fontsize=8
            )
        ax.set_xlabel("Estimated hours saved (avg)")
        ax.set_ylabel("ROI estimate (avg)")
        plt.tight_layout()
        st.pyplot(fig)

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    c3, c4 = st.columns(2)
    with c3:
        st.markdown("#### Experience – Sentiment by function")
        fig, ax = plt.subplots(figsize=(6, 3))
        sent_sorted = func.sort_values("sentiment_score")
        x = range(len(sent_sorted))
        ax.bar(x, sent_sorted["sentiment_score"])
        ax.set_xticks(x)
        ax.set_xticklabels(sent_sorted["function"], rotation=70, ha="right")
        ax.set_ylabel("Sentiment (1–5)")
        plt.tight_layout()
        st.pyplot(fig)

    with c4:
        st.markdown("#### Risk – AI incidents vs governance flags")
        fig, ax = plt.subplots(figsize=(6, 3))
        ax.scatter(func["ai_incidents"], func["governance_flags"])
        for _, row in func.iterrows():
            ax.text(
                row["ai_incidents"],
                row["governance_flags"],
                row["function"],
                fontsize=8
            )
        ax.set_xlabel("AI incidents (avg)")
        ax.set_ylabel("Governance flags (avg)")
        plt.tight_layout()
        st.pyplot(fig)

    st.markdown("---")
    st.markdown(
        "### <span style='color:#0091BD;'>Insight highlights</span>",
        unsafe_allow_html=True,
    )

    top_roi = func.sort_values("roi_estimate", ascending=False).head(3)
    top_hours = func.sort_values("estimated_hours_saved", ascending=False).head(3)
    high_risk = func[
        (func["ai_incidents"] > func["ai_incidents"].median()) |
        (func["governance_flags"] > func["governance_flags"].median())
    ]

    st.markdown(
        "- **Highest ROI functions:** " +
        ", ".join(f"{r.function} (ROI {r.roi_estimate:.2f})" for _, r in top_roi.iterrows())
    )
    st.markdown(
        "- **Largest productivity gains:** " +
        ", ".join(f"{r.function} (~{r.estimated_hours_saved:.0f} hrs saved)" for _, r in top_hours.iterrows())
    )

    if not high_risk.empty:
        st.markdown(
            "- **Governance hotspots:** " +
            ", ".join(high_risk["function"].tolist())
        )
    else:
        st.markdown("- **Governance hotspots:** none above median on incidents/flags.")

    card_end()

# -------------------------------------------------------------------
# PART 2 – EXTERNAL TRENDS
# -------------------------------------------------------------------
with tab2:
    section_banner(
        BG_BLUE,
        "Part 2 – External AI Trends & Context",
        "How Arm’s patterns map to wider enterprise GenAI trends",
        darken=True,
    )

    card_start()
    st.markdown(
        """
This tab is designed as a **talk track** to connect Arm’s internal patterns to the wider market.

1. **Enterprise GenAI adoption & productivity**  
   - Rapid experimentation across large enterprises.  
   - Biggest gains so far in knowledge work: coding, analysis, content drafting.  
   - Value realised where governance, training, and change management are in place.  

2. **AI maturity & upskilling**  
   - Shift from isolated pilots → platform thinking and central enablement.  
   - High performers invest in reusable patterns, playbooks, and telemetry.  

3. **Behavioural & cultural blockers**  
   - Trust and quality concerns, unclear expectations, and manager hesitancy.  
   - These map directly to lower sentiment / higher incident functions we see internally.  

4. **Risks & governance**  
   - Data leakage, IP risk, hallucinations, over-reliance on unverified outputs.  
   - Growing regulatory expectations around auditability and explainability.  

5. **Platform trends (Microsoft / OpenAI / Google, etc.)**  
   - AI embedded into existing tools (Office, IDEs, CRM, etc.).  
   - Move from chatbots to agents / copilots in day-to-day workflows.  
"""
    )
    card_end()

# -------------------------------------------------------------------
# PART 3 – RECOMMENDATIONS (SO WHAT?)
# -------------------------------------------------------------------
with tab3:
    section_banner(
        BG_BLUE,
        "Part 3 – Prioritised Recommendations",
        "Where to scale, where to de-risk, and what to do next",
        darken=True,
    )

    card_start()
    st.markdown(
        """
Here we move from **insight → action**: where to scale, where to de-risk,
and what cross-cutting moves to recommend to an executive team.
"""
    )

    roi_q75 = func["roi_estimate"].quantile(0.75)
    hours_q75 = func["estimated_hours_saved"].quantile(0.75)
    sent_q50 = func["sentiment_score"].median()

    scale_up = func[
        (func["roi_estimate"] >= roi_q75) &
        (func["estimated_hours_saved"] >= hours_q75) &
        (func["sentiment_score"] >= sent_q50)
    ]

    risk_zone = func[
        (func["ai_incidents"] > func["ai_incidents"].median()) |
        (func["governance_flags"] > func["governance_flags"].median())
    ]

    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("#### 1. Scale & invest (what’s working)")
        if not scale_up.empty:
            st.dataframe(scale_up, use_container_width=True)
        else:
            st.markdown(
                "- No clear ‘scale now’ candidates by this rule – suggests we’re still early in the journey."
            )

    with col_b:
        st.markdown("#### 2. Risk & guardrails (where to de-risk)")
        if not risk_zone.empty:
            st.dataframe(risk_zone, use_container_width=True)
        else:
            st.markdown("- No functions are currently flagged as high-risk on incidents/governance.")

    st.markdown("---")
    st.markdown("#### 3. Cross-cutting moves (exec-level message)")
    st.markdown(
        """
- **Central AI enablement framework** – standard tools, patterns, and guardrails.  
- **Measurement & telemetry** – track usage, value, and risk by function and use case.  
- **Change management & champions** – targeted enablement for managers and early adopters.  
"""
    )
    card_end()

# -------------------------------------------------------------------
# PART 4 – STAKEHOLDER VIEW
# -------------------------------------------------------------------
with tab4:
    section_banner(
        BG_WHITE,
        "Part 4 – Stakeholder-Specific View",
        "Tailored story for a chosen function (e.g., Engineering, Product, Finance)",
        darken=False,   # keep white banner bright
    )

    card_start()
    st.markdown(
        """
Select a stakeholder group (e.g., Engineering, Product, Finance, HR) to see a tailored view.
In the live session, you speak *to* this stakeholder, using their metrics as the anchor.
"""
    )

    stakeholder = st.selectbox(
        "Stakeholder function",
        sorted(func["function"].unique().tolist())
    )

    stake_row = func[func["function"] == stakeholder].iloc[0]

    active_class = classify(stake_row["active_users"], overall_means["active_users"])
    hours_class = classify(stake_row["estimated_hours_saved"], overall_means["estimated_hours_saved"])
    roi_class = classify(stake_row["roi_estimate"], overall_means["roi_estimate"])
    sent_class = classify(stake_row["sentiment_score"], overall_means["sentiment_score"])
    inc_class = classify(stake_row["ai_incidents"], overall_means["ai_incidents"])
    gov_class = classify(stake_row["governance_flags"], overall_means["governance_flags"])

    st.markdown(f"### {stakeholder} – AI impact summary")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Active users (avg)", f"{stake_row['active_users']:.1f}")
    with c2:
        metric_card("Hours saved (avg)", f"{stake_row['estimated_hours_saved']:.1f}")
    with c3:
        metric_card("ROI estimate (avg)", f"{stake_row['roi_estimate']:.2f}")
    with c4:
        metric_card("Sentiment (1–5)", f"{stake_row['sentiment_score']:.2f}")

    st.markdown("#### Narrative prompts for this stakeholder")
    st.markdown(
        f"""
- **Adoption:** {stakeholder} is **{active_class}**, at around {stake_row['active_users']:.1f} active users on average.  
- **Productivity:** Estimated hours saved are **{hours_class}**, roughly {stake_row['estimated_hours_saved']:.1f} hours.  
- **Value:** ROI is **{roi_class}**, currently around {stake_row['roi_estimate']:.2f}.  
- **Sentiment:** User sentiment is **{sent_class}**, at {stake_row['sentiment_score']:.2f} / 5.  
- **Risk:** Incidents are **{inc_class}**, governance flags are **{gov_class}**.  
"""
    )

    st.markdown("---")
    st.subheader("Filtered raw data (for reference)")
    st.dataframe(data.head(200), use_container_width=True)
    card_end()
