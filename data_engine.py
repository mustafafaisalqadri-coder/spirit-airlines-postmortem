import pandas as pd
import numpy as np

# ── DATASET 1: FINANCIAL HISTORY (quarterly 2019-2025) ──────────────────────

FINANCIAL_RAW = [
    {"quarter": "Q1 2019", "year": 2019, "q": 1, "revenue": 960,  "op_cost": 890,  "net_income": 12,   "debt": 1.2, "cash": 890, "casm": 11.4, "rasm": 12.8},
    {"quarter": "Q2 2019", "year": 2019, "q": 2, "revenue": 1080, "op_cost": 990,  "net_income": 18,   "debt": 1.3, "cash": 920, "casm": 11.2, "rasm": 12.6},
    {"quarter": "Q3 2019", "year": 2019, "q": 3, "revenue": 1140, "op_cost": 1020, "net_income": 25,   "debt": 1.4, "cash": 880, "casm": 11.0, "rasm": 12.5},
    {"quarter": "Q4 2019", "year": 2019, "q": 4, "revenue": 890,  "op_cost": 840,  "net_income": 8,    "debt": 1.5, "cash": 860, "casm": 11.5, "rasm": 12.4},
    {"quarter": "Q1 2020", "year": 2020, "q": 1, "revenue": 780,  "op_cost": 820,  "net_income": -180, "debt": 1.8, "cash": 720, "casm": 12.4, "rasm": 11.2},
    {"quarter": "Q2 2020", "year": 2020, "q": 2, "revenue": 180,  "op_cost": 420,  "net_income": -460, "debt": 2.4, "cash": 580, "casm": 18.2, "rasm": 8.4},
    {"quarter": "Q3 2020", "year": 2020, "q": 3, "revenue": 420,  "op_cost": 580,  "net_income": -380, "debt": 2.8, "cash": 480, "casm": 14.8, "rasm": 10.2},
    {"quarter": "Q4 2020", "year": 2020, "q": 4, "revenue": 380,  "op_cost": 520,  "net_income": -290, "debt": 3.1, "cash": 420, "casm": 14.2, "rasm": 10.4},
    {"quarter": "Q1 2021", "year": 2021, "q": 1, "revenue": 480,  "op_cost": 620,  "net_income": -280, "debt": 3.4, "cash": 380, "casm": 13.8, "rasm": 10.8},
    {"quarter": "Q2 2021", "year": 2021, "q": 2, "revenue": 890,  "op_cost": 980,  "net_income": -240, "debt": 3.6, "cash": 340, "casm": 13.4, "rasm": 12.1},
    {"quarter": "Q3 2021", "year": 2021, "q": 3, "revenue": 1020, "op_cost": 1180, "net_income": -380, "debt": 3.9, "cash": 290, "casm": 13.2, "rasm": 11.4},
    {"quarter": "Q4 2021", "year": 2021, "q": 4, "revenue": 820,  "op_cost": 960,  "net_income": -290, "debt": 4.2, "cash": 260, "casm": 13.6, "rasm": 11.6},
    {"quarter": "Q1 2022", "year": 2022, "q": 1, "revenue": 980,  "op_cost": 1120, "net_income": -310, "debt": 4.6, "cash": 240, "casm": 14.1, "rasm": 12.3},
    {"quarter": "Q2 2022", "year": 2022, "q": 2, "revenue": 1280, "op_cost": 1480, "net_income": -420, "debt": 4.9, "cash": 210, "casm": 14.4, "rasm": 12.5},
    {"quarter": "Q3 2022", "year": 2022, "q": 3, "revenue": 1190, "op_cost": 1380, "net_income": -390, "debt": 5.2, "cash": 190, "casm": 14.6, "rasm": 12.6},
    {"quarter": "Q4 2022", "year": 2022, "q": 4, "revenue": 890,  "op_cost": 1060, "net_income": -280, "debt": 5.6, "cash": 170, "casm": 14.8, "rasm": 12.4},
    {"quarter": "Q1 2023", "year": 2023, "q": 1, "revenue": 980,  "op_cost": 1140, "net_income": -260, "debt": 5.9, "cash": 160, "casm": 14.6, "rasm": 12.5},
    {"quarter": "Q2 2023", "year": 2023, "q": 2, "revenue": 1180, "op_cost": 1340, "net_income": -290, "debt": 6.2, "cash": 140, "casm": 14.4, "rasm": 12.6},
    {"quarter": "Q3 2023", "year": 2023, "q": 3, "revenue": 1090, "op_cost": 1280, "net_income": -310, "debt": 6.6, "cash": 120, "casm": 14.6, "rasm": 12.4},
    {"quarter": "Q4 2023", "year": 2023, "q": 4, "revenue": 780,  "op_cost": 980,  "net_income": -280, "debt": 6.9, "cash": 98,  "casm": 14.8, "rasm": 11.8},
    {"quarter": "Q1 2024", "year": 2024, "q": 1, "revenue": 680,  "op_cost": 890,  "net_income": -360, "debt": 7.2, "cash": 78,  "casm": 15.1, "rasm": 11.5},
    {"quarter": "Q2 2024", "year": 2024, "q": 2, "revenue": 720,  "op_cost": 980,  "net_income": -420, "debt": 7.6, "cash": 62,  "casm": 15.4, "rasm": 11.3},
    {"quarter": "Q3 2024", "year": 2024, "q": 3, "revenue": 580,  "op_cost": 820,  "net_income": -480, "debt": 7.9, "cash": 48,  "casm": 15.8, "rasm": 11.0},
    {"quarter": "Q4 2024", "year": 2024, "q": 4, "revenue": 420,  "op_cost": 680,  "net_income": -380, "debt": 8.1, "cash": 31,  "casm": 16.2, "rasm": 10.4},
    {"quarter": "Q1 2025", "year": 2025, "q": 1, "revenue": 310,  "op_cost": 520,  "net_income": -390, "debt": 8.1, "cash": 22,  "casm": 16.8, "rasm": 9.8},
]

# Peer CASM data (annual, interpolated to quarterly for charting)
PEER_CASM = {
    "Delta":     [14.0, 14.1, 14.2, 14.1, 11.8, 18.4, 16.2, 15.1, 14.8, 14.6, 14.2, 14.0, 14.2, 14.3, 14.4, 14.2, 14.1, 14.2, 14.3, 14.2, 14.3, 14.4, 14.3, 14.4, 14.5],
    "Southwest": [13.5, 13.4, 13.3, 13.5, 11.2, 17.8, 15.4, 14.6, 14.2, 14.0, 13.8, 13.6, 13.8, 13.9, 14.0, 13.8, 13.7, 13.8, 13.9, 13.8, 13.9, 14.0, 13.9, 14.0, 14.1],
    "American":  [14.5, 14.4, 14.3, 14.6, 12.1, 19.2, 16.8, 15.8, 15.2, 14.9, 14.6, 14.4, 14.6, 14.8, 14.9, 14.7, 14.6, 14.7, 14.8, 14.7, 14.8, 14.9, 14.8, 14.9, 15.0],
}

# ── DATASET 2: OPERATIONAL HISTORY (quarterly) ──────────────────────────────

OPERATIONAL_RAW = [
    {"quarter": "Q1 2019", "year": 2019, "q": 1, "on_time": 74.2, "cancel": 1.8, "avg_delay": 18.4},
    {"quarter": "Q2 2019", "year": 2019, "q": 2, "on_time": 71.8, "cancel": 2.1, "avg_delay": 21.2},
    {"quarter": "Q3 2019", "year": 2019, "q": 3, "on_time": 68.4, "cancel": 2.4, "avg_delay": 24.8},
    {"quarter": "Q4 2019", "year": 2019, "q": 4, "on_time": 73.1, "cancel": 1.9, "avg_delay": 19.6},
    {"quarter": "Q1 2020", "year": 2020, "q": 1, "on_time": 71.4, "cancel": 2.2, "avg_delay": 20.8},
    {"quarter": "Q2 2020", "year": 2020, "q": 2, "on_time": 84.2, "cancel": 8.9, "avg_delay": 12.1},
    {"quarter": "Q3 2020", "year": 2020, "q": 3, "on_time": 79.8, "cancel": 3.4, "avg_delay": 15.6},
    {"quarter": "Q4 2020", "year": 2020, "q": 4, "on_time": 77.2, "cancel": 2.8, "avg_delay": 17.9},
    {"quarter": "Q1 2021", "year": 2021, "q": 1, "on_time": 73.8, "cancel": 3.1, "avg_delay": 20.2},
    {"quarter": "Q2 2021", "year": 2021, "q": 2, "on_time": 65.4, "cancel": 4.8, "avg_delay": 28.9},
    {"quarter": "Q3 2021", "year": 2021, "q": 3, "on_time": 54.2, "cancel": 8.1, "avg_delay": 38.4},
    {"quarter": "Q4 2021", "year": 2021, "q": 4, "on_time": 62.8, "cancel": 5.2, "avg_delay": 29.6},
    {"quarter": "Q1 2022", "year": 2022, "q": 1, "on_time": 64.1, "cancel": 4.9, "avg_delay": 27.8},
    {"quarter": "Q2 2022", "year": 2022, "q": 2, "on_time": 61.8, "cancel": 5.8, "avg_delay": 31.2},
    {"quarter": "Q3 2022", "year": 2022, "q": 3, "on_time": 58.4, "cancel": 6.4, "avg_delay": 34.8},
    {"quarter": "Q4 2022", "year": 2022, "q": 4, "on_time": 63.2, "cancel": 5.1, "avg_delay": 28.4},
    {"quarter": "Q1 2023", "year": 2023, "q": 1, "on_time": 64.8, "cancel": 4.7, "avg_delay": 26.9},
    {"quarter": "Q2 2023", "year": 2023, "q": 2, "on_time": 62.1, "cancel": 5.3, "avg_delay": 30.4},
    {"quarter": "Q3 2023", "year": 2023, "q": 3, "on_time": 59.8, "cancel": 6.1, "avg_delay": 33.2},
    {"quarter": "Q4 2023", "year": 2023, "q": 4, "on_time": 61.4, "cancel": 5.8, "avg_delay": 31.8},
    {"quarter": "Q1 2024", "year": 2024, "q": 1, "on_time": 58.9, "cancel": 7.2, "avg_delay": 36.4},
    {"quarter": "Q2 2024", "year": 2024, "q": 2, "on_time": 55.4, "cancel": 8.8, "avg_delay": 41.8},
    {"quarter": "Q3 2024", "year": 2024, "q": 3, "on_time": 51.2, "cancel": 10.4, "avg_delay": 48.2},
    {"quarter": "Q4 2024", "year": 2024, "q": 4, "on_time": 48.8, "cancel": 12.1, "avg_delay": 52.8},
    {"quarter": "Q1 2025", "year": 2025, "q": 1, "on_time": 44.2, "cancel": 14.8, "avg_delay": 61.4},
]

PEER_OPS_ANNUAL = {
    2024: {
        "Spirit":    {"on_time": 51.2, "cancel": 10.4},
        "Delta":     {"on_time": 84.1, "cancel": 1.8},
        "American":  {"on_time": 76.4, "cancel": 2.1},
        "Southwest": {"on_time": 80.2, "cancel": 1.9},
        "United":    {"on_time": 78.8, "cancel": 2.0},
    }
}

# Annual peer cancel rates by year (approximate)
PEER_CANCEL_ANNUAL = {
    2019: {"Spirit": 2.1,  "Delta": 1.4, "American": 1.6, "Southwest": 1.3},
    2020: {"Spirit": 4.3,  "Delta": 2.1, "American": 2.4, "Southwest": 2.0},
    2021: {"Spirit": 5.3,  "Delta": 1.8, "American": 2.0, "Southwest": 1.9},
    2022: {"Spirit": 5.6,  "Delta": 1.7, "American": 1.9, "Southwest": 3.2},
    2023: {"Spirit": 5.5,  "Delta": 1.7, "American": 1.8, "Southwest": 1.6},
    2024: {"Spirit": 10.4, "Delta": 1.8, "American": 2.1, "Southwest": 1.9},
}

# Peer on-time quarterly (approximate representative values for charting)
PEER_ONTIME_QUARTERLY = {
    "Delta":     [84.1, 82.4, 79.8, 83.2, 80.4, 87.6, 84.2, 82.8, 81.4, 79.8, 77.2, 80.4, 82.1, 80.8, 78.4, 81.2, 83.4, 82.1, 79.8, 82.4, 84.2, 83.1, 81.4, 84.1, 83.6],
    "American":  [76.8, 74.2, 71.8, 75.4, 72.8, 80.2, 77.4, 75.8, 74.2, 72.4, 69.8, 72.8, 74.4, 72.8, 70.4, 73.6, 75.8, 74.2, 71.8, 74.4, 76.4, 75.2, 73.4, 76.4, 75.8],
    "Southwest": [80.4, 78.2, 75.8, 79.2, 76.8, 84.2, 81.4, 79.8, 78.2, 76.4, 73.8, 76.8, 78.4, 76.8, 74.4, 77.6, 79.8, 78.2, 75.8, 78.4, 80.6, 79.4, 77.6, 80.2, 79.8],
}

# Peer average delay (Delta only for comparison)
PEER_DELAY_QUARTERLY = {
    "Delta": [14.2, 15.8, 18.4, 15.2, 16.4, 10.8, 12.4, 14.2, 15.8, 17.4, 20.2, 17.8, 16.4, 18.2, 20.8, 17.6, 16.2, 18.4, 20.6, 17.8, 16.8, 18.4, 20.2, 16.8, 15.4],
}

# ── DATASET 3: CONSUMER SENTIMENT ───────────────────────────────────────────

SENTIMENT_ANNUAL = [
    {"year": 2019, "complaints_per_100k": 18.4, "dot_rank": 8,  "trustpilot": 2.1, "satisfaction_score": 58},
    {"year": 2020, "complaints_per_100k": 31.2, "dot_rank": 9,  "trustpilot": 1.9, "satisfaction_score": 52},
    {"year": 2021, "complaints_per_100k": 74.8, "dot_rank": 10, "trustpilot": 1.8, "satisfaction_score": 44},
    {"year": 2022, "complaints_per_100k": 66.2, "dot_rank": 10, "trustpilot": 1.7, "satisfaction_score": 42},
    {"year": 2023, "complaints_per_100k": 72.4, "dot_rank": 10, "trustpilot": 1.6, "satisfaction_score": 40},
    {"year": 2024, "complaints_per_100k": 128.4,"dot_rank": 10, "trustpilot": 1.4, "satisfaction_score": 36},
]

COMPLAINT_CATEGORIES_2024 = {
    "Flight cancellations": 34,
    "Delays / Missed connections": 28,
    "Baggage fees and disputes": 18,
    "Customer service quality": 12,
    "Refund issues": 8,
}

# ── DATASET 4: STRATEGIC MILESTONES ─────────────────────────────────────────

STRATEGIC_EVENTS = [
    {
        "date": "2017-02", "date_numeric": 2017.08,
        "event": "Delta launches Basic Economy",
        "impact": "FATAL", "category": "Competitive Threat",
        "description": "Delta begins rolling out Basic Economy fares — directly attacking Spirit's price advantage",
    },
    {
        "date": "2017-11", "date_numeric": 2017.83,
        "event": "American launches Basic Economy",
        "impact": "FATAL", "category": "Competitive Threat",
        "description": "American Airlines joins the Basic Economy war — Spirit's pricing moat collapses",
    },
    {
        "date": "2019-Q4", "date_numeric": 2019.88,
        "event": "Last profitable quarter",
        "impact": "MILESTONE", "category": "Financial",
        "description": "Final $8M net income before 6 years of continuous losses",
    },
    {
        "date": "2020-03", "date_numeric": 2020.17,
        "event": "COVID-19 pandemic begins",
        "impact": "CRITICAL", "category": "External Shock",
        "description": "Pandemic destroys air travel demand. Spirit revenues collapse 83% in Q2 2020",
    },
    {
        "date": "2021-Q3", "date_numeric": 2021.63,
        "event": "Operational meltdown",
        "impact": "CRITICAL", "category": "Operational",
        "description": "On-time performance crashes to 54%. Cancellation rate hits 8.1%. Brand reputation permanently damaged",
    },
    {
        "date": "2022-02", "date_numeric": 2022.08,
        "event": "Frontier merger announced",
        "impact": "STRATEGIC", "category": "Strategic",
        "description": "Spirit agrees to $2.9B Frontier merger — seen as potential survival path",
    },
    {
        "date": "2022-07", "date_numeric": 2022.50,
        "event": "JetBlue counter-offers $3.8B",
        "impact": "STRATEGIC", "category": "Strategic",
        "description": "JetBlue makes $3.8B counter-bid. Spirit's board faces a choice that defines their fate",
    },
    {
        "date": "2024-01", "date_numeric": 2024.04,
        "event": "DOJ blocks JetBlue merger",
        "impact": "FATAL", "category": "Regulatory",
        "description": "Federal judge blocks $3.8B merger. Spirit stock falls 47% overnight. The lifeline is gone",
    },
    {
        "date": "2024-Q3", "date_numeric": 2024.63,
        "event": "On-time performance below 50%",
        "impact": "FATAL", "category": "Operational",
        "description": "Passenger confidence collapses permanently. Point of no return",
    },
    {
        "date": "2024-11", "date_numeric": 2024.83,
        "event": "Bankruptcy #1 filed",
        "impact": "FATAL", "category": "Financial",
        "description": "Chapter 11 protection. $2.5B in cumulative losses since 2020",
    },
    {
        "date": "2025-03", "date_numeric": 2025.17,
        "event": "4,000 jobs cut, 200 routes eliminated",
        "impact": "WARNING", "category": "Operational",
        "description": "Desperate restructuring measures fail to reverse the trajectory",
    },
    {
        "date": "2025-08", "date_numeric": 2025.58,
        "event": "Bankruptcy #2 filed",
        "impact": "FATAL", "category": "Financial",
        "description": "$8.1B in debts vs $8.6B in assets. Substantial doubt about survival disclosed in SEC filing",
    },
    {
        "date": "2026-03", "date_numeric": 2026.17,
        "event": "Restructuring plan agreed",
        "impact": "OPPORTUNITY", "category": "Financial",
        "description": "Bondholders agree to plan. Emergence planned for summer 2026",
    },
    {
        "date": "2026-04", "date_numeric": 2026.29,
        "event": "Iran war — fuel prices spike",
        "impact": "FATAL", "category": "External Shock",
        "description": "Jet fuel costs surge. Industry-wide fuel cost increase projected at $24B annually",
    },
    {
        "date": "2026-05-01", "date_numeric": 2026.33,
        "event": "Government bailout fails",
        "impact": "FATAL", "category": "Financial",
        "description": "$500M Trump administration bailout collapses after bondholder disagreements",
    },
    {
        "date": "2026-05-02", "date_numeric": 2026.33,
        "event": "SHUTDOWN",
        "impact": "TERMINAL", "category": "Terminal",
        "description": "All flights cancelled. 17,000 jobs lost. 34 years of operations end immediately",
    },
]

CATEGORY_COLORS = {
    "Competitive Threat": "#003366",
    "Financial":          "#CC0000",
    "Operational":        "#E65100",
    "Regulatory":         "#6A1B9A",
    "External Shock":     "#757575",
    "Strategic":          "#00695C",
    "Terminal":           "#000000",
}

IMPACT_COLORS = {
    "FATAL":       "#CC0000",
    "CRITICAL":    "#E65100",
    "MILESTONE":   "#2E7D32",
    "STRATEGIC":   "#00695C",
    "WARNING":     "#F57F17",
    "OPPORTUNITY": "#1565C0",
    "TERMINAL":    "#000000",
}

# ── CAUSAL CHAIN (page 6) ─────────────────────────────────────────────────────

CAUSAL_STEPS = [
    {"step": 1,  "text": "Basic Economy launched (2017–2018)",          "color": "#FFD700", "text_color": "#111111"},
    {"step": 2,  "text": "Spirit's price advantage neutralized",        "color": "#FFD700", "text_color": "#111111"},
    {"step": 3,  "text": "Spirit fails to build alternative advantage", "color": "#FFB300", "text_color": "#111111"},
    {"step": 4,  "text": "Operational quality degrades 2020–2022",      "color": "#FF8F00", "text_color": "#111111"},
    {"step": 5,  "text": "Customer complaints surge 2021–2024",         "color": "#E65100", "text_color": "#ffffff"},
    {"step": 6,  "text": "Brand reputation collapses",                  "color": "#BF360C", "text_color": "#ffffff"},
    {"step": 7,  "text": "Load factors decline 2023–2025",              "color": "#CC0000", "text_color": "#ffffff"},
    {"step": 8,  "text": "Per-seat costs rise",                         "color": "#B71C1C", "text_color": "#ffffff"},
    {"step": 9,  "text": "Fares become uncompetitive",                  "color": "#9F0000", "text_color": "#ffffff"},
    {"step": 10, "text": "Mergers fail (Frontier 2022, JetBlue 2024)",  "color": "#7B0000", "text_color": "#ffffff"},
    {"step": 11, "text": "Bankruptcy #1 (Nov 2024)",                    "color": "#660000", "text_color": "#ffffff"},
    {"step": 12, "text": "Bankruptcy #2 (Aug 2025)",                    "color": "#4d0000", "text_color": "#ffffff"},
    {"step": 13, "text": "Iran fuel spike (April 2026)",                "color": "#330000", "text_color": "#ffffff"},
    {"step": 14, "text": "Bailout fails (May 1, 2026)",                 "color": "#1a0000", "text_color": "#ffffff"},
    {"step": 15, "text": "SHUTDOWN (May 2, 2026)",                      "color": "#000000", "text_color": "#ffffff"},
]

# ── DATAFRAME HELPERS ────────────────────────────────────────────────────────

def get_financial_df():
    df = pd.DataFrame(FINANCIAL_RAW)
    df["idx"] = range(len(df))
    return df

def get_operational_df():
    df = pd.DataFrame(OPERATIONAL_RAW)
    df["idx"] = range(len(df))
    return df

def get_sentiment_df():
    return pd.DataFrame(SENTIMENT_ANNUAL)

def get_strategic_df():
    return pd.DataFrame(STRATEGIC_EVENTS)

def get_complaint_df():
    return pd.DataFrame([
        {"category": k, "pct": v}
        for k, v in COMPLAINT_CATEGORIES_2024.items()
    ])

def get_peer_cancel_df():
    rows = []
    for year, airlines in PEER_CANCEL_ANNUAL.items():
        for airline, rate in airlines.items():
            rows.append({"year": year, "airline": airline, "cancel": rate})
    return pd.DataFrame(rows)

def get_quarters():
    return [r["quarter"] for r in FINANCIAL_RAW]
