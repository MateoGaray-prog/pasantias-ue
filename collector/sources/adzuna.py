"""Adzuna — agregador de empleo con API gratuita (requiere registrarse).

Claves: crear una cuenta en https://developer.adzuna.com/ y definir
    ADZUNA_APP_ID y ADZUNA_APP_KEY  como variables de entorno.
Sin claves, esta fuente se saltea sin error.

Adzuna cubre 8 países de la UE y el Reino Unido. Se le da más peso a los que EURES casi no
cubre (Italia, España, Francia, Polonia, Bélgica, Austria) y menos a Alemania
y Países Bajos, que ya están bien representados.
"""
import os
import time
import urllib.parse

from .common import http_json, clean_text

API = "https://api.adzuna.com/v1/api/jobs/{cc}/search/{page}"

# País -> términos en el idioma local, en orden de prioridad (primero los
# países que más interesan). Cada término se busca SOLO en el título.
COUNTRIES = {
    "gb": ["internship", "intern", "placement", "graduate scheme", "summer analyst", "trainee"],
    "fr": ["stage", "stagiaire", "internship"],
    "es": ["prácticas", "practicas", "becario", "becaria", "internship"],
    "it": ["tirocinio", "stage", "stagista", "internship"],
    "pl": ["praktyki", "staż", "stażysta", "internship"],
    "be": ["stage", "stagiair", "stagiaire", "internship"],
    "at": ["praktikum", "praktikant", "internship"],
    "de": ["praktikum", "werkstudent"],
    "nl": ["stage", "stagiair"],
}
MAX_PAGES_PER_TERM = 4
# La cuenta gratuita de Adzuna tiene límite de consultas por día y por mes.
# Con 4 corridas por día, 45 consultas por corrida queda dentro de un margen prudente.
MAX_CALLS = int(os.environ.get("ADZUNA_MAX_CALLS", "45"))


def enabled():
    return bool(os.environ.get("ADZUNA_APP_ID") and os.environ.get("ADZUNA_APP_KEY"))


def fetch(log=print, page_factor=1.0):
    if not enabled():
        log("  adzuna: sin claves (ADZUNA_APP_ID / ADZUNA_APP_KEY), se saltea")
        return
    auth = {"app_id": os.environ["ADZUNA_APP_ID"], "app_key": os.environ["ADZUNA_APP_KEY"]}
    calls, budget = 0, max(3, int(MAX_CALLS * page_factor))
    seen = set()
    for cc, terms in COUNTRIES.items():
        n = 0
        for term in terms:
            for page in range(1, MAX_PAGES_PER_TERM + 1):
                if calls >= budget:
                    log(f"  adzuna/{cc}: {n} nuevas (se alcanzó el tope de {budget} consultas)")
                    return
                q = {**auth, "results_per_page": 50, "title_only": term,
                     "sort_by": "date", "max_days_old": 60, "content-type": "application/json"}
                url = API.format(cc=cc, page=page) + "?" + urllib.parse.urlencode(q)
                calls += 1
                try:
                    d = http_json(url)
                except Exception as e:
                    log(f"  adzuna/{cc} '{term}': error {e}")
                    break
                res = d.get("results") or []
                for j in res:
                    sid = f"{cc}-{j.get('id')}"
                    if sid in seen:
                        continue
                    seen.add(sid)
                    n += 1
                    loc = j.get("location") or {}
                    yield {
                        "source": "Adzuna",
                        "source_id": sid,
                        "title": clean_text(j.get("title"), 200),
                        "company": (j.get("company") or {}).get("display_name", ""),
                        "countries": [cc.upper()],
                        "city": loc.get("display_name", ""),
                        "remote": False,
                        "url": j.get("redirect_url"),
                        "posted": (j.get("created") or "")[:10] or None,
                        "snippet": clean_text(j.get("description")),
                        "_description": j.get("description") or "",
                        "_tags": [(j.get("category") or {}).get("label", "")],
                    }
                if len(res) < 50:
                    break
                time.sleep(2.5)  # límite de Adzuna: ~25 consultas por minuto
        log(f"  adzuna/{cc}: {n} nuevas")
    log(f"  adzuna: {calls} consultas usadas")
