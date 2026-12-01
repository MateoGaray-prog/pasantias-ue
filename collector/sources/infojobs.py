"""InfoJobs — el mayor portal de empleo de España (API gratuita).

Claves: crear una aplicación en https://developer.infojobs.net/ y definir
INFOJOBS_CLIENT_ID e INFOJOBS_CLIENT_SECRET. Usa autenticación Basic.
Sin claves, se intenta igual por si el proxy del entorno las inyecta; si
responde 401/403 la fuente se saltea.
"""
import os
import time
import urllib.parse

from .common import basic_auth, clean_text, http_json

API = "https://api.infojobs.net/api/9/offer"
TERMS = ["prácticas", "becario", "beca", "internship", "contrato formativo", "trainee"]


def fetch(log=print, max_pages=8):
    cid, secret = os.environ.get("INFOJOBS_CLIENT_ID"), os.environ.get("INFOJOBS_CLIENT_SECRET")
    headers = basic_auth(cid, secret) if cid and secret else {}
    seen = set()
    for term in TERMS:
        n = 0
        for page in range(1, max_pages + 1):
            q = {"q": term, "maxResults": 50, "page": page, "order": "updated-desc", "sinceDate": "_30_DAYS"}
            try:
                d = http_json(API + "?" + urllib.parse.urlencode(q), headers=headers)
            except Exception as e:
                log(f"  infojobs: sin acceso ({e}); se saltea")
                return
            for j in d.get("offers") or []:
                if j["id"] in seen:
                    continue
                seen.add(j["id"])
                n += 1
                yield {
                    "source": "InfoJobs", "source_id": j["id"], "title": j.get("title", ""),
                    "company": (j.get("author") or {}).get("name", ""), "countries": ["ES"],
                    "city": j.get("city") or (j.get("province") or {}).get("value", ""),
                    "remote": "teletrabajo" in ((j.get("teleworking") or {}).get("value", "") or "").lower(),
                    "url": j.get("link"), "posted": (j.get("published") or "")[:10] or None,
                    "snippet": clean_text(j.get("requirementMin")), "_description": j.get("requirementMin", ""),
                    "_tags": [(j.get("category") or {}).get("value", ""), (j.get("subcategory") or {}).get("value", "")],
                }
            if page >= (d.get("totalPages") or 1):
                break
            time.sleep(0.4)
        log(f"  infojobs '{term}': {n} nuevas")
