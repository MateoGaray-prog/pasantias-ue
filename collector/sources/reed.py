"""Reed.co.uk — el mayor portal de empleo del Reino Unido (API gratuita).

Clave: registrarse en https://www.reed.co.uk/developers/jobseeker y definir
REED_API_KEY. La API usa autenticación Basic (la clave como usuario, sin
contraseña). Sin clave, se intenta igual por si el proxy del entorno la
inyecta; si responde 401/403 la fuente se saltea.
"""
import datetime as dt
import os
import time
import urllib.parse

from .common import basic_auth, clean_text, http_json

API = "https://www.reed.co.uk/api/1.0/search"
TERMS = ["internship", "intern", "placement", "graduate scheme", "summer internship", "trainee", "year in industry"]


def _date(s):
    try:
        return dt.datetime.strptime(s, "%d/%m/%Y").date().isoformat()
    except Exception:
        return None


def fetch(log=print, max_pages=6):
    key = os.environ.get("REED_API_KEY")
    headers = basic_auth(key) if key else {}
    seen = set()
    for term in TERMS:
        n = 0
        for page in range(max_pages):
            q = {"keywords": term, "resultsToTake": 100, "resultsToSkip": page * 100}
            try:
                d = http_json(API + "?" + urllib.parse.urlencode(q), headers=headers)
            except Exception as e:
                log(f"  reed: sin acceso ({e}); se saltea")
                return
            res = d.get("results") or []
            for j in res:
                if j["jobId"] in seen:
                    continue
                seen.add(j["jobId"])
                n += 1
                yield {
                    "source": "Reed", "source_id": str(j["jobId"]), "title": j.get("jobTitle", ""),
                    "company": j.get("employerName", ""), "countries": ["GB"], "city": j.get("locationName", ""),
                    "remote": False, "url": j.get("jobUrl"), "posted": _date(j.get("date", "")),
                    "snippet": clean_text(j.get("jobDescription")), "_description": j.get("jobDescription", ""),
                    "_tags": [],
                }
            if len(res) < 100:
                break
            time.sleep(0.4)
        log(f"  reed '{term}': {n} nuevas")
