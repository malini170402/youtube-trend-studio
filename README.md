# YouTube Trend Studio

A Streamlit application for analyzing YouTube channel videos, exploring scraped transcripts, tracking keyword trends, and asking transcript-grounded questions with CrewAI.

## Features
- Analyze YouTube channels over a selected date range
- Generate trend reports with selectable focus and depth
- Explore scraped videos, filter and sort them, and inspect transcripts
- Review keyword trends and chat with transcript context

## Requirements
- Python 3.10+
- Bright Data API key
- OpenAI API key

## Setup
1. Clone this repository.
2. Create and activate a virtual environment.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env` and add your own API keys:
   ```env
   BRIGHT_DATA_API_KEY=your_key
   OPENAI_API_KEY=your_key
   ```
5. Start the Streamlit app:
   ```bash
   streamlit run app.py
   ```

## Project files
- `app.py` — channel analysis workflow
- `1_Explore_videos.py` — video and transcript explorer
- `2_Insights_and_chat.py` — keyword analytics and transcript chat
- `core.py` — shared LLM and transcript helpers
- `theme.py` — shared Streamlit styling
- `requirements.txt` — Python dependencies

## Important: additional project files needed
The provided `app.py` imports `brightdata_scrapper.py` and reads `config.yaml`. Those two files were not included in the files supplied for this upload, so the analysis workflow will not run until the matching project versions are added to the repository.

## Security
Never commit your real `.env` file, API keys, or Streamlit secrets. The repository includes only the placeholder `.env.example`.
