# 🌐 Webpage Summarizer

100% free — BeautifulSoup scraping + Ollama local LLM + Streamlit UI.
No API keys. No cloud costs. Runs entirely on your machine.

---

## Quick Start

### 1. Install Ollama (local LLM — free)
```bash
curl -fsSL https://ollama.ai/install.sh | sh
ollama pull llama3.2
```

### 2. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 3a. Run as web app
```bash
streamlit run app.py
# Open http://localhost:8501
```

### 3b. Run from command line
```bash
python cli.py --url https://en.wikipedia.org/wiki/Machine_learning
python cli.py --url https://any-article.com --model mistral --bullets 7
```

---

## Features
- Paste any URL → get 5 bullet point summary
- Key takeaways + one-sentence TL;DR
- Adjustable bullet count and takeaway count
- Download summary as .txt
- Works with news articles, Wikipedia, blog posts, research pages
- Sidebar model selector (llama3.2, mistral, gemma2, etc.)

---

## Project Structure
```
webpage_summarizer/
├── app.py            # Streamlit web UI
├── cli.py            # Command-line interface
├── scraper.py        # BeautifulSoup web scraper
├── summarizer.py     # Ollama LLM summarization
├── requirements.txt
└── README.md
```

---

## Resume Bullets
- Built a webpage summarization tool using BeautifulSoup for HTML scraping and Ollama
  (local Llama-3) for LLM-powered summarization; outputs structured bullet points,
  key takeaways, and TL;DR via a Streamlit web app — zero API cost.

- Engineered a content extraction pipeline that strips navigation, ads, and boilerplate
  from any URL using tag filtering and semantic content detection, improving
  summarization quality on real-world pages.

- Packaged as both a Streamlit web app and a CLI tool; supports multiple local LLMs
  (Llama-3, Mistral, Gemma) via Ollama with configurable output length.
