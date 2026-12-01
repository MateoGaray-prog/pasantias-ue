"""Detección de pasantías y clasificación por carrera universitaria (multilingüe).

Estrategia, de más a menos confiable:
  1. palabras clave en el TÍTULO (en 10+ idiomas de la UE)
  2. código de ocupación ISCO-08 que trae EURES
  3. palabras clave en la DESCRIPCIÓN
"""
import re

import specialties

# ---------------------------------------------------------------- pasantía
# Términos que indican pasantía / práctica profesional en idiomas de la UE.
INTERNSHIP_TERMS = [
    r"intern(ship)?s?", r"trainee(ship)?", r"placement", r"graduate (program(me)?|scheme|trainee|analyst|consultant|engineer)", r"summer analyst", r"year in industry", r"industrial placement", r"spring week",
    r"praktikant(in)?", r"praktikum", r"pflichtpraktikum", r"werkstudent(in)?", r"abschlussarbeit",
    r"stage", r"stagiaire", r"alternance",
    r"pr[aá]cticas", r"becari[oa]", r"beca", r"contrato formativo", r"formativo para la obtenci[oó]n",
    r"tirocin(io|ante)", r"stagista",
    r"est[aá]gio", r"estagi[aá]ri[oa]",
    r"stagiair", r"afstudeerstage", r"meeloopstage",
    r"praktyk[ai]", r"praktykant(ka)?", r"sta[żz](ysta|ystka)?",
    r"st[aá][žz](ista|istka)?", r"brig[aá]da",
    r"harjoittelija", r"harjoittelu", r"praktikant", r"praktikplads",
    r"gyakornok", r"praktik[aă]", r"stagiu", r"praksa", r"pripravnik",
    r"πρακτικ[ήη]", r"ασκούμεν",
]
INTERNSHIP_RE = re.compile(r"(?<![\w])(" + "|".join(INTERNSHIP_TERMS) + r")(?![\w])", re.I)
# Falsos positivos: "stage" como "etapa" en inglés, puestos senior, FP/aprendices.
EXCLUDE_RE = re.compile(
    r"\b(senior|lead|head of|manager|director|principal|staff engineer|"
    r"ausbildung|azubi|sch(ü|ue)lerpraktikum|schulpraktikum|apprenti(ce|ssage)?|early[- ]stage|late[- ]stage|multi[- ]stage|stage manager|backstage)\b",
    re.I,
)


def is_internship(title: str, offering_code: str | None = None) -> bool:
    if offering_code == "internship":
        return not EXCLUDE_RE.search(title or "")
    return bool(INTERNSHIP_RE.search(title or "")) and not EXCLUDE_RE.search(title or "")


# ---------------------------------------------------------------- carreras
CAREERS = {
    "informatica": "Informática y Sistemas",
    "ingenieria": "Ingeniería",
    "arquitectura": "Arquitectura y Diseño",
    "ciencias": "Ciencias Exactas y Naturales",
    "salud": "Medicina y Salud",
    "educacion": "Educación",
    "economia": "Economía, Finanzas y Contabilidad",
    "administracion": "Administración y RR. HH.",
    "marketing": "Marketing, Ventas y Comunicación",
    "derecho": "Derecho",
    "sociales": "Psicología y Ciencias Sociales",
    "letras": "Periodismo, Letras e Idiomas",
    "artes": "Artes y Producción Audiovisual",
    "turismo": "Turismo, Hotelería y Gastronomía",
    "agro": "Agronomía, Veterinaria y Ambiente",
    "otras": "Otras / Sin especificar",
}

_KW = {
    "informatica": r"informatica|\bit\b|\bict\b|software|developer|desarrollador|entwickl|programm|informati|it[- ]support|devops|backend|frontend|full[- ]?stack|data scien|data engineer|machine learning|\bml\b|\bai\b|\bki\b|cyber|security analyst|cloud|web|\bapps?\b|computer science|sistemas|ict|sap|qa engineer|tester|datenanaly|data analy",
    "ingenieria": r"techniek|technisch|werktuigbouw|elektrotech|technik|inženjer|inženir|inżynier|engineer|ingenier|ingénieur|ingegner|ingenieur|engenharia|mechanical|mechatron|electrical|elektro|electronic|civil|bauingenieur|construction|automation|automatisierung|production|produktion|manufactur|process engineer|maschinenbau|logistics engineer|energy|energie|hardware|robot",
    "arquitectura": r"architect(?!ure)|arquitect|architett|architekt|interior|ux|ui[ /]|design|diseñ|grafik|graphic|industrial design",
    "ciencias": r"chemi|chemie|quími|biolog|physic|physik|físic|mathemat|matemát|statist|estadíst|laborat|labor|research scien|forschung|geolog|biotech",
    "salud": r"arzt|ärzt|zorg|verpleeg|terapevt|therap|ratownik|apothek|apotheek|pielęgniar|medic|médic|nurs|enferm|pflege|pharma|farmac|clinic|klinik|hospital|health|salud|sanit|physiother|fisioter|dental|psychiatr|radiolog",
    "educacion": r"leraar|onderwijs|lehr|učitelj|teach|teacher|docente|profesor|lehrer|education|educac|pädagog|pedagog|tutor|kindergarten|kita|school|escuela",
    "economia": r"boekhoud|financi|bankieren|verzeker|versicher|insurance|financ|finanz|accounting|account(ant)?|contab|buchhalt|controlling|audit|tax|steuer|fiscal|treasury|banking|bank|invest|econom|ökonom|actuar|risk",
    "administracion": r"lager|versand|magazijn|warehouse|kaufm|bedrijfskunde|bwl|betriebswirt|\bhr\b|human resources|recursos humanos|personal(wesen)?|recruit|talent|people|business admin|administra|office|operations|operativ|procurement|einkauf|supply chain|logistic|logístic|project management|consult|strategy|estrateg|management",
    "marketing": r"verkoop|verkauf|verkäuf|communica|komunika|marketing|sales|vertrieb|ventas|vendite|communication|comunicac|kommunikation|public relations|\bpr\b|social media|brand|content|seo|e-?commerce|customer success|business development|growth",
    "derecho": r"advoca|advokat|odvetni|rechtsanw|juridis|legal|law|lawyer|jurist|recht|derecho|abogad|avocat|avvocat|juríd|compliance|notar|paralegal",
    "sociales": r"psycholog|psicolog|sociolog|social work|trabajo social|sozialarbeit|sozialpädagog|political|polític|international relations|relaciones internacionales|\bngo\b|\bong\b|humanitarian|policy|anthropolog",
    "letras": r"vertaal|journalis|periodis|redakt|editor|translat|traduc|übersetz|interpret|copywrit|writer|lingu|language|idioma|literat|librar|biblio",
    "artes": r"video|film|cine|audiovis|photo|fotogra|music|músic|anima|art director|\barts?\b|kunst|theat|teatro|museum|museo|cultur|kultur|filmmaker|motion",
    "turismo": r"touris|turism|hotel|hospitality|hotelería|gastronom|chef|cook|koch|kitchen|cocina|restaurant|event|eventos|travel|reise",
    "agro": r"agri|agro|landwirt|farm|veterin|tierarzt|environment|ambient|umwelt|sustainab|nachhaltig|forest|forst|food scien|aliment|ecolog|climate|klima",
}
_KW_RE = {k: re.compile(v, re.I) for k, v in _KW.items()}

# ISCO-08 (grupo de 3 dígitos o 2 dígitos) -> carrera
_ISCO = {
    "211": "ciencias", "212": "ciencias", "213": "ciencias", "214": "ingenieria",
    "215": "ingenieria", "216": "arquitectura", "221": "salud", "222": "salud",
    "223": "salud", "224": "salud", "225": "agro", "226": "salud",
    "23": "educacion", "241": "economia", "242": "administracion", "243": "marketing",
    "25": "informatica", "261": "derecho", "262": "letras", "263": "sociales",
    "264": "letras", "265": "artes", "31": "ingenieria", "32": "salud",
    "331": "economia", "332": "marketing", "333": "administracion", "334": "administracion",
    "335": "administracion", "341": "derecho", "342": "educacion", "343": "artes",
    "35": "informatica", "4": "administracion", "51": "turismo", "52": "marketing",
    "53": "salud", "6": "agro", "94": "turismo",
}


def _from_isco(codes):
    for uri in codes or []:
        m = re.search(r"C(\d+)", uri)
        if not m:
            continue
        digits = m.group(1)
        for n in (3, 2, 1):
            if digits[:n] in _ISCO:
                return _ISCO[digits[:n]]
    return None


def _best_match(text):
    scores = {k: len(r.findall(text)) for k, r in _KW_RE.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else None


def classify(title: str, description: str = "", isco_codes=None, tags=None):
    """Devuelve (área, [especialidades]). Ver CAREERS y specialties.SPECIALTIES."""
    hint = " ".join([title or ""] + list(tags or []))
    area = (
        _best_match(hint)
        or _from_isco(isco_codes)
        or _best_match((description or "")[:1500])
        or "otras"
    )
    # 1) Especialidades nombradas en el título: son las más confiables.
    in_title = sorted(specialties.find(hint), key=lambda m: m[2])
    if in_title and not any(m[1] == area for m in in_title):
        area = in_title[0][1]  # el título nombra una especialidad de otra área: manda el título
    subs = [m[0] for m in in_title if m[1] == area]
    # 2) Si el título no alcanza, la especialidad más mencionada en la descripción
    #    (dentro del área ya decidida, y con al menos 2 menciones para evitar ruido).
    if not subs and area != "otras":
        in_desc = [m for m in specialties.find((description or "")[:3000]) if m[1] == area and m[3] >= 2]
        if in_desc:
            subs = [max(in_desc, key=lambda m: m[3])[0]]
    return area, subs[:3]
