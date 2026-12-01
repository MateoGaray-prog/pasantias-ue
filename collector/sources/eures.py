"""EURES — portal europeo de movilidad laboral (Comisión Europea).

Usa el mismo endpoint JSON público que el buscador de europa.eu/eures.
Combina el filtro oficial "internship" con búsquedas por palabra clave en
varios idiomas, porque muchos empleadores no marcan el tipo de contrato.
"""
import datetime as dt
import time
import uuid

from .common import http_json, clean_text

API = "https://europa.eu/eures/api/jv-searchengine/public/jv-search/search"
DETAIL = "https://europa.eu/eures/portal/jv-se/jv-details/{id}?lang=es"

KEYWORDS = [
    "internship", "intern", "trainee", "Praktikum", "Praktikant", "Werkstudent",
    "stage", "stagiaire", "prácticas", "becario", "tirocinio", "stagista",
    "estágio", "stagiair", "praktyka", "stażysta", "stáž", "harjoittelija",
    "praktikant", "gyakornok", "practică", "pripravnik",
]


# Pasada extra por país: la búsqueda global ordena por fecha y corta a las N
# páginas, así que los países con muchos avisos (DE, NL) tapan al resto.
# Acá cada país prioritario tiene su propia búsqueda, con sus palabras locales.
COUNTRY_KEYWORDS = {
    "fr": ["stage", "stagiaire", "internship", "stage de fin d'études"],
    "es": ["prácticas", "practicas", "becario", "becaria", "beca", "contrato formativo", "internship", "trainee"],
    "it": ["tirocinio", "tirocinante", "stage", "stagista", "internship"],
    "pt": ["estágio", "estagiário", "estagiária", "internship"],
    "be": ["stage", "stagiair", "stagiaire", "internship"],
    "ie": ["intern", "internship", "graduate", "trainee"],
    "pl": ["praktyki", "praktykant", "staż", "stażysta", "internship"],
    "at": ["praktikum", "praktikant", "internship"],
}


def _body(page, per_page, keyword=None, offering=None, location=None):
    return {
        "resultsPerPage": per_page, "page": page, "sortSearch": "MOST_RECENT",
        "keywords": [{"keyword": keyword, "specificSearchCode": "TITLE"}] if keyword else [],
        "publicationPeriod": None, "occupationUris": [], "skillUris": [],
        "requiredExperienceCodes": [], "positionScheduleCodes": [], "sectorCodes": [],
        "educationAndQualificationLevelCodes": [],
        "positionOfferingCodes": [offering] if offering else [],
        "locationCodes": [location] if location else [], "euresFlagCodes": [], "otherBenefitsCodes": [],
        "requiredLanguages": [], "minNumberPost": None, "sessionId": uuid.uuid4().hex,
    }


def _queries(max_pages):
    yield {"offering": "internship"}, max_pages
    for kw in KEYWORDS:
        yield {"keyword": kw}, max_pages
    for loc, kws in COUNTRY_KEYWORDS.items():
        for kw in kws:
            yield {"keyword": kw, "location": loc}, max_pages * 3


def fetch(max_pages=8, per_page=50, log=print):
    seen = set()
    for q, pages in _queries(max_pages):
        n = 0
        for page in range(1, pages + 1):
            try:
                d = http_json(API, _body(page, per_page, **q))
            except Exception as e:
                log(f"  eures {q}: error {e}")
                break
            jvs = d.get("jvs") or []
            for j in jvs:
                if j["id"] in seen:
                    continue
                seen.add(j["id"])
                n += 1
                countries = list((j.get("locationMap") or {}).keys())
                emp = j.get("employer") or {}
                ts = j.get("creationDate")
                yield {
                    "source": "EURES",
                    "source_id": j["id"],
                    "title": (j.get("title") or "").strip(),
                    "company": (emp.get("name") if isinstance(emp, dict) else None) or "",
                    "countries": countries,
                    "city": "",
                    "remote": False,
                    "url": DETAIL.format(id=j["id"]),
                    "posted": dt.datetime.utcfromtimestamp(ts / 1000).date().isoformat() if ts else None,
                    "snippet": clean_text(j.get("description")),
                    "_description": j.get("description") or "",
                    "_isco": j.get("jobCategoriesCodes") or [],
                    "_offering": j.get("positionOfferingCode"),
                    "languages": j.get("availableLanguages") or [],
                    "schedule": (j.get("positionScheduleCodes") or [None])[0],
                }
            if len(jvs) < per_page:
                break
            time.sleep(0.4)
        log(f"  eures {q}: {n} nuevas")
