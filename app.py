import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from collections import defaultdict
from data_engine import (
    get_financial_df, get_operational_df, get_sentiment_df,
    get_strategic_df, get_complaint_df, get_peer_cancel_df,
    get_quarters, PEER_CASM, PEER_ONTIME_QUARTERLY, PEER_DELAY_QUARTERLY,
    PEER_OPS_ANNUAL, CATEGORY_COLORS, CAUSAL_STEPS, STRATEGIC_EVENTS
)

# ── PAGE CONFIG ──────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Spirit Airlines Post-Mortem",
    page_icon="📉",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── GLOBAL CSS ───────────────────────────────────────────────────────────────

st.markdown('''
<style>
div[data-testid="stSlider"] label {
    color: #111111 !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
}
.stSelectbox label {
    color: #111111 !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
}
.stTextInput input {
    background-color: #ffffff !important;
    color: #111111 !important;
    border: 1px solid #cccccc !important;
}
.main, .block-container {
    background: #ffffff !important;
    max-width: 1400px !important;
}
[data-testid="stSidebar"] {
    background-color: #f7f8fa !important;
}
[data-testid="stSidebar"] .stRadio label {
    color: #111111 !important;
    font-weight: 600 !important;
    font-size: 0.92rem !important;
}
[data-testid="stSidebar"] .stRadio > div {
    gap: 0.3rem !important;
}
h1, h2, h3, h4 {
    color: #111111 !important;
}
p {
    color: #333333;
}
.stMarkdown p {
    color: #333333;
}
</style>
''', unsafe_allow_html=True)

# ── AXIS CONFIG HELPER ───────────────────────────────────────────────────────

def axis_cfg(title_text):
    return dict(
        title=dict(text=title_text, font=dict(size=14, color="#111111", family="Arial Black")),
        tickfont=dict(size=12, color="#111111"),
        showline=True,
        linecolor="#111111",
        linewidth=2,
        showgrid=True,
        gridcolor="#eeeeee"
    )

def layout_defaults(title, **overrides):
    base = dict(
        title=dict(text=title, font=dict(size=18, color="#111111", family="Arial Black")),
        plot_bgcolor="#ffffff",
        paper_bgcolor="#ffffff",
        font=dict(color="#111111"),
        legend=dict(
            bgcolor="#ffffff",
            bordercolor="#cccccc",
            borderwidth=1,
            font=dict(size=12, color="#111111")
        ),
        margin=dict(l=60, r=40, t=70, b=60)
    )
    base.update(overrides)
    return base

# ── KPI CARD ─────────────────────────────────────────────────────────────────

def kpi_card(label, value, sublabel, color="#003366"):
    return f'''
    <div style="
        background: #ffffff;
        border: 1px solid #e0e0e0;
        border-top: 3px solid {color};
        border-radius: 12px;
        padding: 1.4rem 1.5rem;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        height: 100%;
        min-height: 140px;
    ">
        <p style="
            font-size: 0.7rem;
            font-weight: 700;
            letter-spacing: 0.1em;
            text-transform: uppercase;
            color: #888888;
            margin: 0 0 8px 0;
        ">{label}</p>
        <p style="
            font-size: 2.2rem;
            font-weight: 800;
            color: {color};
            margin: 0 0 4px 0;
            line-height: 1;
        ">{value}</p>
        <p style="
            font-size: 0.78rem;
            color: #666666;
            margin: 0;
            line-height: 1.4;
        ">{sublabel}</p>
    </div>
    '''

# ── INSIGHT BOX ──────────────────────────────────────────────────────────────

def insight_box(eyebrow, title, body):
    return f'''
    <div style="
        background: #f0f4ff;
        border-left: 5px solid #003366;
        border-radius: 0 10px 10px 0;
        padding: 1.3rem 1.6rem;
        margin: 1rem 0;
    ">
        <p style="
            font-size: 0.65rem;
            font-weight: 700;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            color: #003366;
            margin: 0 0 6px 0;
        ">{eyebrow}</p>
        <p style="
            font-size: 1.1rem;
            font-weight: 700;
            color: #003366;
            margin: 0 0 8px 0;
        ">{title}</p>
        <p style="
            font-size: 0.92rem;
            color: #333333;
            line-height: 1.7;
            margin: 0;
        ">{body}</p>
    </div>
    '''

# ── STRATEGY CARD ─────────────────────────────────────────────────────────────

def strategy_card(eyebrow, headline, body):
    return f'''
    <div style="
        background: #ffffff;
        border: 1px solid #e0e0e0;
        border-left: 6px solid #CC0000;
        border-radius: 0 12px 12px 0;
        padding: 1.8rem 2rem;
        margin: 1rem 0;
        box-shadow: 0 2px 12px rgba(0,0,0,0.06);
    ">
        <p style="
            font-size: 0.65rem;
            font-weight: 700;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            color: #CC0000;
            margin: 0 0 8px 0;
        ">{eyebrow}</p>
        <p style="
            font-size: 1.25rem;
            font-weight: 800;
            color: #111111;
            margin: 0 0 12px 0;
            line-height: 1.3;
        ">{headline}</p>
        <p style="
            font-size: 0.92rem;
            color: #333333;
            line-height: 1.75;
            margin: 0;
        ">{body}</p>
    </div>
    '''

# ── TOP BAR ───────────────────────────────────────────────────────────────────

def top_bar():
    st.markdown('''
    <div style="
        background: #003366;
        padding: 0.6rem 1.5rem;
        border-radius: 8px;
        margin-bottom: 1.5rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
    ">
        <span style="color: #ffffff; font-weight: 700; font-size: 0.9rem; letter-spacing: 0.05em;">
            SPIRIT AIRLINES POST-MORTEM
        </span>
        <span style="color: #aac4e8; font-size: 0.75rem;">
            Data current as of May 2, 2026 &nbsp;|&nbsp; Spirit Airlines ceased operations
        </span>
    </div>
    ''', unsafe_allow_html=True)

# ── FOOTER ────────────────────────────────────────────────────────────────────

def footer():
    st.markdown('''
    <div style="
        border-top: 1px solid #e0e0e0;
        margin-top: 3rem;
        padding-top: 1.2rem;
        text-align: center;
    ">
        <p style="color: #888888; font-size: 0.78rem; margin: 0 0 4px 0;">
            Built by Mustafa Qadri &nbsp;|&nbsp; Aviation Analytics Portfolio
        </p>
        <p style="color: #aaaaaa; font-size: 0.72rem; margin: 0;">
            Data Sources: BTS Government Records, Public SEC Filings, DOT Consumer Complaints, Industry Reports
            &nbsp;|&nbsp; Methodology and code: Available on GitHub
        </p>
    </div>
    ''', unsafe_allow_html=True)

# ── SIDEBAR NAVIGATION ────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown('''
    <div style="padding: 1rem 0 0.5rem 0;">
        <p style="font-size: 1.1rem; font-weight: 800; color: #003366; margin: 0 0 4px 0;">
            Spirit Airlines
        </p>
        <p style="font-size: 0.78rem; color: #CC0000; font-weight: 700; margin: 0 0 16px 0;
                  letter-spacing: 0.08em; text-transform: uppercase;">
            Post-Mortem Analysis
        </p>
        <hr style="border: none; border-top: 1px solid #e0e0e0; margin: 0 0 16px 0;">
    </div>
    ''', unsafe_allow_html=True)

    page = st.radio(
        "Navigate",
        [
            "Executive Summary",
            "Financial Collapse",
            "Operational Failure",
            "Consumer Trust Erosion",
            "Strategic Mistakes",
            "The Fatal Sequence",
        ],
        label_visibility="collapsed"
    )

    st.markdown('''
    <div style="padding: 1rem 0 0 0; margin-top: 1rem; border-top: 1px solid #e0e0e0;">
        <p style="font-size: 0.7rem; color: #999999; margin: 0; line-height: 1.6;">
            May 2, 2026<br>
            34 years of operations ended.<br>
            17,000 jobs lost.
        </p>
    </div>
    ''', unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — EXECUTIVE SUMMARY
# ═══════════════════════════════════════════════════════════════════════════════

if page == "Executive Summary":
    top_bar()

    st.markdown('''
    <div style="
        background: #003366;
        padding: 1.5rem 2rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
    ">
        <p style="
            font-size: 0.7rem;
            font-weight: 700;
            letter-spacing: 0.15em;
            text-transform: uppercase;
            color: #aac4e8;
            margin: 0 0 8px 0;
        ">EXECUTIVE BRIEFING &nbsp;|&nbsp; May 2, 2026</p>
        <p style="
            font-size: 1.1rem;
            color: #ffffff;
            margin: 0;
            line-height: 1.7;
        ">After 34 years of operations, Spirit Airlines ceased operations today.
        This brief explains exactly why — across 6 dimensions, backed by the data.</p>
    </div>
    ''', unsafe_allow_html=True)

    st.markdown('''
    <h1 style="font-size: 2rem; font-weight: 900; color: #111111; margin: 0 0 6px 0; line-height: 1.2;">
        Spirit failed because they had <span style="color: #003366;">ONE competitive advantage</span>
        and refused to build a <span style="color: #CC0000;">SECOND.</span>
    </h1>
    <p style="font-size: 1.05rem; color: #555555; margin: 0 0 2rem 0; font-style: italic;">
        When Delta and American copied their pricing model in 2017–2018, the timer started.
        It took 9 years to expire.
    </p>
    ''', unsafe_allow_html=True)

    # 6 KPI cards
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(kpi_card("LOST PRICE ADVANTAGE", "$0", "Cost advantage by Q2 2022. Spirit's CASM converged with Delta's. The model stopped working.", "#003366"), unsafe_allow_html=True)
    with c2:
        st.markdown(kpi_card("FINANCIAL LOSSES", "$5.9B", "Total losses 2020–2025. Last profitable quarter was Q4 2019. Six straight years of losses.", "#CC0000"), unsafe_allow_html=True)
    with c3:
        st.markdown(kpi_card("OPERATIONAL COLLAPSE", "48%", "On-time rate by end of 2024. Down from 74% in 2019. Customer trust evaporated.", "#E65100"), unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    c4, c5, c6 = st.columns(3)
    with c4:
        st.markdown(kpi_card("CONSUMER TRUST", "10th", "DOT complaint ranking 4 years running. Complaints per 100K passengers grew 7×.", "#6A1B9A"), unsafe_allow_html=True)
    with c5:
        st.markdown(kpi_card("STRATEGIC FAILURES", "2", "Mergers blocked, both lifelines. Frontier abandoned 2022. JetBlue blocked Jan 2024.", "#00695C"), unsafe_allow_html=True)
    with c6:
        st.markdown(kpi_card("FATAL EXTERNAL SHOCK", "$24B", "Industry fuel cost spike from Iran war. The straw. Spirit had no cash buffer left.", "#757575"), unsafe_allow_html=True)

    st.markdown("<div style='height:2rem'></div>", unsafe_allow_html=True)

    # Collapse Timeline
    st.markdown('<h2 style="font-size:1.4rem; font-weight:800; color:#111111; margin-bottom:0.4rem;">From Threat to Shutdown — 9 Years of Decline</h2>', unsafe_allow_html=True)

    _SHORT = {
        "Delta launches Basic Economy":            "Delta Basic Econ",
        "American launches Basic Economy":         "AA Basic Econ",
        "Last profitable quarter":                 "Last Profit Q",
        "COVID-19 pandemic begins":                "COVID-19",
        "Operational meltdown":                    "Ops Meltdown",
        "Frontier merger announced":               "Frontier Merger",
        "JetBlue counter-offers $3.8B":            "JetBlue $3.8B",
        "DOJ blocks JetBlue merger":               "DOJ Blocks Merger",
        "On-time performance below 50%":           "OTP <50%",
        "Bankruptcy #1 filed":                     "Bankruptcy #1",
        "4,000 jobs cut, 200 routes eliminated":   "4K Jobs Cut",
        "Bankruptcy #2 filed":                     "Bankruptcy #2",
        "Restructuring plan agreed":               "Restructure Plan",
        "Iran war — fuel prices spike":            "Fuel Spike",
        "Government bailout fails":                "Bailout Fails",
        "SHUTDOWN":                                "SHUTDOWN",
    }

    # Group events by year; years with 3+ events become single cluster markers
    _yr_buckets = defaultdict(list)
    for ev in STRATEGIC_EVENTS:
        _yr_buckets[int(ev["date_numeric"])].append(ev)
    _clustered = {yr for yr, evs in _yr_buckets.items() if len(evs) >= 3}

    fig_timeline = go.Figure()

    # Baseline
    fig_timeline.add_shape(
        type="line", x0=2016.5, x1=2027.2, y0=0.5, y1=0.5,
        line=dict(color="#cccccc", width=2)
    )

    added_cats = set()
    single_idx = 0
    for yr in sorted(_yr_buckets.keys()):
        evs = _yr_buckets[yr]

        if yr in _clustered:
            # Single grouped bubble for dense years (2024, 2026)
            x_pos = sum(e["date_numeric"] for e in evs) / len(evs)
            hover_text = "<br>".join(f"• {e['event']}" for e in evs)
            is_fatal = any(e["impact"] in ("FATAL", "TERMINAL") for e in evs)
            mk_color = "#CC0000" if is_fatal else "#003366"
            bg_color = "#fff0f0" if is_fatal else "#f0f4ff"

            fig_timeline.add_trace(go.Scatter(
                x=[x_pos], y=[0.5],
                mode="markers",
                marker=dict(size=28, color=mk_color, line=dict(width=3, color="#ffffff")),
                showlegend=False,
                customdata=[[f"{yr}: {len(evs)} Events", hover_text]],
                hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]}<extra></extra>"
            ))
            fig_timeline.add_annotation(
                x=x_pos, y=1.5,
                text=f"<b>{yr}</b><br>({len(evs)} events)",
                showarrow=True, arrowhead=2,
                arrowcolor=mk_color, arrowwidth=1.5,
                ax=0, ay=-36,
                font=dict(size=9, color=mk_color, family="Arial Black"),
                bgcolor=bg_color, bordercolor=mk_color,
                borderwidth=1, borderpad=4, align="center"
            )
        else:
            # Individual events with alternating above/below staggering
            for ev in evs:
                cat = ev["category"]
                color = CATEGORY_COLORS.get(cat, "#888888")
                short = _SHORT.get(ev["event"], ev["event"])
                show_legend = cat not in added_cats
                added_cats.add(cat)

                is_above = (single_idx % 2 == 0)
                marker_y = 0.72 if is_above else 0.28
                label_y  = 1.35 if is_above else -0.35
                single_idx += 1

                # Connector tick from baseline to marker
                fig_timeline.add_shape(
                    type="line",
                    x0=ev["date_numeric"], x1=ev["date_numeric"],
                    y0=0.5, y1=marker_y,
                    line=dict(color="#e0e0e0", width=1)
                )

                fig_timeline.add_trace(go.Scatter(
                    x=[ev["date_numeric"]], y=[marker_y],
                    mode="markers",
                    marker=dict(size=13, color=color, line=dict(width=2, color="#ffffff")),
                    name=cat, legendgroup=cat, showlegend=show_legend,
                    customdata=[[ev["event"], ev["description"]]],
                    hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]}<extra></extra>"
                ))

                fig_timeline.add_annotation(
                    x=ev["date_numeric"], y=label_y,
                    text=short,
                    showarrow=False,
                    textangle=-45,
                    font=dict(size=9, color="#111111"),
                    xanchor="left"   if is_above else "right",
                    yanchor="bottom" if is_above else "top"
                )

    fig_timeline.update_layout(
        **layout_defaults("",
            margin=dict(l=40, r=40, t=80, b=80),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.6,
                xanchor="center",
                x=0.5,
                bgcolor="#ffffff",
                bordercolor="#cccccc",
                borderwidth=1,
                font=dict(size=11, color="#111111")
            )
        ),
        height=400,
        xaxis=dict(
            **axis_cfg("Year"),
            range=[2016.5, 2027.2],
            tickvals=[2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026],
        ),
        yaxis=dict(
            showticklabels=False, showgrid=False,
            showline=False, zeroline=False,
            range=[-0.75, 2.0]
        ),
    )

    st.plotly_chart(fig_timeline, use_container_width=True)

    st.markdown(insight_box(
        "THE EXECUTIVE VERDICT",
        "This was a slow-motion failure with one acceleration moment.",
        "Spirit's death was structural — built into their business model the day Delta and American launched "
        "Basic Economy in 2017–2018. From that moment, Spirit had no path to long-term viability unless they "
        "fundamentally changed their business model — which they never did. The blocked JetBlue merger in "
        "January 2024 removed their final strategic option. After that, every quarter was a countdown. "
        "The Iran fuel spike was the trigger, not the cause."
    ), unsafe_allow_html=True)

    footer()

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — FINANCIAL COLLAPSE
# ═══════════════════════════════════════════════════════════════════════════════

elif page == "Financial Collapse":
    top_bar()

    st.markdown('<h1 style="font-size:1.9rem; font-weight:900; color:#111111; margin:0 0 4px 0;">The Numbers That Killed Spirit Airlines</h1>', unsafe_allow_html=True)
    st.markdown('<p style="font-size:1rem; color:#555555; margin:0 0 1.5rem 0; font-style:italic;">From $8M profit to $5.9B loss in 6 years</p>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(kpi_card("TOTAL LOSSES 2020–2025", "$5.9B", "Last profitable quarter: Q4 2019", "#CC0000"), unsafe_allow_html=True)
    with c2:
        st.markdown(kpi_card("TOTAL DEBT AT BANKRUPTCY", "$8.1B", "Vs $8.6B in assets — paper-thin solvency", "#CC0000"), unsafe_allow_html=True)
    with c3:
        st.markdown(kpi_card("CASH REMAINING Q1 2025", "$22M", "Down from $890M in 2019 — 97% gone", "#E65100"), unsafe_allow_html=True)
    with c4:
        st.markdown(kpi_card("MONTHLY AIRCRAFT LEASE", "$326K", "166 leased planes — fixed cost trap", "#003366"), unsafe_allow_html=True)

    st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)

    # Chart 1 — Revenue vs Costs
    fin_df = get_financial_df()
    quarters = fin_df["quarter"].tolist()
    x_idx = list(range(len(quarters)))

    fig_rev = go.Figure()

    # Shaded gap (costs > revenue)
    fig_rev.add_trace(go.Scatter(
        x=quarters + quarters[::-1],
        y=fin_df["op_cost"].tolist() + fin_df["revenue"].tolist()[::-1],
        fill="toself",
        fillcolor="rgba(204,0,0,0.12)",
        line=dict(color="rgba(255,255,255,0)"),
        showlegend=True,
        name="Cost Exceeds Revenue",
        hoverinfo="skip"
    ))

    fig_rev.add_trace(go.Scatter(
        x=quarters, y=fin_df["revenue"],
        mode="lines+markers",
        name="Revenue",
        line=dict(color="#003366", width=3),
        marker=dict(size=5),
        hovertemplate="<b>%{x}</b><br>Revenue: $%{y}M<extra></extra>"
    ))

    fig_rev.add_trace(go.Scatter(
        x=quarters, y=fin_df["op_cost"],
        mode="lines+markers",
        name="Operating Cost",
        line=dict(color="#CC0000", width=3),
        marker=dict(size=5),
        hovertemplate="<b>%{x}</b><br>Operating Cost: $%{y}M<extra></extra>"
    ))

    fig_rev.add_annotation(
        x="Q1 2021", y=900,
        text="Costs permanently exceed revenue<br>— point of no return",
        showarrow=True, arrowhead=2, arrowcolor="#CC0000",
        font=dict(size=11, color="#CC0000", family="Arial Black"),
        bgcolor="#fff0f0", bordercolor="#CC0000", borderwidth=1, borderpad=6,
        ax=80, ay=-60
    )

    fig_rev.update_layout(
        **layout_defaults("The Scissors — When Costs Outran Revenue"),
        height=420,
        xaxis=dict(**axis_cfg("Quarter"), tickangle=45, tickmode="array",
                   tickvals=quarters[::2], ticktext=quarters[::2]),
        yaxis=axis_cfg("Quarterly Amount ($M)")
    )
    st.plotly_chart(fig_rev, use_container_width=True)

    # Chart 2 — Cash + Debt side by side
    col_cash, col_debt = st.columns(2)

    with col_cash:
        fig_cash = go.Figure()

        cash_vals = fin_df["cash"].tolist()
        colors_cash = ["#2E7D32" if v > 200 else ("#F57F17" if v > 100 else "#CC0000") for v in cash_vals]

        fig_cash.add_trace(go.Scatter(
            x=quarters, y=cash_vals,
            mode="lines+markers",
            line=dict(color="#CC0000", width=3),
            marker=dict(size=7, color=colors_cash, line=dict(width=1, color="#ffffff")),
            name="Cash on Hand",
            hovertemplate="<b>%{x}</b><br>Cash: $%{y}M<extra></extra>"
        ))

        fig_cash.add_hline(
            y=100, line=dict(color="#E65100", width=2, dash="dash"),
            annotation_text="Below safe operating threshold",
            annotation_font=dict(size=10, color="#E65100"),
            annotation_position="top right"
        )

        fig_cash.update_layout(
            **layout_defaults("Cash Position Decline"),
            height=380,
            xaxis=dict(**axis_cfg("Quarter"), tickangle=45, tickmode="array",
                       tickvals=quarters[::4], ticktext=quarters[::4]),
            yaxis=axis_cfg("Cash on Hand ($M)"),
            showlegend=False
        )
        st.plotly_chart(fig_cash, use_container_width=True)

    with col_debt:
        fig_debt = go.Figure()

        fig_debt.add_trace(go.Scatter(
            x=quarters, y=fin_df["debt"],
            mode="lines+markers",
            line=dict(color="#6A1B9A", width=3),
            marker=dict(size=6),
            name="Total Debt",
            hovertemplate="<b>%{x}</b><br>Debt: $%{y}B<extra></extra>"
        ))

        for bk_q, bk_label, bk_y, bk_ax in [
            ("Q4 2024", "Bankruptcy #1", 8.1, -50),
            ("Q3 2025", "Bankruptcy #2", 8.1, 50),
        ]:
            q_match = quarters[-2] if bk_q == "Q3 2025" else "Q4 2024"
            idx = quarters.index(q_match) if q_match in quarters else len(quarters)-1
            fig_debt.add_annotation(
                x=quarters[idx], y=fin_df["debt"].iloc[idx],
                text=bk_label,
                showarrow=True, arrowhead=2, arrowcolor="#CC0000",
                font=dict(size=10, color="#CC0000", family="Arial Black"),
                bgcolor="#fff0f0", bordercolor="#CC0000", borderwidth=1, borderpad=5,
                ax=bk_ax, ay=-40
            )

        fig_debt.update_layout(
            **layout_defaults("The Debt Spiral"),
            height=380,
            xaxis=dict(**axis_cfg("Quarter"), tickangle=45, tickmode="array",
                       tickvals=quarters[::4], ticktext=quarters[::4]),
            yaxis=axis_cfg("Total Debt ($B)"),
            showlegend=False
        )
        st.plotly_chart(fig_debt, use_container_width=True)

    # Chart 3 — CASM Analysis
    st.markdown('<h3 style="font-size:1.2rem; font-weight:800; color:#111111; margin:1rem 0 0.3rem 0;">The Death of the Cost Advantage</h3>', unsafe_allow_html=True)

    fig_casm = go.Figure()

    casm_colors = {
        "Spirit":    ("#FFD700", 3, "solid"),
        "Delta":     ("#003366", 2.5, "solid"),
        "Southwest": ("#304CB2", 2.5, "solid"),
        "American":  ("#CC0000", 2.5, "solid"),
    }

    spirit_casm = fin_df["casm"].tolist()
    fig_casm.add_trace(go.Scatter(
        x=quarters, y=spirit_casm,
        mode="lines+markers",
        name="Spirit Airlines",
        line=dict(color="#FFD700", width=3),
        marker=dict(size=5, color="#FFD700", line=dict(width=1, color="#333333")),
        hovertemplate="<b>Spirit %{x}</b><br>CASM: %{y}¢<extra></extra>"
    ))

    for airline, vals in PEER_CASM.items():
        color, width, dash = casm_colors[airline]
        fig_casm.add_trace(go.Scatter(
            x=quarters, y=vals[:len(quarters)],
            mode="lines",
            name=airline,
            line=dict(color=color, width=width, dash=dash),
            hovertemplate=f"<b>{airline} %{{x}}</b><br>CASM: %{{y}}¢<extra></extra>"
        ))

    # Annotation: Spirit crosses Southwest (~Q2 2021)
    fig_casm.add_annotation(
        x="Q2 2021", y=13.4,
        text="Spirit's cost advantage<br>disappears",
        showarrow=True, arrowhead=2, arrowcolor="#303F9F",
        font=dict(size=10, color="#303F9F", family="Arial Black"),
        bgcolor="#e8eaf6", bordercolor="#303F9F", borderwidth=1, borderpad=5,
        ax=-80, ay=-50
    )

    # Annotation: Spirit crosses Delta (~Q1 2022)
    fig_casm.add_annotation(
        x="Q3 2022", y=14.6,
        text="Spirit now costs MORE<br>to operate than Delta",
        showarrow=True, arrowhead=2, arrowcolor="#CC0000",
        font=dict(size=10, color="#CC0000", family="Arial Black"),
        bgcolor="#fff0f0", bordercolor="#CC0000", borderwidth=1, borderpad=5,
        ax=80, ay=-50
    )

    fig_casm.update_layout(
        **layout_defaults("The Death of the Cost Advantage — CASM Comparison",
            legend=dict(
                bgcolor="#ffffff", bordercolor="#cccccc", borderwidth=1,
                font=dict(size=12, color="#111111"),
                orientation="h", yanchor="bottom", y=-0.35, xanchor="center", x=0.5
            )
        ),
        height=440,
        xaxis=dict(**axis_cfg("Quarter"), tickangle=45, tickmode="array",
                   tickvals=quarters[::2], ticktext=quarters[::2]),
        yaxis=axis_cfg("Cost Per Available Seat Mile (cents)"),
    )
    st.plotly_chart(fig_casm, use_container_width=True)

    st.markdown(insight_box(
        "FINANCIAL ROOT CAUSE",
        "Spirit's economics stopped working in 2022.",
        "When Spirit's CASM converged with Delta's at $14.20 per seat mile, the entire low-cost premise of the "
        "business collapsed. A budget airline with legacy-carrier costs has no economic reason to exist. Spirit was "
        "selling $89 seats that cost $14+ per mile to operate — while collecting far less revenue per seat than "
        "carriers with premium cabins, corporate contracts, and loyalty ecosystems. From Q2 2022 onward, every "
        "flight Spirit operated lost money on average. Every. Single. Flight."
    ), unsafe_allow_html=True)

    footer()

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — OPERATIONAL FAILURE
# ═══════════════════════════════════════════════════════════════════════════════

elif page == "Operational Failure":
    top_bar()

    st.markdown('<h1 style="font-size:1.9rem; font-weight:900; color:#111111; margin:0 0 4px 0;">How Operations Killed The Brand</h1>', unsafe_allow_html=True)
    st.markdown('<p style="font-size:1rem; color:#555555; margin:0 0 1.5rem 0; font-style:italic;">The 18-month warning before bankruptcy</p>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(kpi_card("ON-TIME PERFORMANCE", "74% → 48%", "Worst major airline in U.S. by 2024", "#CC0000"), unsafe_allow_html=True)
    with c2:
        st.markdown(kpi_card("CANCELLATION RATE", "2% → 12%", "6× increase. Industry average: 2%", "#E65100"), unsafe_allow_html=True)
    with c3:
        st.markdown(kpi_card("AVERAGE DELAY", "18 min → 53 min", "Spirit's delays became 6× longer", "#E65100"), unsafe_allow_html=True)
    with c4:
        st.markdown(kpi_card("BELOW DOT THRESHOLD", "33%", "Below industry standard 22 quarters running", "#6A1B9A"), unsafe_allow_html=True)

    st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)

    # Chart 1 — On-Time Performance
    ops_df = get_operational_df()
    quarters = ops_df["quarter"].tolist()

    fig_ot = go.Figure()

    peer_colors = {
        "Delta":     "#003366",
        "American":  "#CC0000",
        "Southwest": "#304CB2",
    }

    fig_ot.add_trace(go.Scatter(
        x=quarters, y=ops_df["on_time"],
        mode="lines+markers",
        name="Spirit Airlines",
        line=dict(color="#FFD700", width=3.5),
        marker=dict(size=5, color="#FFD700", line=dict(width=1, color="#333333")),
        hovertemplate="<b>Spirit %{x}</b><br>On-Time: %{y}%<extra></extra>"
    ))

    for airline, vals in PEER_ONTIME_QUARTERLY.items():
        fig_ot.add_trace(go.Scatter(
            x=quarters, y=vals[:len(quarters)],
            mode="lines",
            name=airline,
            line=dict(color=peer_colors[airline], width=2),
            hovertemplate=f"<b>{airline} %{{x}}</b><br>On-Time: %{{y}}%<extra></extra>"
        ))

    fig_ot.add_hline(
        y=60, line=dict(color="#CC0000", width=2, dash="dash"),
        annotation_text="60% threshold — passenger confidence collapse zone",
        annotation_font=dict(size=10, color="#CC0000"),
        annotation_position="top right"
    )

    fig_ot.update_layout(
        **layout_defaults("On-Time Performance — Spirit's Free Fall",
            legend=dict(
                bgcolor="#ffffff", bordercolor="#cccccc", borderwidth=1,
                font=dict(size=12, color="#111111"),
                orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5
            )
        ),
        height=440,
        xaxis=dict(**axis_cfg("Quarter"), tickangle=45, tickmode="array",
                   tickvals=quarters[::2], ticktext=quarters[::2]),
        yaxis=dict(**axis_cfg("On-Time Performance (%)"), range=[40, 92]),
    )
    st.plotly_chart(fig_ot, use_container_width=True)

    # Chart 2 — Cancel + Delay
    col_cancel, col_delay = st.columns(2)

    with col_cancel:
        cancel_df = get_peer_cancel_df()
        years = sorted(cancel_df["year"].unique())
        airlines = ["Spirit", "Delta", "American", "Southwest"]
        bar_colors = {"Spirit": "#FFD700", "Delta": "#003366", "American": "#CC0000", "Southwest": "#304CB2"}

        fig_cancel = go.Figure()
        for airline in airlines:
            adf = cancel_df[cancel_df["airline"] == airline]
            fig_cancel.add_trace(go.Bar(
                x=adf["year"].astype(str),
                y=adf["cancel"],
                name=airline,
                marker_color=bar_colors[airline],
                marker_line=dict(width=1, color="#ffffff"),
                hovertemplate=f"<b>{airline} %{{x}}</b><br>Cancellations: %{{y}}%<extra></extra>"
            ))

        fig_cancel.update_layout(
            **layout_defaults("Cancellation Rate Comparison",
                legend=dict(
                    bgcolor="#ffffff", bordercolor="#cccccc", borderwidth=1,
                    font=dict(size=11, color="#111111")
                )
            ),
            height=380,
            barmode="group",
            xaxis=axis_cfg("Year"),
            yaxis=axis_cfg("Cancellation Rate (%)"),
        )
        st.plotly_chart(fig_cancel, use_container_width=True)

    with col_delay:
        fig_delay = go.Figure()

        fig_delay.add_trace(go.Scatter(
            x=quarters, y=ops_df["avg_delay"],
            mode="lines+markers",
            name="Spirit Airlines",
            line=dict(color="#FFD700", width=3),
            marker=dict(size=5, color="#FFD700", line=dict(width=1, color="#333333")),
            hovertemplate="<b>Spirit %{x}</b><br>Avg Delay: %{y} min<extra></extra>"
        ))

        delta_delays = PEER_DELAY_QUARTERLY["Delta"]
        fig_delay.add_trace(go.Scatter(
            x=quarters, y=delta_delays[:len(quarters)],
            mode="lines",
            name="Delta",
            line=dict(color="#003366", width=2),
            hovertemplate="<b>Delta %{x}</b><br>Avg Delay: %{y} min<extra></extra>"
        ))

        fig_delay.add_annotation(
            x="Q3 2019", y=24.8,
            text="Gap: ~4 min",
            showarrow=False,
            font=dict(size=10, color="#555555"),
            bgcolor="#f5f5f5", bordercolor="#cccccc", borderwidth=1, borderpad=4
        )
        fig_delay.add_annotation(
            x="Q1 2025", y=61.4,
            text="Gap: 46+ min",
            showarrow=True, arrowhead=2, arrowcolor="#CC0000",
            font=dict(size=10, color="#CC0000", family="Arial Black"),
            bgcolor="#fff0f0", bordercolor="#CC0000", borderwidth=1, borderpad=4,
            ax=-60, ay=-40
        )

        fig_delay.update_layout(
            **layout_defaults("Average Delay — Spirit vs Delta",
                legend=dict(
                    bgcolor="#ffffff", bordercolor="#cccccc", borderwidth=1,
                    font=dict(size=12, color="#111111")
                )
            ),
            height=380,
            xaxis=dict(**axis_cfg("Quarter"), tickangle=45, tickmode="array",
                       tickvals=quarters[::4], ticktext=quarters[::4]),
            yaxis=axis_cfg("Average Delay (minutes)"),
        )
        st.plotly_chart(fig_delay, use_container_width=True)

    st.markdown(insight_box(
        "OPERATIONAL ROOT CAUSE",
        "Spirit entered an inescapable death spiral in Q2 2021.",
        "The mechanics worked like this: poor operations created passenger complaints. Complaints damaged brand "
        "reputation. Reputation damage drove price-sensitive passengers to alternatives. Lower load factors "
        "increased per-seat costs. Higher costs made fares less competitive. Less competitive fares brought fewer "
        "passengers. The loop reinforced itself every quarter starting in mid-2021. By the time Spirit's on-time "
        "performance dropped below 60% in late 2021, the operational damage to the brand was permanent. "
        "No cost-cutting plan could restore passenger trust once it was lost."
    ), unsafe_allow_html=True)

    footer()

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — CONSUMER TRUST EROSION
# ═══════════════════════════════════════════════════════════════════════════════

elif page == "Consumer Trust Erosion":
    top_bar()

    st.markdown('<h1 style="font-size:1.9rem; font-weight:900; color:#111111; margin:0 0 4px 0;">What Customers Were Telling Us</h1>', unsafe_allow_html=True)
    st.markdown('<p style="font-size:1rem; color:#555555; margin:0 0 1.5rem 0; font-style:italic;">Sentiment data was a leading indicator of airline failure</p>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(kpi_card("DOT COMPLAINT RANKING", "10th of 10", "Last place 4 years in a row 2021–2024", "#CC0000"), unsafe_allow_html=True)
    with c2:
        st.markdown(kpi_card("COMPLAINT VOLUME INCREASE", "7×", "From 18 to 128 complaints per 100K passengers", "#E65100"), unsafe_allow_html=True)
    with c3:
        st.markdown(kpi_card("TRUSTPILOT SCORE 2024", "1.4 / 5.0", "Down from 2.1 in 2019", "#6A1B9A"), unsafe_allow_html=True)
    with c4:
        st.markdown(kpi_card("CUSTOMER SATISFACTION 2024", "36%", "Down from 58% in 2019", "#003366"), unsafe_allow_html=True)

    st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)

    # Chart 1 — Complaint volume
    sent_df = get_sentiment_df()

    fig_complaints = go.Figure()
    fig_complaints.add_trace(go.Scatter(
        x=sent_df["year"], y=sent_df["complaints_per_100k"],
        mode="lines+markers",
        line=dict(color="#CC0000", width=3),
        marker=dict(size=10, color="#CC0000"),
        name="Complaints per 100K",
        hovertemplate="<b>%{x}</b><br>Complaints per 100K: %{y}<extra></extra>"
    ))

    fig_complaints.add_annotation(
        x=2021, y=74.8,
        text="Operational meltdown summer 2021 —<br>complaints surge 300% above 2019 baseline",
        showarrow=True, arrowhead=2, arrowcolor="#E65100",
        font=dict(size=10, color="#E65100", family="Arial Black"),
        bgcolor="#fff8f0", bordercolor="#E65100", borderwidth=1, borderpad=5,
        ax=120, ay=-50
    )

    fig_complaints.add_annotation(
        x=2024, y=128.4,
        text="7× increase from 2019 baseline",
        showarrow=True, arrowhead=2, arrowcolor="#CC0000",
        font=dict(size=10, color="#CC0000", family="Arial Black"),
        bgcolor="#fff0f0", bordercolor="#CC0000", borderwidth=1, borderpad=5,
        ax=-100, ay=-40
    )

    fig_complaints.update_layout(
        **layout_defaults("Customer Complaints — The Trust Collapse"),
        height=380,
        xaxis=dict(**axis_cfg("Year"), tickvals=sent_df["year"].tolist()),
        yaxis=axis_cfg("Complaints per 100,000 Passengers"),
        showlegend=False
    )
    st.plotly_chart(fig_complaints, use_container_width=True)

    # Chart 2 — DOT Rank + Complaint categories
    col_rank, col_cats = st.columns(2)

    with col_rank:
        fig_rank = go.Figure()
        fig_rank.add_trace(go.Bar(
            x=sent_df["dot_rank"],
            y=sent_df["year"].astype(str),
            orientation="h",
            marker_color="#CC0000",
            marker_line=dict(width=1, color="#990000"),
            text=sent_df["dot_rank"].map(lambda v: f"Rank {v} of 10"),
            textposition="outside",
            textfont=dict(size=11, color="#111111"),
            hovertemplate="<b>%{y}</b><br>DOT Rank: %{x} of 10<extra></extra>"
        ))
        fig_rank.update_layout(
            **layout_defaults("DOT Complaint Ranking by Year"),
            height=360,
            xaxis=dict(**axis_cfg("Ranking (10 = worst)"), range=[0, 12]),
            yaxis=axis_cfg("Year"),
            showlegend=False
        )
        st.plotly_chart(fig_rank, use_container_width=True)

    with col_cats:
        comp_df = get_complaint_df()
        red_gradient = ["#FF6B6B", "#E53E3E", "#CC0000", "#B71C1C", "#7B0000"]
        comp_df_sorted = comp_df.sort_values("pct")

        fig_cats = go.Figure()
        fig_cats.add_trace(go.Bar(
            x=comp_df_sorted["pct"],
            y=comp_df_sorted["category"],
            orientation="h",
            marker_color=red_gradient[:len(comp_df_sorted)],
            marker_line=dict(width=1, color="#ffffff"),
            text=[f"{v}%" for v in comp_df_sorted["pct"]],
            textposition="outside",
            textfont=dict(size=11, color="#111111"),
            hovertemplate="<b>%{y}</b><br>Share: %{x}%<extra></extra>"
        ))
        fig_cats.update_layout(
            **layout_defaults("What Customers Were Complaining About — 2024",
                margin=dict(l=180, r=60, t=70, b=60)
            ),
            height=360,
            xaxis=dict(**axis_cfg("% of Total Complaints"), range=[0, 42]),
            yaxis=axis_cfg("Complaint Category"),
            showlegend=False,
        )
        st.plotly_chart(fig_cats, use_container_width=True)

    st.markdown(insight_box(
        "CONSUMER ROOT CAUSE",
        "Spirit ran a negative loyalty flywheel.",
        "Price attracted passengers. Poor service created complaints. Complaints damaged reputation. Reputation "
        "damage meant only the most price-desperate passengers continued returning. The most price-desperate "
        "passengers are also the least profitable, the most likely to dispute fees, and the first to leave when "
        "a cheaper option appears. When Delta and American launched Basic Economy at near-Spirit prices, those "
        "remaining customers had no reason to stay. Spirit had been training their customer base for 9 years "
        "to leave at the first opportunity. They did."
    ), unsafe_allow_html=True)

    footer()

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 5 — STRATEGIC MISTAKES
# ═══════════════════════════════════════════════════════════════════════════════

elif page == "Strategic Mistakes":
    top_bar()

    st.markdown('<h1 style="font-size:1.9rem; font-weight:900; color:#111111; margin:0 0 4px 0;">The Three Decisions That Sealed Spirit\'s Fate</h1>', unsafe_allow_html=True)
    st.markdown('<p style="font-size:1rem; color:#555555; margin:0 0 1.5rem 0; font-style:italic;">Strategic errors that compounded into an inevitable collapse</p>', unsafe_allow_html=True)

    st.markdown(strategy_card(
        "STRATEGIC ERROR #1 — 2017 to 2024",
        "When Delta copied your pricing model, you needed a Plan B. Spirit had none.",
        "From the moment Delta launched Basic Economy in February 2017, Spirit had a clear strategic imperative: "
        "develop a second competitive advantage beyond price. Operational reliability, service quality, network "
        "breadth, loyalty ecosystem, corporate accounts — any of these could have created a defensible position. "
        "Spirit chose to double down on price-only competition for seven more years. By the time they pivoted, "
        "the timing was decided by bankruptcy court, not strategy."
    ), unsafe_allow_html=True)

    st.markdown(strategy_card(
        "STRATEGIC ERROR #2 — 2022 to 2024",
        "Spirit had no Plan B if regulators said no. Regulators said no.",
        "Between July 2022 and January 2024, Spirit oriented its entire strategic direction around the JetBlue "
        "acquisition. When the DOJ blocked the merger on January 16, 2024, Spirit's stock fell 47% in hours. "
        "Two crucial years had been spent on a deal that ultimately failed. The opportunity cost was catastrophic — "
        "Spirit could have used those two years to fundamentally restructure operations, modernize their fleet, "
        "or pursue smaller strategic alternatives. Instead, when the merger fell apart, Spirit had no Plan B "
        "and only $98M in cash."
    ), unsafe_allow_html=True)

    st.markdown(strategy_card(
        "STRATEGIC ERROR #3 — 2020 to 2022",
        "Spirit grew their aircraft count from 145 to 166 while losing money every quarter. The leases became an anchor.",
        "Even as Spirit posted continuous quarterly losses from 2020 onward, the airline expanded its fleet from "
        "145 to 166 leased aircraft. Each Airbus A320 carried a $326,000 monthly lease obligation. By 2024, "
        "Spirit was paying $54M monthly in lease costs alone — for planes increasingly sitting on the ground "
        "as routes were cut. The fleet that was supposed to enable growth became the fixed cost that prevented "
        "restructuring. By bankruptcy #2, 70 of their 166 aircraft were grounded but still generating lease bills."
    ), unsafe_allow_html=True)

    st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)
    st.markdown('<h3 style="font-size:1.2rem; font-weight:800; color:#111111; margin:0.5rem 0;">Strategic Decision Timeline</h3>', unsafe_allow_html=True)

    # Strategic timeline chart
    _STRAT_SHORT = {
        "Delta: Basic Economy\n(no strategic response)":              "Delta Basic Econ",
        "AA: Basic Economy\n(no strategic response)":                 "AA Basic Econ",
        "2018–2021: Continued\nprice-only competition\n(strategic vacuum)": "Price-Only Strat",
        "Frontier merger\nannounced":                                 "Frontier Merger",
        "JetBlue\ncounter-bid $3.8B":                                "JetBlue $3.8B",
        "DOJ trial\nbegins":                                         "DOJ Trial",
        "Merger blocked\n— Plan B expires":                          "DOJ Blocks",
        "Bankruptcy #1":                                              "Bankruptcy #1",
        "Bankruptcy #2":                                              "Bankruptcy #2",
        "SHUTDOWN":                                                   "SHUTDOWN",
    }

    decision_points = [
        {"date": 2017.08, "label": "Delta: Basic Economy\n(no strategic response)", "type": "threat"},
        {"date": 2017.83, "label": "AA: Basic Economy\n(no strategic response)", "type": "threat"},
        {"date": 2019.50, "label": "2018–2021: Continued\nprice-only competition\n(strategic vacuum)", "type": "vacuum"},
        {"date": 2022.08, "label": "Frontier merger\nannounced", "type": "strategic"},
        {"date": 2022.50, "label": "JetBlue\ncounter-bid $3.8B", "type": "strategic"},
        {"date": 2023.75, "label": "DOJ trial\nbegins", "type": "regulatory"},
        {"date": 2024.04, "label": "Merger blocked\n— Plan B expires", "type": "fatal"},
        {"date": 2024.83, "label": "Bankruptcy #1", "type": "fatal"},
        {"date": 2025.58, "label": "Bankruptcy #2", "type": "fatal"},
        {"date": 2026.33, "label": "SHUTDOWN", "type": "terminal"},
    ]

    type_colors = {
        "threat":     "#003366",
        "vacuum":     "#757575",
        "strategic":  "#00695C",
        "regulatory": "#6A1B9A",
        "fatal":      "#CC0000",
        "terminal":   "#000000",
    }

    type_names = {
        "threat":     "Competitive Threat",
        "vacuum":     "Strategic Vacuum",
        "strategic":  "Strategic Move",
        "regulatory": "Regulatory",
        "fatal":      "Fatal Event",
        "terminal":   "Terminal",
    }

    fig_strat = go.Figure()

    fig_strat.add_shape(
        type="line", x0=2016.5, x1=2027.0, y0=0.5, y1=0.5,
        line=dict(color="#cccccc", width=2)
    )

    shown_types = set()
    for i, dp in enumerate(decision_points):
        t = dp["type"]
        color = type_colors[t]
        show_leg = t not in shown_types
        shown_types.add(t)
        short = _STRAT_SHORT.get(dp["label"], dp["label"].split("\n")[0])

        is_above = (i % 2 == 0)
        marker_y = 0.72 if is_above else 0.28
        label_y  = 1.35 if is_above else -0.35

        # Connector tick
        fig_strat.add_shape(
            type="line",
            x0=dp["date"], x1=dp["date"],
            y0=0.5, y1=marker_y,
            line=dict(color="#e0e0e0", width=1)
        )

        fig_strat.add_trace(go.Scatter(
            x=[dp["date"]], y=[marker_y],
            mode="markers",
            marker=dict(size=16, color=color, line=dict(width=2, color="#ffffff")),
            name=type_names[t], legendgroup=t, showlegend=show_leg,
            hovertemplate=(
                f"<b>{dp['label'].replace(chr(10), ' ')}</b>"
                f"<br>Year: {dp['date']:.2f}<extra></extra>"
            )
        ))

        fig_strat.add_annotation(
            x=dp["date"], y=label_y,
            text=short,
            showarrow=False,
            textangle=-45,
            font=dict(size=9, color="#111111"),
            xanchor="left"   if is_above else "right",
            yanchor="bottom" if is_above else "top"
        )

    fig_strat.update_layout(
        **layout_defaults("",
            margin=dict(l=40, r=40, t=80, b=80),
            legend=dict(
                orientation="h", yanchor="bottom", y=-0.6,
                xanchor="center", x=0.5,
                bgcolor="#ffffff", bordercolor="#cccccc", borderwidth=1,
                font=dict(size=11, color="#111111")
            )
        ),
        height=400,
        xaxis=dict(
            **axis_cfg("Year"),
            range=[2016.5, 2027.0],
            tickvals=[2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026]
        ),
        yaxis=dict(
            showticklabels=False, showgrid=False, showline=False,
            zeroline=False, range=[-0.75, 2.0]
        ),
    )
    st.plotly_chart(fig_strat, use_container_width=True)

    footer()

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 6 — THE FATAL SEQUENCE
# ═══════════════════════════════════════════════════════════════════════════════

elif page == "The Fatal Sequence":
    top_bar()

    st.markdown('<h1 style="font-size:1.9rem; font-weight:900; color:#111111; margin:0 0 4px 0;">How It All Came Together</h1>', unsafe_allow_html=True)
    st.markdown('<p style="font-size:1rem; color:#555555; margin:0 0 1.5rem 0; font-style:italic;">The 9-year sequence that destroyed an American airline</p>', unsafe_allow_html=True)

    # Causal Flow using styled HTML
    st.markdown('<h3 style="font-size:1.1rem; font-weight:800; color:#111111; margin:0 0 1rem 0;">The Causal Chain — From Threat to Shutdown</h3>', unsafe_allow_html=True)

    # Build the chain in a 3-column layout
    col_a, col_b, col_c = st.columns([1, 0.08, 1])

    with col_a:
        left_steps = CAUSAL_STEPS[:8]
        html_chain_left = ""
        for step in left_steps:
            html_chain_left += f'''
            <div style="
                background: {step["color"]};
                color: {step["text_color"]};
                border-radius: 10px;
                padding: 0.75rem 1.1rem;
                margin-bottom: 4px;
                font-weight: 700;
                font-size: 0.88rem;
                line-height: 1.3;
                box-shadow: 0 1px 4px rgba(0,0,0,0.15);
            ">
                <span style="opacity:0.7; font-size:0.7rem; display:block; margin-bottom:2px;">
                    STEP {step["step"]}
                </span>
                {step["text"]}
            </div>
            <div style="
                text-align:center; font-size:1.4rem;
                color:#555555; line-height:1;
                margin: 2px 0;
            ">↓</div>
            '''
        st.markdown(html_chain_left, unsafe_allow_html=True)

    with col_b:
        st.markdown('')

    with col_c:
        right_steps = CAUSAL_STEPS[8:]
        html_chain_right = ""
        for i, step in enumerate(right_steps):
            html_chain_right += f'''
            <div style="
                background: {step["color"]};
                color: {step["text_color"]};
                border-radius: 10px;
                padding: 0.75rem 1.1rem;
                margin-bottom: 4px;
                font-weight: 700;
                font-size: 0.88rem;
                line-height: 1.3;
                box-shadow: 0 1px 4px rgba(0,0,0,0.15);
            ">
                <span style="opacity:0.7; font-size:0.7rem; display:block; margin-bottom:2px;">
                    STEP {step["step"]}
                </span>
                {step["text"]}
            </div>
            '''
            if i < len(right_steps) - 1:
                html_chain_right += '''<div style="
                    text-align:center; font-size:1.4rem;
                    color:#555555; line-height:1;
                    margin: 2px 0;
                ">↓</div>'''
        st.markdown(html_chain_right, unsafe_allow_html=True)

    st.markdown("<div style='height:2rem'></div>", unsafe_allow_html=True)

    # Two insight boxes side by side
    col_prox, col_struct = st.columns(2)

    with col_prox:
        st.markdown(insight_box(
            "THE PROXIMATE CAUSE",
            "Fuel costs from the Iran war",
            "On April 28, 2026, jet fuel costs spiked sharply due to the Iran war. By May 1, talks with the "
            "Trump administration on a $500M bailout collapsed. On May 2, Spirit announced shutdown. The "
            "proximate cause is clear: a fuel cost shock that Spirit could not absorb."
        ), unsafe_allow_html=True)

    with col_struct:
        st.markdown(insight_box(
            "THE STRUCTURAL CAUSE",
            "A business model that stopped working in 2017",
            "Spirit was a dead company walking from the moment Delta launched Basic Economy. Everything between "
            "2017 and May 2026 was the working out of this fundamental fact. The bankruptcies, the service "
            "decline, the customer churn, the merger failures — all of these were symptoms. The disease was "
            "structural. Spirit could not exist profitably in a market where legacy carriers matched their "
            "prices while offering more reliable service, broader networks, and loyalty ecosystems."
        ), unsafe_allow_html=True)

    # Final statement
    st.markdown('''
    <div style="
        background: #003366;
        color: #ffffff;
        padding: 2rem 2.5rem;
        border-radius: 14px;
        margin: 2rem 0 1rem 0;
        text-align: center;
    ">
        <p style="
            font-size: 1.25rem;
            font-weight: 700;
            color: #ffffff;
            line-height: 1.7;
            margin: 0;
        ">
            Spirit Airlines did not fail because of one bad decision.<br>
            Spirit Airlines failed because their business model was
            <span style="color:#FFD700;">structurally obsolete</span>
            the day Delta launched Basic Economy in February 2017.<br>
            <span style="font-style: italic; font-weight: 400; font-size: 1.1rem; color: #aac4e8;">
                Everything else was the math working itself out.
            </span>
        </p>
    </div>
    ''', unsafe_allow_html=True)

    footer()
