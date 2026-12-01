"""Recolector de pasantías en la Unión Europea.

Uso:  python3 collector/collect.py            (escribe data/offers.json)
      python3 collector/collect.py --quick    (menos páginas, para probar)

Solo usa la biblioteca estándar de Python: no hay que instalar nada.
"""
import datetime as dt
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from classify import CAREERS, classify, is_internship  # noqa: E402
from specialties import LABELS as SPECIALTIES  # noqa: E402
from geo import COUNTRIES, REMOTE_EU, detect_country, is_remote_europe  # noqa: E402
from sources import adzuna, boards, eures, infojobs, reed  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "offers.json"
WEB_COPY = ROOT / "web" / "offers.json"  # la página lee este archivo


def resolve_countries(o):
    if o["countries"]:
        return [c for c in o["countries"] if c in COUNTRIES]
    c = detect_country(o["city"]) or detect_country(o["title"])
    if c:
        return [c]
    if o["remote"] and (is_remote_europe(o["city"]) or o["source"] in ("Jobicy", "Arbeitnow")):
        return [REMOTE_EU]
    return []


def norm_key(o):
    """Clave para eliminar duplicados entre fuentes (misma empresa + mismo título)."""
    t = re.sub(r"[^a-z0-9]+", " ", (o["title"] or "").lower()).strip()
    return f"{(o['company'] or '').lower().strip()}|{t}|{','.join(o['countries'])}"


def main():
    quick = "--quick" in sys.argv
    raw = []
    print("EURES…")
    raw += list(eures.fetch(max_pages=2 if quick else 8))
    for name, fn in [("Arbeitnow", lambda: boards.arbeitnow(max_pages=2 if quick else 10)),
                     ("Jobicy", boards.jobicy), ("Greenhouse", boards.greenhouse), ("Ashby", boards.ashby), ("Lever", boards.lever),
                     ("Reed", reed.fetch), ("InfoJobs", infojobs.fetch),
                     ("Adzuna", lambda: adzuna.fetch(page_factor=0.34 if quick else 1.0))]:
        print(f"{name}…")
        try:
            raw += list(fn())
        except Exception as e:
            print(f"  {name}: error {e}")

    offers, seen = [], set()
    for o in raw:
        if not is_internship(o["title"], o.get("_offering")):
            continue
        o["countries"] = resolve_countries(o)
        if not o["countries"]:
            continue  # fuera de la UE-27 y del Reino Unido
        k = norm_key(o)
        if k in seen:
            continue
        seen.add(k)
        o["career"], o["subs"] = classify(o["title"], o.get("_description", ""), o.get("_isco"), o.get("_tags"))
        offers.append({k: v for k, v in o.items() if not k.startswith("_")})

    offers.sort(key=lambda o: o.get("posted") or "", reverse=True)
    OUT.parent.mkdir(exist_ok=True)
    payload = {
        "generated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes"),
        "countries": {**COUNTRIES, REMOTE_EU: "Remoto (Europa)"},
        "careers": CAREERS,
        "specialties": SPECIALTIES,
        "offers": offers,
    }
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    OUT.write_text(text)
    WEB_COPY.write_text(text)
    by_src = {}
    for o in offers:
        by_src[o["source"]] = by_src.get(o["source"], 0) + 1
    print(f"\n{len(offers)} pasantías en la UE (de {len(raw)} avisos revisados) -> {OUT}")
    print("Por fuente:", by_src)


if __name__ == "__main__":
    main()
