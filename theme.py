import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Kalam:wght@400;700&family=Yatra+One&display=swap');

html, body, [class*="st-"], .stApp { font-family: 'Kalam', cursive; }

/* ruled paper + red margin line */
.stApp {
    background-color: #FBF3E0;
    background-image:
        linear-gradient(90deg, transparent 58px, #C8553D 58px, #C8553D 60px, transparent 60px),
        repeating-linear-gradient(transparent, transparent 31px, #E6D5AA 32px);
}
.block-container { padding-left: 5rem; padding-top: 2rem; }

/* headings in maroon ink */
h1, h2, h3 { font-family: 'Yatra One', serif !important; color: #8B1E2D !important; }

/* header strip */
.shree { text-align: center; color: #8B1E2D; font-family: 'Yatra One', serif; font-size: 1.4rem; margin-bottom: 0; }
.subtitle { text-align: center; color: #6B5A45; margin-top: -0.5rem; }

/* summary cards as rubber stamps */
[data-testid="stMetric"] {
    background: #FFF8E7; border: 2px solid #8B1E2D; border-radius: 6px;
    padding: 0.8rem 1rem; box-shadow: 4px 4px 0 #8B1E2D;
}
[data-testid="stMetricValue"] { color: #8B1E2D; font-weight: 700; }

/* buttons like a cloth-bound cover */
.stButton > button {
    background: #8B1E2D; color: #FBF3E0; border: none; border-radius: 4px;
    font-family: 'Kalam', cursive; font-size: 1.05rem; padding: 0.4rem 1.2rem;
}
.stButton > button:hover { background: #6E1522; color: #FFF; }

/* cards and alerts */
[data-testid="stVerticalBlockBorderWrapper"] { background: #FFF8E7; border-color: #C9B27C; }
[data-testid="stAlert"] { border-radius: 4px; }
</style>
"""

def apply_theme():
    st.markdown(CSS, unsafe_allow_html=True)

def header():
    st.markdown('<p class="shree">॥ श्री ॥</p>', unsafe_allow_html=True)
    st.markdown("# Khata Assistant")
    st.markdown('<p class="subtitle">Hinglish mein likhiye, hisaab apne aap ho jayega</p>', unsafe_allow_html=True)