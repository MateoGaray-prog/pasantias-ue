"""Fuentes complementarias: Arbeitnow, Jobicy y portales de empleo de empresas
(Greenhouse y Ashby, que exponen sus búsquedas en JSON público)."""
import datetime as dt
import time

from .common import http_json, clean_text

# Empresas con sede/oficinas en la UE que publican en Greenhouse o Ashby.
# Agregar más es tan simple como sumar el "slug" del portal de la empresa.
GREENHOUSE = ["celonis", "hellofresh", "trivago", "wolt", "adyen", "sumup", "raisin", "datadog", "n26", "contentful",
              "deliveroo", "graphcore", "dataiku", "mirakl", "cabify"]
LEVER = ["palantir", "contentsquare"]
ASHBY = ["n8n", "deepl", "lovable", "synthesia", "elevenlabs", "alan", "qonto", "pennylane", "hcompany"]


def _iso(ts):
    try:
        if isinstance(ts, (int, float)):
            return dt.datetime.utcfromtimestamp(ts).date().isoformat()
        return str(ts)[:10]
    except Exception:
        return None


def arbeitnow(max_pages=10, log=print):
    url, n = "https://www.arbeitnow.com/api/job-board-api", 0
    for _ in range(max_pages):
        d = http_json(url)
        for j in d.get("data", []):
            n += 1
            yield {
                "source": "Arbeitnow", "source_id": j["slug"], "title": j["title"],
                "company": j.get("company_name", ""), "countries": [], "city": j.get("location", ""),
                "remote": bool(j.get("remote")), "url": j["url"], "posted": _iso(j.get("created_at")),
                "snippet": clean_text(j.get("description")), "_description": j.get("description", ""),
                "_tags": (j.get("tags") or []) + (j.get("job_types") or []),
            }
        url = (d.get("links") or {}).get("next")
        if not url:
            break
        time.sleep(0.5)
    log(f"  arbeitnow: {n} revisadas")


def jobicy(log=print):
    d = http_json("https://jobicy.com/api/v2/remote-jobs?count=100&geo=europe")
    jobs = d.get("jobs", [])
    for j in jobs:
        yield {
            "source": "Jobicy", "source_id": str(j["id"]), "title": j["jobTitle"],
            "company": j.get("companyName", ""), "countries": [], "city": j.get("jobGeo", ""),
            "remote": True, "url": j["url"], "posted": _iso(j.get("pubDate")),
            "snippet": clean_text(j.get("jobExcerpt")), "_description": j.get("jobDescription", ""),
            "_tags": (j.get("jobIndustry") or []) + [j.get("jobLevel") or ""],
        }
    log(f"  jobicy: {len(jobs)} revisadas")


def greenhouse(log=print):
    for slug in GREENHOUSE:
        try:
            d = http_json(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true")
        except Exception as e:
            log(f"  greenhouse/{slug}: error {e}")
            continue
        jobs = d.get("jobs", [])
        for j in jobs:
            loc = (j.get("location") or {}).get("name", "")
            yield {
                "source": "Greenhouse", "source_id": f"{slug}-{j['id']}", "title": j["title"],
                "company": j.get("company_name") or slug.capitalize(), "countries": [], "city": loc,
                "remote": "remote" in loc.lower(), "url": j["absolute_url"], "posted": _iso(j.get("updated_at")),
                "snippet": clean_text(j.get("content")), "_description": j.get("content", ""),
                "_tags": [d_["name"] for d_ in j.get("departments") or []],
            }
        log(f"  greenhouse/{slug}: {len(jobs)} revisadas")


def ashby(log=print):
    for slug in ASHBY:
        try:
            d = http_json(f"https://api.ashbyhq.com/posting-api/job-board/{slug}")
        except Exception as e:
            log(f"  ashby/{slug}: error {e}")
            continue
        jobs = d.get("jobs", [])
        for j in jobs:
            loc = j.get("location", "") or ""
            addr = ((j.get("address") or {}).get("postalAddress") or {}).get("addressCountry", "")
            yield {
                "source": "Ashby", "source_id": f"{slug}-{j['id']}", "title": j["title"],
                "company": slug.capitalize(), "countries": [], "city": f"{loc} {addr}".strip(),
                "remote": bool(j.get("isRemote")), "url": j.get("jobUrl"), "posted": _iso(j.get("publishedAt")),
                "snippet": clean_text(j.get("descriptionPlain") or j.get("descriptionHtml")),
                "_description": j.get("descriptionPlain", ""),
                "_tags": [j.get("department") or "", j.get("team") or ""],
            }
        log(f"  ashby/{slug}: {len(jobs)} revisadas")


def lever(log=print):
    for slug in LEVER:
        try:
            jobs = http_json(f"https://api.lever.co/v0/postings/{slug}?mode=json")
        except Exception as e:
            log(f"  lever/{slug}: error {e}")
            continue
        for j in jobs:
            cat = j.get("categories") or {}
            loc = cat.get("location", "") or ""
            yield {
                "source": "Lever", "source_id": f"{slug}-{j['id']}", "title": j["text"],
                "company": slug.capitalize(), "countries": [], "city": loc,
                "remote": (j.get("workplaceType") == "remote"), "url": j.get("hostedUrl"),
                "posted": _iso((j.get("createdAt") or 0) / 1000),
                "snippet": clean_text(j.get("descriptionPlain")), "_description": j.get("descriptionPlain", ""),
                "_tags": [cat.get("team") or "", cat.get("department") or ""],
            }
        log(f"  lever/{slug}: {len(jobs)} revisadas")
