"""
cli.py
Command-line version of the Webpage Summarizer.
Usage: python cli.py --url https://example.com --model llama3.2
"""

import argparse
from scraper import scrape_webpage
from summarizer import summarize_content


def main():
    parser = argparse.ArgumentParser(description="Webpage Summarizer CLI")
    parser.add_argument("--url", required=True, help="URL to summarize")
    parser.add_argument("--model", default="llama3.2", help="Ollama model name")
    parser.add_argument("--bullets", type=int, default=5, help="Number of bullet points")
    parser.add_argument("--takeaways", type=int, default=3, help="Number of key takeaways")
    args = parser.parse_args()

    print(f"\n{'='*60}")
    print(f"  Webpage Summarizer")
    print(f"  URL   : {args.url}")
    print(f"  Model : {args.model}")
    print(f"{'='*60}\n")

    print("Scraping webpage...")
    scraped = scrape_webpage(args.url)

    if scraped["error"]:
        print(f"ERROR: {scraped['error']}")
        return

    print(f"Scraped: '{scraped['title']}' ({scraped['word_count']} words)\n")
    print("Summarizing with Ollama...\n")

    result = summarize_content(
        text=scraped["text"],
        title=scraped["title"],
        model=args.model,
        num_bullets=args.bullets,
        num_takeaways=args.takeaways
    )

    if result["error"]:
        print(f"ERROR: {result['error']}")
        return

    print("📌 SUMMARY")
    print("-" * 40)
    for b in result["bullets"]:
        print(f"  • {b}")

    print("\n💡 KEY TAKEAWAYS")
    print("-" * 40)
    for t in result["takeaways"]:
        print(f"  • {t}")

    print("\n🎯 TL;DR")
    print("-" * 40)
    print(f"  {result['tldr']}")
    print()


if __name__ == "__main__":
    main()
