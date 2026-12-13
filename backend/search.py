"""SearXNG JSON search adapter. No search service is bundled or secretly scraped."""
import os
import httpx
from fastapi import HTTPException

async def search_web(query: str, limit: int = 8):
    endpoint=os.getenv("SEARXNG_URL","").strip().rstrip("/")
    if not endpoint:
        raise HTTPException(503,"Web search is not configured. Set SEARXNG_URL to a trusted SearXNG instance.")
    if not endpoint.startswith(("https://","http://")):
        raise HTTPException(500,"SEARXNG_URL must be an http(s) URL.")
    try:
        async with httpx.AsyncClient(timeout=15,follow_redirects=False) as client:
            response=await client.get(endpoint+"/search",params={"q":query,"format":"json","categories":"general"})
            response.raise_for_status()
            payload=response.json()
    except (httpx.HTTPError,ValueError) as exc:
        raise HTTPException(502,"Configured search service could not complete the request.") from exc
    results=[]
    for item in payload.get("results",[])[:max(1,min(limit,10))]:
        url=item.get("url","")
        if not url.startswith(("https://","http://")):
            continue
        results.append({"title":str(item.get("title",""))[:300],"url":url,"snippet":str(item.get("content",""))[:1200],"engine":str(item.get("engine",""))[:80]})
    return {"query":query,"results":results}
