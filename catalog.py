"""
Conservative Internet Archive search adapter.

Important:
- Search results are NOT automatically considered reusable.
- Only items with an explicit public-domain or Creative Commons licence
  are surfaced for review.
- Users must still check the item's rights page, licence conditions,
  territory restrictions, and attribution requirements before distribution.
"""
import requests
from urllib.parse import quote

ADVANCED_SEARCH = "https://archive.org/advancedsearch.php"
METADATA_URL = "https://archive.org/metadata/{identifier}"

def _license_is_open(metadata):
    md = metadata.get("metadata", {}) or {}
    licence = str(md.get("licenseurl", "") or "").lower()
    rights = str(md.get("rights", "") or "").lower()
    # Conservative allow-list. No blanket assumption that all Archive.org
    # media is free to redistribute.
    open_markers = (
        "creativecommons.org/licenses/",
        "creativecommons.org/publicdomain/",
        "public domain",
        "public-domain",
    )
    combined = licence + " " + rights
    return any(marker in combined for marker in open_markers), (licence or rights or "Not stated")

def search_free_media(query, limit=15):
    params = {
        "q": f'title:({query}) AND mediatype:movies',
        "fl[]": ["identifier", "title", "year", "creator", "description"],
        "rows": limit,
        "page": 1,
        "output": "json",
    }
    response = requests.get(ADVANCED_SEARCH, params=params, timeout=20)
    response.raise_for_status()
    docs = response.json().get("response", {}).get("docs", [])
    results = []

    for doc in docs:
        identifier = doc.get("identifier")
        if not identifier:
            continue
        try:
            meta_response = requests.get(
                METADATA_URL.format(identifier=quote(identifier, safe="")),
                timeout=15
            )
            meta_response.raise_for_status()
            metadata = meta_response.json()
        except requests.RequestException:
            continue

        allowed, licence = _license_is_open(metadata)
        if not allowed:
            continue

        files = metadata.get("files", []) or []
        playable = [
            f for f in files
            if str(f.get("name", "")).lower().endswith((".mp4", ".webm", ".ogv"))
            and f.get("source") != "metadata"
            and not f.get("private")
        ]
        if not playable:
            continue

        chosen = playable[0]
        md = metadata.get("metadata", {}) or {}
        results.append({
            "identifier": identifier,
            "title": doc.get("title") or md.get("title") or identifier,
            "year": doc.get("year") or md.get("year") or "Year unknown",
            "creator": doc.get("creator") or md.get("creator") or "Creator not listed",
            "license": licence,
            "source_url": f"https://archive.org/details/{identifier}",
            "play_url": f"https://archive.org/download/{identifier}/{quote(chosen['name'])}",
        })
    return results
