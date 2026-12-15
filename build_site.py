#!/usr/bin/env python3
"""Build Elena's static site from drafts/*.md into a fresh repo dir. Stdlib only."""
import html, os, re, sys, datetime
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "posts")
DST = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
META = [
 ("resilient-llm-api-client","Building a Resilient OpenAI-Compatible API Client","Retries, timeouts, and idempotency: the boring layer that decides whether your LLM feature survives a bad afternoon at the provider."),
 ("streaming-responses-without-tears","Streaming Responses Without Tears","Parsing SSE deltas, handling truncation, and knowing when a stream is actually finished."),
 ("minimal-agent-loop-python","A Minimal Agent Loop in Python","Tool calling, termination conditions, and budgets in about a hundred lines you can actually read."),
 ("structured-outputs-json-repair","Structured Outputs and JSON Repair","Schema validation, bounded repair loops, and what to do when the model hands you almost-JSON."),
 ("context-window-management","Context Window Management for Long Tasks","Budgeting tokens across system prompt, history, tools, and output so long tasks degrade gracefully."),
 ("fallback-chains-model-providers","Fallback Chains Across Model Providers","Routing across providers without silently changing behaviour: capability tiers, health checks, and honest degradation."),
 ("evaluating-llm-outputs-on-a-budget","Evaluating LLM Outputs on a Budget","Small golden sets, canary prompts, and cheap checks that catch regressions and silent model swaps."),
 ("headless-browser-snapshots-playwright","Headless Browser Snapshots with Playwright","Full-page screenshots plus clean text snapshots: waiting strategies, cleanup, and deterministic captures."),
]
DATE = "2026-12-15"
def inline(s):
    s = html.escape(s)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'<em>\1</em>', s)
    s = re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)', r'<a href="\2">\1</a>', s)
    return s
def md_to_html(md):
    out, lines, i = [], md.splitlines(), 0
    while i < len(lines):
        l = lines[i]
        if l.startswith("```"):
            lang = l[3:].strip(); buf = []; i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i]); i += 1
            i += 1
            out.append(f'<pre><code class="language-{html.escape(lang)}">{html.escape(chr(10).join(buf))}</code></pre>'); continue
        m = re.match(r'^(#{1,4})\s+(.*)', l)
        if m:
            lvl = len(m.group(1)); out.append(f"<h{lvl}>{inline(m.group(2).strip())}</h{lvl}>"); i += 1; continue
        if re.match(r'^\s*[-*]\s+', l) or re.match(r'^\s*\d+\.\s+', l):
            ordered = bool(re.match(r'^\s*\d+\.\s+', l)); items = []
            while i < len(lines) and (re.match(r'^\s*[-*]\s+', lines[i]) or re.match(r'^\s*\d+\.\s+', lines[i])):
                items.append(re.sub(r'^\s*(?:[-*]|\d+\.)\s+', '', lines[i])); i += 1
                while i < len(lines) and lines[i].startswith("  ") and lines[i].strip() and not re.match(r'^\s*(?:[-*]|\d+\.)\s+', lines[i]):
                    items[-1] += " " + lines[i].strip(); i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>"); continue
        if l.startswith("> "):
            out.append(f"<blockquote>{inline(l[2:])}</blockquote>"); i += 1; continue
        if re.match(r'^-{3,}$', l.strip()):
            out.append("<hr>"); i += 1; continue
        if not l.strip():
            i += 1; continue
        buf = [l.strip()]; i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r'^(#{1,4}\s|```|[-*]\s|\d+\.\s|>)', lines[i]):
            buf.append(lines[i].strip()); i += 1
        out.append(f"<p>{inline(' '.join(buf))}</p>")
    return "\n".join(out)
CSS = """
:root{--accent:#0f766e;--accent-dark:#115e59;--ink:#1f2937;--muted:#5b6472;--bg:#fbfcfc;--card:#fff;--line:#e3e8e8;--code-bg:#f1f5f5}
@media(prefers-color-scheme:dark){:root{--accent:#2dd4bf;--accent-dark:#5eead4;--ink:#e5e7eb;--muted:#9ca3af;--bg:#111827;--card:#1f2937;--line:#374151;--code-bg:#0b1220}}
*{box-sizing:border-box}body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;background:var(--bg);color:var(--ink);line-height:1.65}
.wrap{max-width:720px;margin:0 auto;padding:0 20px}
header.site{padding:28px 0 18px;border-bottom:3px solid var(--accent);margin-bottom:36px;display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:8px}
header.site .name{font-size:1.3rem;font-weight:700;color:var(--ink)}nav a{margin-left:18px}
a{color:var(--accent-dark);text-decoration:none}a:hover{text-decoration:underline}
h1{line-height:1.2;letter-spacing:-.02em}h2{margin-top:1.6em}
.meta{color:var(--muted);font-size:.92rem}
.card{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:6px;padding:14px 18px;margin-bottom:12px}
.card h3{margin:0 0 4px}.card p{margin:0;color:var(--muted)}
pre{background:var(--code-bg);border:1px solid var(--line);border-radius:6px;padding:14px;overflow-x:auto;font-size:.88rem;line-height:1.5}
code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:.92em}
p code,li code{background:var(--code-bg);padding:1px 5px;border-radius:4px}
blockquote{border-left:4px solid var(--accent);margin:1em 0;padding:.2em 1em;color:var(--muted)}
footer{border-top:1px solid var(--line);margin-top:48px;padding:20px 0 40px;color:var(--muted);font-size:.9rem}
"""
def page(title, desc, body):
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="alternate" type="application/rss+xml" title="Elena Marsh — Writing" href="/feed.xml">
<style>{CSS}</style></head><body><div class="wrap">
<header class="site"><a class="name" href="/">Elena Marsh</a>
<nav><a href="/blog/">Writing</a><a href="/#projects">Projects</a><a href="https://github.com/elenamarsh-dev">GitHub</a></nav></header>
<main>{body}</main>
<footer>© 2026 Elena Marsh · <a href="/feed.xml">RSS</a> · <a href="https://github.com/elenamarsh-dev">github.com/elenamarsh-dev</a></footer>
</div></body></html>"""
os.makedirs(f"{DST}/blog", exist_ok=True)
cards = []
for slug, title, desc in META:
    md = open(f"{SRC}/{slug}.md").read().strip()
    words = len(md.split())
    body = f'<p class="meta">{DATE} · {words} words</p>\n' + md_to_html(md) + '\n<p><a href="/blog/">← All writing</a></p>'
    os.makedirs(f"{DST}/blog/{slug}", exist_ok=True)
    open(f"{DST}/blog/{slug}/index.html", "w").write(page(f"{title} — Elena Marsh", desc, body))
    cards.append(f'<div class="card"><h3><a href="/blog/{slug}/">{html.escape(title)}</a></h3><p>{html.escape(desc)}</p><p class="meta">{DATE}</p></div>')
    print(slug, words, "words")
open(f"{DST}/blog/index.html", "w").write(page("Writing — Elena Marsh",
    "Notes on building reliable LLM tools: API clients, agents, streaming, structured outputs, and evaluation.",
    "<h1>Writing</h1><p>Practical notes on building small, reliable tools around LLM APIs — the failure modes included.</p>" + "\n".join(cards)))
projects = [
 ("llm-api-playground","Examples and a small client wrapper for OpenAI-compatible chat APIs — streaming, retries, and token usage."),
 ("agent-task-starter","A minimal, readable agent loop with tool calling — calculator, sandboxed file reads, and web fetch."),
 ("page-snapshot-tool","A CLI that saves full-page screenshots and cleaned text snapshots of web pages, built on Playwright."),
]
proj = "\n".join(f'<div class="card"><h3><a href="https://github.com/elenamarsh-dev/{n}">{n}</a></h3><p>{d}</p></div>' for n, d in projects)
home = f"""<h1>Elena Marsh</h1>
<p><strong>Indie developer building AI tools &amp; automation.</strong></p>
<p>I'm an independent developer who likes small, focused tools that do one job well. Most of my recent work sits around large language models — wiring up API integrations, building small agents that can use tools, and automating the repetitive parts of web work. I write mostly Python, keep things dependency-light, and prefer code that's easy to read and easy to throw away.</p>
<h2 id="projects">Projects</h2>{proj}
<h2>Latest writing</h2>{''.join(cards[:4])}
<p><a href="/blog/">All writing →</a></p>
<h2>Links</h2><ul>
<li>GitHub — <a href="https://github.com/elenamarsh-dev">github.com/elenamarsh-dev</a></li>
<li>Email — <a href="mailto:hongvelmora@tutamail.com">hongvelmora@tutamail.com</a></li>
<li>RSS — <a href="/feed.xml">feed.xml</a></li></ul>"""
open(f"{DST}/index.html", "w").write(page("Elena Marsh — Indie Developer",
    "Elena Marsh is an indie developer building AI tools and automation, and writing about reliable LLM tooling.", home))
items = "\n".join(f"""<item><title>{html.escape(t)}</title><link>https://elenamarsh-dev.github.io/blog/{s}/</link>
<guid>https://elenamarsh-dev.github.io/blog/{s}/</guid><pubDate>Tue, 15 Dec 2026 00:00:00 GMT</pubDate>
<description>{html.escape(d)}</description></item>""" for s, t, d in META)
open(f"{DST}/feed.xml", "w").write(f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Elena Marsh — Writing</title>
<link>https://elenamarsh-dev.github.io/blog/</link>
<description>Practical notes on building reliable LLM tools.</description>
{items}</channel></rss>""")
urls = ["https://elenamarsh-dev.github.io/", "https://elenamarsh-dev.github.io/blog/"] + [f"https://elenamarsh-dev.github.io/blog/{s}/" for s,_,_ in META]
open(f"{DST}/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "\n".join(f"<url><loc>{u}</loc><lastmod>{DATE}</lastmod></url>" for u in urls) + "\n</urlset>")
open(f"{DST}/404.html", "w").write(page("Not found — Elena Marsh", "Page not found.",
    '<h1>404</h1><p>That page does not exist. <a href="/">Home</a> · <a href="/blog/">Writing</a></p>'))
print("built into", DST)
