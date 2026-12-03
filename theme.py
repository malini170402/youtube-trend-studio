"""Shared look & feel. Every screen calls setup_page() so styling stays uniform."""
import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;700&family=Source+Sans+3:wght@400;600&display=swap');
:root{--ink:#14293D;--muted:#5B6B7B;--line:#DDE3EA;--paper:#F6F7F9;--card:#FFFFFF;--signal:#E5484D;--teal:#1F7A8C;--r:12px;}
html,body,[class*="css"],.stApp{font-family:'Source Sans 3',sans-serif;color:var(--ink);}
h1,h2,h3,.page-title{font-family:'Bricolage Grotesque',sans-serif!important;letter-spacing:-.01em;color:var(--ink);}
#MainMenu,footer,header[data-testid="stHeader"]{visibility:hidden;height:0;}
.block-container{max-width:1100px;padding-top:2rem;}
section[data-testid="stSidebar"]{background:var(--ink);}
section[data-testid="stSidebar"] *{color:#E8EEF4!important;}
section[data-testid="stSidebar"] input{color:var(--ink)!important;}
.page-head{border-left:6px solid var(--signal);padding:.2rem 0 .2rem 1rem;margin-bottom:1.5rem;}
.page-title{font-size:2rem;font-weight:700;margin:0;}
.page-sub{color:var(--muted);margin:.25rem 0 0;max-width:60ch;}
.panel{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:1.1rem 1.25rem;margin-bottom:1rem;}
.stat{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:.9rem 1.1rem;}
.stat b{display:block;font-family:'Bricolage Grotesque',sans-serif;font-size:1.7rem;}
.stat span{color:var(--muted);font-size:.9rem;}
.stButton>button,.stDownloadButton>button{border-radius:var(--r);border:1px solid var(--ink);font-weight:600;}
.stButton>button[kind="primary"]{background:var(--signal);border-color:var(--signal);color:#fff;}
.stButton>button:focus-visible,input:focus-visible{outline:3px solid var(--teal)!important;outline-offset:2px;}
.stTabs [aria-selected="true"]{color:var(--signal)!important;}
.empty{border:1px dashed var(--line);border-radius:var(--r);padding:2rem;text-align:center;color:var(--muted);background:var(--card);}
</style>
"""

def setup_page(title: str, subtitle: str, icon: str = "📈"):
    st.set_page_config(page_title=f"{title} · Trend Studio", page_icon=icon, layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(f'<div class="page-head"><h1 class="page-title">{title}</h1>'
                f'<p class="page-sub">{subtitle}</p></div>', unsafe_allow_html=True)

def stats(items):
    """items: list of (value, label)"""
    for col, (v, l) in zip(st.columns(len(items)), items):
        col.markdown(f'<div class="stat"><b>{v}</b><span>{l}</span></div>', unsafe_allow_html=True)

def empty(msg: str):
    st.markdown(f'<div class="empty">{msg}</div>', unsafe_allow_html=True)

def sidebar_brand():
    st.sidebar.markdown("### Trend Studio")
    st.sidebar.caption("YouTube analysis with CrewAI + Bright Data")