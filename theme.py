import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Lora:wght@500;600;700&family=Patrick+Hand&family=Tiro+Devanagari+Hindi:ital@0;1&display=swap');

:root {
    --paper-cream: #FAF6EE;
    --paper-card: #FFFDF9;
    --paper-line: #ECE2CE;
    --margin-red: rgba(168, 74, 74, 0.42);
    --ink-maroon: #741B29;
    --ink-maroon-dark: #58121E;
    --ink-body: #2C221E;
    --ink-muted: #6E5D53;
    --border-tan: #D8C9AE;
}

html, body, [class*="st-"], .stApp {
    font-family: 'Patrick Hand', 'Tiro Devanagari Hindi', sans-serif;
    color: var(--ink-body);
    letter-spacing: 0.01em;
}

/* Transparent top bar so ruled paper reaches the edge */
[data-testid="stHeader"] {
    background: transparent !important;
}

/* Soft vintage parchment + subtle ruled lines + muted double margin */
.stApp {
    background-color: var(--paper-cream);
    background-image:
        linear-gradient(90deg, transparent 54px, var(--margin-red) 54px, var(--margin-red) 55.5px, transparent 55.5px, transparent 59.5px, var(--margin-red) 59.5px, var(--margin-red) 61px, transparent 61px),
        repeating-linear-gradient(transparent, transparent 31px, var(--paper-line) 32px);
    border-top: 5px solid var(--ink-maroon);
}

.block-container {
    max-width: 980px;
    padding: 1.5rem 2rem 3rem 5.2rem;
}

/* Deep burgundy headings */
h1, h2, h3 {
    font-family: 'Tiro Devanagari Hindi', 'Lora', serif !important;
    color: var(--ink-maroon) !important;
}

/* Bahi-khata ॥ श्री ॥ header */
.khata-header {
    text-align: center;
    padding: 0.25rem 0 0.85rem;
    margin-bottom: 1.1rem;
    border-bottom: 2px solid var(--border-tan);
    box-shadow: 0 3px 0 -2px var(--ink-maroon);
}
.shree-wrap {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.75rem;
    margin-bottom: 0.15rem;
}
.shree-rule {
    height: 1.5px;
    width: 56px;
    background: linear-gradient(90deg, transparent, var(--ink-maroon));
}
.shree-rule.right {
    background: linear-gradient(90deg, var(--ink-maroon), transparent);
}
.shree {
    margin: 0;
    color: var(--ink-maroon);
    font-family: 'Tiro Devanagari Hindi', serif;
    font-size: 1.5rem;
    font-weight: 600;
    letter-spacing: 0.06em;
}
.khata-title {
    margin: 0.1rem 0 0.2rem;
    color: var(--ink-maroon);
    font-family: 'Lora', 'Tiro Devanagari Hindi', serif;
    font-size: 2.2rem;
    font-weight: 700;
    line-height: 1.15;
}
.subtitle {
    margin: 0;
    color: var(--ink-muted);
    font-size: 1.1rem;
}

/* Summary cards */
[data-testid="stMetric"] {
    background: var(--paper-card);
    border: 1.5px solid var(--border-tan);
    border-top: 4px solid var(--ink-maroon);
    border-radius: 10px;
    padding: 0.9rem 1rem;
    box-shadow: 0 2px 8px rgba(116, 27, 41, 0.08);
}
[data-testid="stMetricLabel"] p {
    color: var(--ink-muted) !important;
    font-size: 1.02rem !important;
    font-weight: 600 !important;
}
[data-testid="stMetricValue"] {
    color: var(--ink-maroon) !important;
    font-family: 'Lora', serif !important;
    font-size: 1.75rem !important;
    font-weight: 700 !important;
}

/* Touch-friendly bahi-khata tabs (Streamlit 1.68 + BaseWeb fallback) */
[data-testid="stTabs"] [role="tablist"],
[data-baseweb="tab-list"] {
    display: flex !important;
    flex-wrap: wrap !important;
    gap: 0.45rem !important;
    border-bottom: 2px solid var(--border-tan) !important;
    padding-bottom: 0.4rem !important;
    margin-top: 0.4rem !important;
}
[data-testid="stTab"],
[data-baseweb="tab"] {
    min-height: 48px !important;
    padding: 0.45rem 1.05rem !important;
    background: #EFE6D5 !important;
    border: 1.5px solid var(--border-tan) !important;
    border-radius: 8px 8px 0 0 !important;
    color: var(--ink-body) !important;
    font-family: 'Patrick Hand', 'Tiro Devanagari Hindi', sans-serif !important;
    font-size: 1.12rem !important;
    letter-spacing: 0.02em !important;
}
[data-testid="stTab"][aria-selected="true"],
[data-baseweb="tab"][aria-selected="true"] {
    background: var(--ink-maroon) !important;
    border-color: var(--ink-maroon) !important;
    color: var(--paper-cream) !important;
    box-shadow: 0 2px 6px rgba(116, 27, 41, 0.22) !important;
}
[data-testid="stTab"] *,
[data-baseweb="tab"] * {
    font-size: 1.12rem !important;
    color: inherit !important;
}
[data-baseweb="tab-highlight"] {
    display: none !important;
}

/* Inputs & selectboxes sized for quick mobile tapping */
[data-baseweb="input"] > div,
[data-baseweb="select"] > div {
    background: var(--paper-card) !important;
    border: 1.5px solid var(--border-tan) !important;
    border-radius: 8px !important;
    min-height: 50px !important;
    font-family: 'Patrick Hand', 'Tiro Devanagari Hindi', sans-serif !important;
    font-size: 1.12rem !important;
}
[data-baseweb="input"] input {
    font-family: 'Patrick Hand', 'Tiro Devanagari Hindi', sans-serif !important;
    font-size: 1.12rem !important;
    color: var(--ink-body) !important;
}
[data-baseweb="input"] > div:focus-within,
[data-baseweb="select"] > div:focus-within {
    border-color: var(--ink-maroon) !important;
    box-shadow: 0 0 0 2px rgba(116, 27, 41, 0.14) !important;
}

/* Big thumb-friendly buttons */
.stButton > button {
    min-height: 3.15rem !important;
    border-radius: 8px !important;
    font-family: 'Patrick Hand', 'Tiro Devanagari Hindi', sans-serif !important;
    font-size: 1.16rem !important;
    letter-spacing: 0.02em !important;
    padding: 0.55rem 1.2rem !important;
    transition: transform 0.08s ease, background-color 0.15s ease;
}
.stButton > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"] {
    background: var(--ink-maroon) !important;
    color: var(--paper-cream) !important;
    border: 1.5px solid var(--ink-maroon) !important;
    box-shadow: 0 2px 6px rgba(116, 27, 41, 0.24) !important;
}
.stButton > button[kind="primary"]:hover,
.stButton > button[data-testid="stBaseButton-primary"]:hover {
    background: var(--ink-maroon-dark) !important;
    color: #FFFFFF !important;
}
.stButton > button[kind="secondary"],
.stButton > button[data-testid="stBaseButton-secondary"] {
    background: var(--paper-card) !important;
    color: var(--ink-maroon) !important;
    border: 1.5px solid var(--ink-maroon) !important;
    box-shadow: 0 2px 5px rgba(44, 34, 30, 0.08) !important;
}
.stButton > button[kind="secondary"]:hover,
.stButton > button[data-testid="stBaseButton-secondary"]:hover {
    background: #F4ECE0 !important;
}
.stButton > button:active {
    transform: translateY(1px);
}

/* Big muted-emerald WhatsApp link button */
[data-testid="stLinkButton"] a,
.stLinkButton > a {
    min-height: 3.15rem !important;
    border-radius: 8px !important;
    background: #217A4B !important;
    color: #FFFFFF !important;
    border: 1.5px solid #195E39 !important;
    box-shadow: 0 2px 6px rgba(33, 122, 75, 0.24) !important;
    font-family: 'Patrick Hand', 'Tiro Devanagari Hindi', sans-serif !important;
    font-size: 1.16rem !important;
    letter-spacing: 0.02em !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    text-decoration: none !important;
}
[data-testid="stLinkButton"] a:hover,
.stLinkButton > a:hover {
    background: #1A623C !important;
    color: #FFFFFF !important;
}

/* Bordered cards & alerts */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--paper-card) !important;
    border: 1.5px solid var(--border-tan) !important;
    border-radius: 10px !important;
    box-shadow: 0 2px 8px rgba(44, 34, 30, 0.06);
}
[data-testid="stAlert"] {
    border-radius: 8px !important;
}

/* Soft colour-coded Ledger legend & responsive table */
.ledger-legend {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin: 0.3rem 0 0.85rem;
}
.legend-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0.22rem 0.72rem;
    border-radius: 999px;
    font-size: 0.98rem;
    border: 1px solid transparent;
}
.legend-ontime { background: #EEF6EF; color: #22542B; border-color: #A3CFA9; }
.legend-soon   { background: #FDF4E7; color: #8A4309; border-color: #E7BE8A; }
.legend-late   { background: #FBEFEF; color: #7D1E1E; border-color: #DF9E9E; }
.legend-none   { background: #F4EFE4; color: #594D3F; border-color: #CFC3AC; }

.khata-table-wrap {
    width: 100%;
    overflow-x: auto;
    border-radius: 10px;
    border: 1.5px solid var(--border-tan);
    background: var(--paper-card);
    box-shadow: 0 2px 10px rgba(44, 34, 30, 0.07);
}
.khata-ledger {
    width: 100%;
    border-collapse: collapse;
    font-size: 1.08rem;
}
.khata-ledger thead th {
    background: var(--ink-maroon);
    color: var(--paper-cream);
    font-family: 'Lora', 'Tiro Devanagari Hindi', serif;
    font-weight: 600;
    letter-spacing: 0.02em;
    text-align: left;
    padding: 0.75rem 0.95rem;
    white-space: nowrap;
}
.khata-ledger tbody tr {
    border-bottom: 1px solid var(--paper-line);
}
.khata-ledger tbody tr:last-child {
    border-bottom: none;
}
.khata-ledger td {
    padding: 0.75rem 0.95rem;
    vertical-align: middle;
}

/* Soft vintage row colour coding */
.khata-ledger tbody tr.row-ontime {
    background-color: #EEF6EF;
    border-left: 5px solid #3B7A47;
}
.khata-ledger tbody tr.row-soon {
    background-color: #FDF4E7;
    border-left: 5px solid #C96A1B;
}
.khata-ledger tbody tr.row-late {
    background-color: #FBEFEF;
    border-left: 5px solid #A93232;
}
.khata-ledger tbody tr.row-none {
    background-color: #F6F1E6;
    border-left: 5px solid #8C7D6B;
}

.khata-customer {
    font-size: 1.15rem;
    color: var(--ink-body);
}
.khata-amount {
    font-family: 'Lora', serif;
    font-weight: 700;
    color: var(--ink-maroon);
    font-size: 1.02rem;
    white-space: nowrap;
}
.status-badge {
    display: inline-block;
    padding: 0.2rem 0.65rem;
    border-radius: 999px;
    font-size: 0.96rem;
    white-space: nowrap;
}
.row-ontime .status-badge { background: #D6EAD8; color: #22542B; }
.row-soon .status-badge   { background: #F8E0BE; color: #8A4309; }
.row-late .status-badge   { background: #F6D3D3; color: #7D1E1E; }
.row-none .status-badge   { background: #E6DEC9; color: #594D3F; }

.khata-prog-wrap {
    display: flex;
    align-items: center;
    gap: 0.45rem;
    min-width: 110px;
}
.khata-prog-track {
    flex: 1;
    height: 9px;
    background: rgba(44, 34, 30, 0.11);
    border-radius: 999px;
    overflow: hidden;
}
.khata-prog-fill {
    height: 100%;
    background: var(--ink-maroon);
    border-radius: 999px;
}
.khata-prog-pct {
    font-size: 0.95rem;
    min-width: 34px;
    text-align: right;
}

/* Reminder cards */
.reminder-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-bottom: 0.45rem;
}
.reminder-name {
    font-family: 'Lora', 'Tiro Devanagari Hindi', serif;
    font-weight: 700;
    font-size: 1.2rem;
    color: var(--ink-maroon);
}
.reminder-meta {
    display: flex;
    align-items: center;
    gap: 0.45rem;
    flex-wrap: wrap;
}
.reminder-amt {
    background: #F4ECE0;
    color: var(--ink-maroon);
    border: 1px solid var(--border-tan);
    border-radius: 999px;
    padding: 0.15rem 0.65rem;
    font-family: 'Lora', serif;
    font-weight: 700;
    font-size: 0.94rem;
}
.reminder-msg {
    padding: 0.75rem 0.9rem;
    border-radius: 8px;
    font-size: 1.1rem;
    line-height: 1.45;
    margin-bottom: 0.65rem;
    border-left: 4px solid;
}
.reminder-msg.is-late {
    background: #FBEFEF;
    border-color: #A93232;
    color: #5E1A1A;
}
.reminder-msg.is-soon {
    background: #FDF4E7;
    border-color: #C96A1B;
    color: #663408;
}

/* Entry preview box */
.entry-item {
    background: var(--paper-card);
    border: 1px solid var(--border-tan);
    border-left: 4px solid var(--ink-maroon);
    border-radius: 8px;
    padding: 0.65rem 0.9rem;
    margin-bottom: 0.55rem;
}
.entry-item-title {
    font-size: 1.12rem;
    color: var(--ink-maroon);
}
.entry-item-meta {
    color: var(--ink-muted);
    font-size: 1rem;
    margin-top: 0.15rem;
}

/* Mobile-first responsive adjustments */
@media (max-width: 640px) {
    .stApp {
        background-image:
            linear-gradient(90deg, transparent 14px, var(--margin-red) 14px, var(--margin-red) 15.5px, transparent 15.5px, transparent 18.5px, var(--margin-red) 18.5px, var(--margin-red) 19.5px, transparent 19.5px),
            repeating-linear-gradient(transparent, transparent 31px, var(--paper-line) 32px);
    }
    .block-container {
        padding: 0.9rem 0.85rem 2.5rem 1.95rem !important;
    }
    .khata-title {
        font-size: 1.8rem;
    }
    .shree {
        font-size: 1.3rem;
    }
    [data-testid="stMetric"] {
        padding: 0.7rem 0.85rem;
    }
    [data-testid="stMetricValue"] {
        font-size: 1.45rem !important;
    }
    [data-testid="stTab"],
    [data-baseweb="tab"] {
        flex: 1 1 46%;
        justify-content: center;
        padding: 0.45rem 0.55rem !important;
        font-size: 1.02rem !important;
    }

    /* Stack ledger rows into full-width cards on phones */
    .khata-table-wrap {
        border: none;
        background: transparent;
        box-shadow: none;
    }
    .khata-ledger thead {
        display: none;
    }
    .khata-ledger, .khata-ledger tbody, .khata-ledger tr, .khata-ledger td {
        display: block;
        width: 100%;
    }
    .khata-ledger tbody tr {
        border: 1px solid var(--border-tan);
        border-radius: 10px;
        margin-bottom: 0.75rem;
        padding: 0.5rem 0.75rem;
        box-shadow: 0 2px 6px rgba(44, 34, 30, 0.06);
    }
    .khata-ledger td {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 0.75rem;
        padding: 0.3rem 0;
        border-bottom: 1px dashed rgba(116, 27, 41, 0.14);
    }
    .khata-ledger td:last-child {
        border-bottom: none;
    }
    .khata-ledger td::before {
        content: attr(data-label);
        color: var(--ink-muted);
        font-size: 0.96rem;

    }
}
</style>
"""


def apply_theme():
    st.markdown(CSS, unsafe_allow_html=True)


def header():
    st.html(
        '<div class="khata-header">'
        '<div class="shree-wrap">'
        '<span class="shree-rule"></span>'
        '<p class="shree">॥ श्री ॥</p>'
        '<span class="shree-rule right"></span>'
        '</div>'
        '<h1 class="khata-title">Khata Assistant</h1>'
        '<p class="subtitle">Hinglish mein likhiye, hisaab apne aap ho jayega</p>'
        '</div>'
    )
