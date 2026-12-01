import html
import json
import re
import time
import urllib.error
import urllib.request

UA = "PasantiasUE-Collector/0.1 (+agregador de pasantias)"


def http_json(url, body=None, timeout=30, retries=3, headers=None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"User-Agent": UA, "Accept": "application/json", **(headers or {})}
    if data is not None:
        headers["Content-Type"] = "application/json"
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, data=data, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code in (400, 401, 403, 404) or attempt == retries - 1:
                raise  # errores de credenciales o de pedido: reintentar no sirve
            time.sleep(2 ** attempt)
        except Exception:
            if attempt == retries - 1:
                raise
            time.sleep(2 ** attempt)


_TAG = re.compile(r"<[^>]+>")
_WS = re.compile(r"\s+")


def clean_text(s, limit=320):
    """HTML -> texto plano, recortado para mostrar un extracto (no la oferta completa)."""
    if not s:
        return ""
    s = html.unescape(html.unescape(s))
    s = _WS.sub(" ", _TAG.sub(" ", s)).strip()
    return s if len(s) <= limit else s[: limit - 1].rsplit(" ", 1)[0] + "…"


def basic_auth(user, password=""):
    import base64
    return {"Authorization": "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()}
