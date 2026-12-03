"""Shared helpers: LLM, transcript loading, keyword stats."""
import os, re
from collections import Counter
import streamlit as st
from dotenv import load_dotenv
load_dotenv()

STOP = set("""the a an and or but if so to of in on at for with is are was were be been it this that
these those i you he she we they me my your our their as by from not no yes do does did have has had
will would can could just like really very about what when which who how there here then than also
into out up down over more some any all one get got going go say said know think want yeah okay um uh""".split())

@st.cache_resource
def load_llm():
    from crewai import LLM
    return LLM(model="gpt-4o", api_key=os.getenv("OPENAI_API_KEY"))

def videos():
    out = st.session_state.get("channel_scrapped_output")
    return out[0] if out else []

def transcript_text(v):
    return " ".join(s.get("text", "") for s in v.get("formatted_transcript") or [])

def keyword_counts(vids, top=20):
    words = []
    for v in vids:
        words += [w for w in re.findall(r"[a-z']{3,}", transcript_text(v).lower()) if w not in STOP]
    return Counter(words).most_common(top)