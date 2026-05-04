"""
Webpage Summarizer — Free Stack
================================
BeautifulSoup (scraping) + Ollama local LLM (free) + Streamlit UI
Run: streamlit run app.py
"""

import streamlit as st
from scraper import scrape_webpage
from summarizer import summarize_content

# --- Page config ---
st.set_page_config(
    page_title="Webpage Summarizer",
    page_icon="🌐",
    layout="centered"
)

# --- Styles ---
st.markdown("""
<style>
  .main { max-width: 750px; }
  .title { font-size: 2rem; font-weight: 700; margin-bottom: 0; }
  .subtitle { color: #6c757d; margin-bottom: 2rem; font-size: 1rem; }
  .bullet-card {
    background: #f8f9fa;
    border-left: 4px solid #1F4E79;
    border-radius: 6px;
    padding: 0.75rem 1rem;
    margin-bottom: 0.6rem;
    font-size: 0.95rem;
  }
  .takeaway-card {
    background: #e8f4f8;
    border-radius: 8px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.5rem;
  }
  .section-header {
    font-size: 1rem;
    font-weight: 600;
    color: #1F4E79;
    margin: 1.5rem 0 0.5rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }
  .meta-box {
    background: #f1f3f5;
    border-radius: 6px;
    padding: 0.6rem 1rem;
    font-size: 0.82rem;
    color: #555;
    margin-bottom: 1rem;
  }
</style>
""", unsafe_allow_html=True)

# --- Header ---
st.markdown('<p class="title">🌐 Webpage Summarizer</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Paste any URL — get a clean summary in seconds. 100% free & local.</p>', unsafe_allow_html=True)

# --- Sidebar settings ---
with st.sidebar:
    st.header("⚙️ Settings")
    model = st.selectbox(
        "Ollama Model",
        ["llama3.2", "mistral", "llama3.1", "gemma2"],
        help="Must be pulled via: ollama pull <model>"
    )
    num_bullets = st.slider("Number of bullet points", 3, 8, 5)
    num_takeaways = st.slider("Key takeaways", 1, 5, 3)
    show_raw = st.checkbox("Show raw scraped text", False)

    st.markdown("---")
    st.markdown("**Setup**")
    st.code("ollama pull llama3.2\nstreamlit run app.py", language="bash")
    st.markdown("**Install deps**")
    st.code("pip install -r requirements.txt", language="bash")

# --- URL Input ---
url = st.text_input(
    "🔗 Enter a URL",
    placeholder="https://example.com/article",
    label_visibility="collapsed"
)

col1, col2 = st.columns([1, 4])
with col1:
    summarize_btn = st.button("Summarize →", type="primary", use_container_width=True)

# --- Main logic ---
if summarize_btn and url:
    if not url.startswith("http"):
        st.error("Please enter a valid URL starting with http:// or https://")
    else:
        # Step 1: Scrape
        with st.spinner("🔍 Scraping webpage..."):
            scraped = scrape_webpage(url)

        if scraped["error"]:
            st.error(f"Could not scrape page: {scraped['error']}")
        else:
            # Show metadata
            st.markdown(f"""
            <div class="meta-box">
                📄 <strong>{scraped['title']}</strong><br>
                🔗 {url}<br>
                📊 {scraped['word_count']} words scraped
            </div>
            """, unsafe_allow_html=True)

            if show_raw:
                with st.expander("Raw scraped text"):
                    st.text(scraped["text"][:3000] + ("..." if len(scraped["text"]) > 3000 else ""))

            # Step 2: Summarize
            with st.spinner(f"🤖 Summarizing with {model}..."):
                result = summarize_content(
                    text=scraped["text"],
                    title=scraped["title"],
                    model=model,
                    num_bullets=num_bullets,
                    num_takeaways=num_takeaways
                )

            if result["error"]:
                st.error(f"Summarization failed: {result['error']}")
                st.info("Make sure Ollama is running: `ollama serve`")
            else:
                # --- Bullet Points ---
                st.markdown('<p class="section-header">📌 Summary</p>', unsafe_allow_html=True)
                for bullet in result["bullets"]:
                    st.markdown(f'<div class="bullet-card">{bullet}</div>', unsafe_allow_html=True)

                # --- Key Takeaways ---
                st.markdown('<p class="section-header">💡 Key Takeaways</p>', unsafe_allow_html=True)
                for t in result["takeaways"]:
                    st.markdown(f'<div class="takeaway-card">{t}</div>', unsafe_allow_html=True)

                # --- One-line summary ---
                st.markdown('<p class="section-header">🎯 TL;DR</p>', unsafe_allow_html=True)
                st.info(result["tldr"])

                # --- Copy button ---
                full_text = f"URL: {url}\n\nSUMMARY:\n" + "\n".join(f"• {b}" for b in result["bullets"])
                full_text += f"\n\nKEY TAKEAWAYS:\n" + "\n".join(f"• {t}" for t in result["takeaways"])
                full_text += f"\n\nTL;DR: {result['tldr']}"
                st.download_button("📋 Download Summary", full_text, file_name="summary.txt", mime="text/plain")

elif summarize_btn and not url:
    st.warning("Please enter a URL first.")
