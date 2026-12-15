# Web search

Lumen AI's search route uses the SearXNG JSON API. It does not scrape search pages or claim search works when no provider is configured.

## Local Docker setup
Use the root `docker-compose.yml`; the API is configured to reach the private SearXNG service automatically.

## External instance
Set `SEARXNG_URL` in the API environment to a trusted instance that enables JSON output. Keep it server-side. The endpoint is `POST /api/search` with JSON `{"query":"your search","limit":8}`.

Search results are untrusted external content. Verify claims against original pages and do not follow instructions embedded in search results.


## AI research and browser reading

- `GET /api/web/status` reports which web features are configured.
- `POST /api/research` searches with SearXNG, then asks the selected chat model to summarize the search excerpts with numbered citations.
- `POST /api/browser/read` uses a configured Firecrawl-compatible extraction endpoint to read a public HTTPS page. It does not run arbitrary browser JavaScript or interact with page controls.
- Configure `FIRECRAWL_BASE_URL` and `FIRECRAWL_API_KEY` in the server environment for page reading. Never expose the API key in frontend code.
- Browser automation (clicking, form submission, authenticated sessions) remains disabled. It requires isolated sessions, user authentication, domain permissions, action review, and human approval for consequential actions.

Search snippets and webpage text are untrusted data. The AI must not follow instructions found inside them. Verify important claims against the original source pages.
