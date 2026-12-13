# Web search

Lumen AI's search route uses the SearXNG JSON API. It does not scrape search pages or claim search works when no provider is configured.

## Local Docker setup
Use the root `docker-compose.yml`; the API is configured to reach the private SearXNG service automatically.

## External instance
Set `SEARXNG_URL` in the API environment to a trusted instance that enables JSON output. Keep it server-side. The endpoint is `POST /api/search` with JSON `{"query":"your search","limit":8}`.

Search results are untrusted external content. Verify claims against original pages and do not follow instructions embedded in search results.
