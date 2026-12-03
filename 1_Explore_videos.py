import pandas as pd
import streamlit as st
from theme import setup_page, stats, empty, sidebar_brand
from core import videos, transcript_text

setup_page("Explore videos", "Search, sort and read every video the scraper collected, with its full timestamped transcript.")
sidebar_brand()
vids = videos()
if not vids:
    empty("No videos yet. Run an analysis on the Analyze channels screen first."); st.stop()

def num(v, *keys):
    for k in keys:
        if isinstance(v.get(k), (int, float)): return v[k]
    return 0

rows = [{"Title": v.get("title", v.get("shortcode")), "Channel": v.get("youtuber", v.get("channel_name", "—")),
         "Views": num(v, "views", "view_count"), "Likes": num(v, "likes", "like_count"),
         "Words": len(transcript_text(v).split()), "URL": v.get("url", ""), "_i": i} for i, v in enumerate(vids)]
df = pd.DataFrame(rows)

stats([(len(df), "Videos"), (df["Channel"].nunique(), "Channels"), (f'{int(df["Views"].sum()):,}', "Total views"),
       (f'{int(df["Words"].mean()):,}', "Avg words per transcript")])
st.write("")
c1, c2, c3 = st.columns([3, 2, 2])
q = c1.text_input("Search titles and transcripts", placeholder="e.g. pricing, AI agents")
chan = c2.multiselect("Channel", sorted(df["Channel"].unique()))
sort = c3.selectbox("Sort by", ["Views", "Likes", "Words"])

view = df.copy()
if chan: view = view[view["Channel"].isin(chan)]
if q: view = view[[q.lower() in (r.Title or "").lower() or q.lower() in transcript_text(vids[r._i]).lower() for r in view.itertuples()]]
view = view.sort_values(sort, ascending=False)
st.dataframe(view.drop(columns="_i"), use_container_width=True, hide_index=True,
             column_config={"URL": st.column_config.LinkColumn("Watch")})
st.download_button("Download table (.csv)", view.drop(columns="_i").to_csv(index=False), "videos.csv", "text/csv")

st.markdown("### Video detail")
if view.empty:
    empty("No videos match those filters.")
else:
    pick = st.selectbox("Video", view["_i"], format_func=lambda i: df.loc[i, "Title"])
    v = vids[pick]
    l, r = st.columns([2, 3])
    with l:
        st.video(v["url"])
    with r:
        segs = v.get("formatted_transcript") or []
        hit = st.text_input("Find in this transcript", key="tfind")
        shown = [s for s in segs if hit.lower() in s["text"].lower()] if hit else segs
        st.markdown('<div class="panel" style="max-height:340px;overflow:auto">' +
                    "<br>".join(f"<b>{int(s['start_time']//60)}:{int(s['start_time']%60):02d}</b> {s['text']}" for s in shown[:300]) +
                    "</div>", unsafe_allow_html=True)