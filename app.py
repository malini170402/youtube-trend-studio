import os, time, yaml
import streamlit as st
from dotenv import load_dotenv
load_dotenv()
from theme import setup_page, stats, empty, sidebar_brand
from core import load_llm, videos
from brightdata_scrapper import trigger_scraping_channels, get_progress, get_output

setup_page("Analyze channels", "Pull recent videos from YouTube channels and get an AI report on the trends across them.")
sidebar_brand()
KEY = os.getenv("BRIGHT_DATA_API_KEY")

for k, v in {"youtube_channels": [""], "response": None, "all_files": []}.items():
    st.session_state.setdefault(k, v)

FOCUS = {
    "Balanced": "",
    "Content ideas": "Emphasize content gaps and video ideas a creator could act on.",
    "Sentiment": "Emphasize sentiment shifts, tone and audience-facing emotion.",
    "Competitive": "Compare the channels against each other: strengths, weaknesses, positioning.",
}

def build_crew(focus_note: str, depth: int):
    from crewai import Agent, Crew, Process, Task
    from crewai_tools import FileReadTool
    cfg = yaml.safe_load(open("config.yaml"))
    a, s = cfg["agents"], cfg["tasks"]
    llm = load_llm()
    analyst = Agent(role=a[0]["role"], goal=a[0]["goal"], backstory=a[0]["backstory"],
                    verbose=True, tools=[FileReadTool()], llm=llm)
    synth = Agent(role=a[1]["role"], goal=a[1]["goal"], backstory=a[1]["backstory"], verbose=True, llm=llm)
    detail = {1: "Keep each section brief.", 2: "", 3: "Be exhaustive, quote timestamps as evidence."}[depth]
    t1 = Task(description=f'{s[0]["description"]} {focus_note} {detail}',
              expected_output=s[0]["expected_output"], agent=analyst)
    t2 = Task(description=s[1]["description"], expected_output=s[1]["expected_output"], agent=synth)
    return Crew(agents=[analyst, synth], tasks=[t1, t2], process=Process.sequential, verbose=True)

def run_analysis(per_channel, start, end, focus, depth):
    urls = [u.strip() for u in st.session_state.youtube_channels if u.strip()]
    if not urls:
        st.error("Add at least one channel URL in the sidebar."); return
    if not KEY:
        st.error("BRIGHT_DATA_API_KEY is missing. Add it to your .env file."); return
    with st.status("Scraping videos…", expanded=True) as status:
        snap = trigger_scraping_channels(KEY, urls, per_channel, start.strftime("%Y-%m-%d"),
                                         end.strftime("%Y-%m-%d"), "Latest", "")
        if not snap or "snapshot_id" not in snap:
            status.update(label="Scraping could not start", state="error")
            st.error(f"Bright Data replied: {snap}"); return
        prog = get_progress(KEY, snap["snapshot_id"])
        while prog and prog["status"] != "ready":
            if prog["status"] == "failed":
                status.update(label="Scraping failed", state="error"); st.error(prog); return
            st.write(f"Scraper status: {prog['status']}"); time.sleep(10)
            prog = get_progress(KEY, snap["snapshot_id"])
        out = get_output(KEY, prog["snapshot_id"], format="json")
        st.session_state.channel_scrapped_output = out
        os.makedirs("transcripts", exist_ok=True)
        files = []
        for v in out[0]:
            path = f"transcripts/{v['shortcode']}.txt"
            with open(path, "w") as f:
                for seg in v.get("formatted_transcript") or []:
                    f.write(f"({seg['start_time']:.2f}-{seg['end_time']:.2f}): {seg['text']}\n")
            files.append(path)
        st.session_state.all_files = files
        status.update(label=f"Scraped {len(files)} videos. Analyzing…")
        crew = build_crew(FOCUS[focus], depth)
        st.session_state.response = crew.kickoff(inputs={"file_paths": ", ".join(files)})
        status.update(label="Analysis ready", state="complete", expanded=False)

with st.sidebar:
    st.subheader("Channels")
    for i, ch in enumerate(st.session_state.youtube_channels):
        c1, c2 = st.columns([6, 1])
        st.session_state.youtube_channels[i] = c1.text_input("Channel URL", ch, key=f"ch_{i}",
                                                              label_visibility="collapsed",
                                                              placeholder="https://youtube.com/@channel")
        if i > 0 and c2.button("✕", key=f"rm_{i}"):
            st.session_state.youtube_channels.pop(i); st.rerun()
    st.button("Add channel", on_click=lambda: st.session_state.youtube_channels.append(""))
    st.subheader("Date range")
    start = st.date_input("From"); end = st.date_input("To")
    st.subheader("Scrape depth")
    per_channel = st.slider("Videos per channel", 3, 30, 10)
    st.subheader("Report")
    focus = st.selectbox("Focus", list(FOCUS))
    depth = st.select_slider("Detail", [1, 2, 3], value=2, format_func=lambda x: {1: "Brief", 2: "Standard", 3: "Deep"}[x])
    go = st.button("Run analysis", type="primary", use_container_width=True)

if go:
    run_analysis(per_channel, start, end, focus, depth)

vids = videos()
if st.session_state.response:
    stats([(len(vids), "Videos scraped"), (len(st.session_state.youtube_channels), "Channels"),
           (sum(len(v.get("formatted_transcript") or []) for v in vids), "Transcript segments")])
    st.markdown("### Trend report")
    res = st.session_state.response
    st.markdown(f'<div class="panel">', unsafe_allow_html=True)
    st.markdown(res.raw)
    st.markdown("</div>", unsafe_allow_html=True)
    st.download_button("Download report (.md)", res.raw, "youtube_trend_analysis.md", "text/markdown")
    st.caption("Next: browse the scraped videos in Explore videos, or ask questions in Insights & chat.")
else:
    empty("Add a channel and date range in the sidebar, then choose Run analysis.")