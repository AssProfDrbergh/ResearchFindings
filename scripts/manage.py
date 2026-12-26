#!/usr/bin/env python3
"""Change publication visibility; regenerate public output with build.py."""
import argparse, json
from build import HIDDEN, parse, hidden_slugs

def change(action, title):
    papers = parse()
    hidden = hidden_slugs(papers)
    if action == "publish":
        return hidden
    paper = next((p for p in papers if p["title"] == title), None)
    if paper is None:
        raise ValueError("Select an existing paper")
    if action == "hide":
        hidden.add(paper["slug"])
    elif action == "restore":
        hidden.discard(paper["slug"])
    else:
        raise ValueError("Unknown action")
    if len(hidden) == len(papers):
        raise ValueError("At least one work must remain published")
    HIDDEN.write_text(json.dumps(sorted(hidden), indent=2) + "\n", encoding="utf-8")
    print(f"{action}: {paper['title']}")
    return hidden

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["publish", "hide", "restore"])
    parser.add_argument("title", nargs="?", default="")
    args = parser.parse_args()
    change(args.action, args.title)
