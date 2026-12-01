"""Países de la Unión Europea (UE-27) y detección de país a partir de texto libre."""
import re

# Código ISO -> nombre en español
EU27 = {
    "AT": "Austria", "BE": "Bélgica", "BG": "Bulgaria", "HR": "Croacia",
    "CY": "Chipre", "CZ": "Chequia", "DK": "Dinamarca", "EE": "Estonia",
    "FI": "Finlandia", "FR": "Francia", "DE": "Alemania", "GR": "Grecia",
    "HU": "Hungría", "IE": "Irlanda", "IT": "Italia", "LV": "Letonia",
    "LT": "Lituania", "LU": "Luxemburgo", "MT": "Malta", "NL": "Países Bajos",
    "PL": "Polonia", "PT": "Portugal", "RO": "Rumania", "SK": "Eslovaquia",
    "SI": "Eslovenia", "ES": "España", "SE": "Suecia",
}

# Países fuera de la UE que también se incluyen (no están en EURES).
EXTRA = {"GB": "Reino Unido"}
COUNTRIES = {**EU27, **EXTRA}

# Nombres de país (varios idiomas) y ciudades frecuentes -> código ISO
_ALIASES = {
    "AT": ["austria", "österreich", "vienna", "wien", "graz", "linz", "salzburg", "innsbruck"],
    "BE": ["belgium", "belgique", "belgië", "brussels", "bruxelles", "brussel", "antwerp", "antwerpen", "ghent", "gent", "leuven", "liège"],
    "BG": ["bulgaria", "sofia", "plovdiv", "varna"],
    "HR": ["croatia", "hrvatska", "zagreb", "split"],
    "CY": ["cyprus", "nicosia", "limassol", "larnaca"],
    "CZ": ["czech", "czechia", "česko", "prague", "praha", "brno", "ostrava"],
    "DK": ["denmark", "danmark", "copenhagen", "københavn", "aarhus", "odense"],
    "EE": ["estonia", "eesti", "tallinn", "tartu"],
    "FI": ["finland", "suomi", "helsinki", "espoo", "tampere", "turku", "oulu"],
    "FR": ["france", "paris", "lyon", "marseille", "toulouse", "bordeaux", "lille", "nantes", "nice", "strasbourg", "montpellier", "rennes", "grenoble"],
    "DE": ["germany", "deutschland", "berlin", "munich", "münchen", "hamburg", "frankfurt", "cologne", "köln", "stuttgart", "düsseldorf", "dusseldorf", "leipzig", "dresden", "hannover", "nuremberg", "nürnberg", "bonn", "karlsruhe", "mannheim", "heidelberg", "essen", "dortmund", "bremen"],
    "GR": ["greece", "ελλάδα", "athens", "αθήνα", "thessaloniki"],
    "HU": ["hungary", "magyarország", "budapest", "debrecen"],
    "IE": ["ireland", "dublin", "cork", "galway", "limerick"],
    "IT": ["italy", "italia", "rome", "roma", "milan", "milano", "turin", "torino", "naples", "napoli", "bologna", "florence", "firenze", "genova", "venezia", "padova", "verona"],
    "LV": ["latvia", "latvija", "riga"],
    "LT": ["lithuania", "lietuva", "vilnius", "kaunas"],
    "LU": ["luxembourg", "luxemburg"],
    "MT": ["malta", "valletta"],
    "NL": ["netherlands", "nederland", "holland", "amsterdam", "rotterdam", "the hague", "den haag", "utrecht", "eindhoven", "groningen", "leiden", "delft"],
    "PL": ["poland", "polska", "warsaw", "warszawa", "krakow", "kraków", "wroclaw", "wrocław", "gdansk", "gdańsk", "poznan", "poznań", "lodz", "łódź", "katowice"],
    "PT": ["portugal", "lisbon", "lisboa", "porto", "braga", "coimbra"],
    "RO": ["romania", "românia", "bucharest", "bucurești", "cluj", "iasi", "iași", "timisoara", "timișoara"],
    "SK": ["slovakia", "slovensko", "bratislava", "košice", "kosice"],
    "SI": ["slovenia", "slovenija", "ljubljana", "maribor"],
    "ES": ["spain", "españa", "espana", "madrid", "barcelona", "valencia", "sevilla", "seville", "bilbao", "málaga", "malaga", "zaragoza"],
    "GB": ["united kingdom", "uk", "england", "scotland", "wales", "northern ireland", "great britain", "london", "manchester", "birmingham", "leeds", "glasgow", "edinburgh", "bristol", "liverpool", "cambridge", "oxford", "newcastle", "sheffield", "nottingham", "cardiff", "belfast", "reading", "southampton", "brighton", "leicester", "coventry", "milton keynes", "aberdeen"],
    "SE": ["sweden", "sverige", "stockholm", "gothenburg", "göteborg", "malmö", "malmo", "uppsala", "lund"],
}
_PATTERNS = [
    (code, re.compile(r"(?<![\w])(" + "|".join(re.escape(a) for a in names) + r")(?![\w])", re.I))
    for code, names in _ALIASES.items()
]

REMOTE_EU = "EU-REMOTE"  # país "virtual" para remotos abiertos a Europa
_REMOTE_EU_RE = re.compile(r"\b(europe|european union|\beu\b|emea|cet|cest)\b", re.I)


def detect_country(text: str) -> str | None:
    """Devuelve el código ISO del primer país UE-27 mencionado en el texto, o None."""
    if not text:
        return None
    best = None
    for code, pat in _PATTERNS:
        m = pat.search(text)
        if m and (best is None or m.start() < best[1]):
            best = (code, m.start())
    return best[0] if best else None


def is_remote_europe(text: str) -> bool:
    return bool(text and _REMOTE_EU_RE.search(text))
