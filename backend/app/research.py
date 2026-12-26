import os, re
from urllib.parse import urlparse
import httpx
from bs4 import BeautifulSoup

KEYWORDS = {
    "customer_portal": ["kundeportal", "customer portal", "min side", "selvbetjening"],
    "webshop": ["webshop", "e-handel", "shop"],
    "booking_platform": ["booking", "book tid", "reservation"],
    "login": ["log ind", "login", "sign in"],
    "api": ["api documentation", "api-dokumentation", "developer api"],
    "integration": ["integration", "integrationsplatform", "systemintegration"],
    "mobile_app": ["app store", "google play", "mobilapp"],
    "cloud_migration": ["cloud migration", "flytter til cloud", "cloud-migrering"],
    "cloud_project": ["azure", "aws", "cloud platform", "cloud"],
    "security_compliance": ["iso 27001", "informationssikkerhed", "cybersikkerhed"],
}
HEADERS = {"User-Agent": "SENTINEL-MVP/0.1 (passive company research; contact: admin@example.invalid)"}

async def research_website(url: str):
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("Website must be a valid http(s) URL")
    # Guard against obvious local/private targets. Production should also enforce DNS/IP checks
    # after resolution and re-check redirects to mitigate SSRF.
    host = parsed.hostname.lower()
    if host in {"localhost", "127.0.0.1", "::1"} or host.endswith(".local"):
        raise ValueError("Local/private hostnames are not allowed")
    async with httpx.AsyncClient(timeout=15, follow_redirects=True, headers=HEADERS) as client:
        response = await client.get(url)
        response.raise_for_status()
    soup = BeautifulSoup(response.text[:2_000_000], "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    text = re.sub(r"\s+", " ", soup.get_text(" ", strip=True)).lower()
    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    found = []
    for signal, terms in KEYWORDS.items():
        matches = [term for term in terms if term in text]
        if matches:
            found.append((signal, f"Public website text contains indicators: {', '.join(matches[:4])}. Page title: {title[:180]}", 0.65))
    if found:
        found.append(("public_digital_service", f"Public website successfully retrieved; title: {title[:180]}", 0.55))
    return found, str(response.url)
