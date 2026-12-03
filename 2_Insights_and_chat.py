import pandas as pd
import streamlit as st
from theme import setup_page, empty, sidebar_brand
from core import videos, transcript_text, keyword_counts, load_llm

setup_page("Insights & chat", "See which words dominate the videos, then ask follow-up questions grounded in the transcripts.")
sidebar_brand()
vids = videos()
if not vids:
    empty("No transcripts loaded. Run an analysis on the Analyze channels screen first."); st.stop()

tab1, tab2 = st.tabs(["Keyword trends", "Ask the transcripts"])

with tab1:
    top = st.slider("Keywords to show", 10, 40, 20)
    kc = keyword_counts(vids, top)
    st.bar_chart(pd.DataFrame(kc, columns=["keyword", "mentions"]).set_index("keyword"), color="#E5484D")
    st.markdown("### Keyword reach by video")
    kw = st.selectbox("Keyword", [k for k, _ in kc])
    rows = [{"Video": v.get("title", v["shortcode"]), "Mentions": transcript_text(v).lower().split().count(kw)} for v in vids]
    st.dataframe(pd.DataFrame(rows).sort_values("Mentions", ascending=False), use_container_width=True, hide_index=True)

with tab2:
    st.session_state.setdefault("chat", [])
    scope = st.multiselect("Videos in scope", range(len(vids)), default=list(range(len(vids))),
                           format_func=lambda i: vids[i].get("title", vids[i]["shortcode"]))
    for m in st.session_state.chat:
        st.chat_message(m["role"]).write(m["content"])
    if q := st.chat_input("Ask about the videos, e.g. “What objections do viewers raise?”"):
        st.chat_message("user").write(q)
        ctx = "\n\n".join(f"### {vids[i].get('title', vids[i]['shortcode'])}\n{transcript_text(vids[i])[:6000]}" for i in scope)[:60000]
        msgs = [{"role": "system", "content": "Answer only from these YouTube transcripts. Name the video you draw from. "
                 "If the answer is not there, say so.\n\n" + ctx}] + st.session_state.chat + [{"role": "user", "content": q}]
        with st.spinner("Reading transcripts…"):
            ans = load_llm().call(msgs)
        st.chat_message("assistant").write(ans)
        st.session_state.chat += [{"role": "user", "content": q}, {"role": "assistant", "content": ans}]
    if st.session_state.chat and st.button("Clear conversation"):
        st.session_state.chat = []; st.rerun()