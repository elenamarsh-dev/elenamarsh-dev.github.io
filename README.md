# elenamarsh-dev.github.io

Source of [elenamarsh-dev.github.io](https://elenamarsh-dev.github.io/) — Elena Marsh's
personal site and blog: practical notes on building reliable LLM tools (API clients,
agents, streaming, structured outputs, evaluation).

Plain static HTML, no build step required to serve. Article sources live in `posts/`
as Markdown; `python3 build_site.py` regenerates `index.html`, `blog/`, `feed.xml`,
`sitemap.xml`, and `404.html` from them (standard library only).

Preview locally: `python3 -m http.server` in this directory, then open
http://localhost:8000.
