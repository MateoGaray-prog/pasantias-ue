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

# país -> (términos en el idioma local, páginas de 50 resultados)
COUNTRIES = {
    "gb": ("internship intern placement graduate trainee", 10),
    "fr": ("stage stagiaire internship", 10),
    "es": ("prácticas practicas becario becaria internship", 10),
    "it": ("tirocinio tirocinante stage stagista internship", 6),
    "es": ("prácticas practicas becario becaria internship", 6),
    "fr": ("stage stagiaire internship", 6),
    "pl": ("praktyki praktykant stażysta staż internship", 5),
    "be": ("stage stagiair stagiaire internship", 4),
    "at": ("praktikum praktikant werkstudent internship", 4),
    "de": ("praktikum praktikant werkstudent internship", 2),
    "nl": ("stage stagiair internship traineeship", 2),
}


def enabled():
    return bool(os.environ.get("ADZUNA_APP_ID") and os.environ.get("ADZUNA_APP_KEY"))


def fetch(log=print, page_factor=1.0):
    if not enabled():
        log("  adzuna: sin claves (ADZUNA_APP_ID / ADZUNA_APP_KEY), se saltea")
        return
    auth = {"app_id": os.environ["ADZUNA_APP_ID"], "app_key": os.environ["ADZUNA_APP_KEY"]}
    for cc, (terms, pages) in COUNTRIES.items():
        n = 0
        for page in range(1, max(1, int(pages * page_factor)) + 1):
            # what_or busca cualquiera de los términos; luego collect.py filtra por título.
            q = {**auth, "results_per_page": 50, "what_or": terms,
                 "sort_by": "date", "max_days_old": 60, "content-type": "application/json"}
            url = API.format(cc=cc, page=page) + "?" + urllib.parse.urlencode(q)
            try:
                d = http_json(url)
            except Exception as e:
                log(f"  adzuna/{cc} pág. {page}: error {e}")
                break
            res = d.get("results") or []
            for j in res:
                n += 1
                loc = j.get("location") or {}
                yield {
                    "source": "Adzuna",
                    "source_id": f"{cc}-{j.get('id')}",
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
            time.sleep(0.6)
        log(f"  adzuna/{cc}: {n} revisadas")
