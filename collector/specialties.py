"""Especialidades (segundo nivel) dentro de cada área de carrera.

Cada especialidad tiene: clave, área a la que pertenece, nombre en español y
raíces de palabras en varios idiomas de la UE (en, de, fr, es, it, nl, pt, pl).
Las raíces se buscan al COMIENZO de una palabra, así "cell" no coincide con
"excellent". Para sumar una especialidad, agregar una línea a la lista.
"""
import re

SPECIALTIES = [
    # ---- Informática y Sistemas
    ("software", "informatica", "Desarrollo de software", r"software|developer|entwickl|développeur|desarrollador|sviluppat|ontwikkelaar|programm|backend|back-end|frontend|front-end|full[- ]?stack|web ?develop|mobile|ios\b|android|java\b|python|javascript|typescript|react|\.net|c\+\+"),
    ("datos-ia", "informatica", "Ciencia de datos e IA", r"data ?scien|data ?analy|datenanaly|data engineer|daten|machine learning|ml\b|ai\b|ki\b|künstliche|intelligence artificielle|inteligencia artificial|intelligenza artificiale|deep learning|llm|nlp|computer vision|bi\b|business intelligence|analytics|power ?bi|tableau"),
    ("ciberseguridad", "informatica", "Ciberseguridad", r"cyber|it[- ]?security|information security|informationssicherheit|sécurité informatique|ciberseguridad|sicurezza informatica|pentest|soc\b"),
    ("infra", "informatica", "Redes, cloud e infraestructura", r"network|netzwerk|réseau|devops|cloud|infrastru|system ?admin|sysadmin|it[- ]?support|helpdesk|service ?desk|it[- ]?admin|systemadministr|linux|kubernetes"),
    ("sistemas-info", "informatica", "Sistemas de información y ERP", r"sap\b|erp\b|wirtschaftsinformatik|business informatics|information systems|crm\b|salesforce|it[- ]?consult|it[- ]?projekt"),

    # ---- Ingeniería
    ("aeroespacial", "ingenieria", "Ingeniería aeroespacial", r"aero|aerospace|aviation|luftfahrt|raumfahrt|luft- und raumfahrt|aéronaut|aeronáut|aeronaut|aircraft|flugzeug|avion|satellit|space|drone|uav\b|airbus|propulsion|avionic"),
    ("mecanica", "ingenieria", "Ingeniería mecánica", r"mechanical|maschinenbau|mécanique|mecánic|meccanic|werktuigbouw|mechanik|konstrukt|cad\b|catia|solidworks|mechanic|thermodynam|fluid"),
    ("electrica", "ingenieria", "Ingeniería eléctrica y electrónica", r"electrical|elektrotechn|elektro|électrique|électronique|eléctric|electrónic|elettric|elettronic|electronic|elektronik|embedded|hardware|pcb\b|fpga|power electronics|leistungselektronik|elektrotechniek|semiconductor|halbleiter|chip"),
    ("civil", "ingenieria", "Ingeniería civil y construcción", r"civil|bauingenieur|bauwesen|bauleit|baustell|bauprojekt|hochbau|tiefbau|construction|génie civil|construcción|edilizia|bouwkunde|structural|tragwerk|statik|geotechn|bim\b"),
    ("industrial", "ingenieria", "Ingeniería industrial y producción", r"industrial engineer|wirtschaftsingenieur|ingeniería industrial|génie industriel|production|produktion|producción|manufactur|fertigung|lean\b|quality|qualität|qualité|calidad|qualità|kwaliteit|process engineer|prozess|operations engineer|six sigma"),
    ("quimica-ing", "ingenieria", "Ingeniería química y de procesos", r"chemical engineer|verfahrenstechn|chemieingenieur|génie chimique|ingeniería química|ingegneria chimica|process technolog|procestechnolog"),
    ("mecatronica", "ingenieria", "Mecatrónica y automatización", r"mechatron|mecatr|automation|automatisierung|automatización|automazione|robot|regelungstechn|control engineer|plc\b|sps\b"),
    ("biomedica", "ingenieria", "Ingeniería biomédica", r"biomedical|medizintechn|medical device|medical technolog|biomédic|biomedic|medtech"),
    ("energia", "ingenieria", "Energía y renovables", r"energy|energie|énergie|energía|energia|renewable|erneuerbar|solar|wind|photovolta|pv\b|battery|batterie|hydrogen|wasserstoff|grid\b|netzbetrieb"),
    ("automotriz", "ingenieria", "Ingeniería automotriz", r"automotive|fahrzeug|vehicle|automobil|automobile|ev\b|powertrain|antrieb|e-mobility|chassis|kfz"),
    ("telecom", "ingenieria", "Telecomunicaciones", r"telecom|telekommunik|nachrichtentechn|rf\b|5g\b|wireless|antenna|antenne"),

    # ---- Arquitectura y Diseño
    ("arquitectura", "arquitectura", "Arquitectura", r"architekt|arquitect|architett|architecte|architect(?! ?ure)|archite(?!ct)|bauzeichn|architectuur"),
    ("urbanismo", "arquitectura", "Urbanismo y paisajismo", r"urban|städtebau|stadtplan|urbanis|raumplan|ruimtelijke|landscape|landschaftsarchitekt|paisaj"),
    ("diseno-grafico", "arquitectura", "Diseño gráfico", r"graphic|grafik|graphique|gráfic|grafic|visual design|illustrat|mediengestalt|art direct"),
    ("ux-ui", "arquitectura", "Diseño UX/UI", r"ux\b|ui\b|user experience|user interface|interaction design|product design|webdesign|web design|figma"),
    ("diseno-industrial", "arquitectura", "Diseño industrial y de producto", r"industrial design|industriedesign|produktdesign|design industriel|diseño industrial|design del prodotto"),
    ("moda-interiores", "arquitectura", "Diseño de moda e interiores", r"fashion|mode\b|moda\b|textil|interior|innenarchitekt|intérieur|visual merchand"),

    # ---- Ciencias Exactas y Naturales
    ("biologia", "ciencias", "Biología y biotecnología", r"biolog|biotech|molecular|molekular|microbiol|mikrobiol|genetic|genet|genom|cell\b|zellbiolog|life science|biochem|immunolog|neurosc|laborat|lab\b"),
    ("quimica", "ciencias", "Química", r"chemi|chemie|chimi|químic|chimic|chemistry|analytical|analytik"),
    ("fisica", "ciencias", "Física", r"physic|physik|physique|físic|fisic|optic|optik|photon|quantum|quanten|laser"),
    ("matematica", "ciencias", "Matemática y estadística", r"mathemat|matemát|matemat|statist|estadíst|statistik|quantitative|modelling|modeling"),
    ("tierra", "ciencias", "Geología y ciencias de la Tierra", r"geolog|geophys|geograph|geoinform|gis\b|hydrolog|meteorolog|ocean|climatolog"),

    # ---- Medicina y Salud
    ("medicina", "salud", "Medicina", r"medicine|medizin|médecin|medicina|physician|doctor|arzt|ärzt|radiolog|psychiatr|chirurg|surg|clinical research|klinische|lis\b"),
    ("enfermeria", "salud", "Enfermería", r"nurs|pflege|infirmi|enfermer|infermier|verpleeg|pielęgniar|krankenpfleg|gesundheits- und kranken"),
    ("farmacia", "salud", "Farmacia", r"pharma|apothek|apotheek|farmac|pharmac|drug|regulatory affairs"),
    ("kinesiologia", "salud", "Kinesiología, fisioterapia y terapias", r"physiother|physiotherap|fisioter|kinesi|ergotherap|occupational therap|terapevt|logopäd|logoped|speech therap|therapeut"),
    ("odontologia", "salud", "Odontología", r"dental|zahn|dentaire|odont|dentist|tandarts"),
    ("nutricion", "salud", "Nutrición", r"nutrition|ernährung|nutrición|nutrizion|dietet|diät|diëtist"),

    # ---- Educación
    ("docencia", "educacion", "Docencia", r"teach|lehrer|lehrkraft|enseignant|docente|profesor|professeur|insegnante|leraar|učitelj|nauczyciel|tutor|nachhilfe"),
    ("inicial", "educacion", "Educación inicial", r"kindergarten|kita\b|erzieher|preschool|early childhood|crèche|guarder|infantil|kinderopvang|pedagogisch medewerker|kinderbetreuung"),
    ("pedagogia", "educacion", "Pedagogía y diseño educativo", r"pädagog|pedagog|instructional design|e-?learning|edtech|curriculum|didakt|bildungs"),

    # ---- Economía, Finanzas y Contabilidad
    ("contabilidad", "economia", "Contabilidad, auditoría e impuestos", r"accounting|accountan|buchhalt|comptab|contab|audit|wirtschaftsprüf|boekhoud|accountancy|steuer|tax\b|taxation|fiscal|transfer pricing|bilanz"),
    ("finanzas", "economia", "Finanzas corporativas e inversiones", r"financ|finanz|treasury|corporate finance|controlling|controller|fp&a|m&a\b|investment|invest|private equity|venture|asset management|equity research|valuation"),
    ("banca-seguros", "economia", "Banca y seguros", r"bank|banking|insurance|versicher|assurance|seguros|assicura|bankieren|verzeker|credit|kredit|lending"),
    ("economia", "economia", "Economía", r"econom|ökonom|volkswirt|économi|economía|economia|economist"),
    ("riesgo", "economia", "Riesgo y actuaría", r"actuar|aktuar|risk|risiko|risque|riesgo|rischio"),

    # ---- Administración y RR. HH.
    ("rrhh", "administracion", "Recursos humanos", r"hr\b|human resources|personal|recruit|talent|people|recursos humanos|ressources humaines|risorse umane|personeelszaken|employer branding"),
    ("logistica", "administracion", "Logística, compras y supply chain", r"logistic|logistik|logistique|logístic|logistic|supply chain|lager|versand|warehouse|magazijn|einkauf|procurement|purchasing|achat|compras|acquisti|inkoop|beschaffung"),
    ("consultoria", "administracion", "Consultoría y estrategia", r"consult|berat|conseil|strategy|strateg|founder'?s associate|business analyst|corporate development"),
    ("proyectos", "administracion", "Gestión de proyectos y operaciones", r"project manag|projektmanag|projektassist|operations|operativ|pmo\b|office|büro|assistant|assistenz|administra|sachbearbeit"),
    ("adm-empresas", "administracion", "Administración de empresas", r"business admin|betriebswirt|bwl\b|bedrijfskunde|kaufm|management\b|general management|gestion|empresas"),

    # ---- Marketing, Ventas y Comunicación
    ("mkt-digital", "marketing", "Marketing digital", r"digital marketing|online marketing|online-marketing|seo\b|sea\b|sem\b|performance marketing|social media|e-?commerce|growth|crm marketing|google ads|paid"),
    ("marketing", "marketing", "Marketing y marca", r"marketing|brand|marke\b|markenf|product marketing|produktmarketing|market research|marktforschung"),
    ("ventas", "marketing", "Ventas y desarrollo comercial", r"sales|vertrieb|ventes|ventas|vendite|verkoop|verkauf|verkäuf|business develop|account manag|key account|customer success|commercial"),
    ("comunicacion", "marketing", "Comunicación y relaciones públicas", r"communica|kommunikat|komunika|comunicac|comunicaz|public relations|pr\b|presse|press|relations presse|corporate communic|öffentlichkeitsarbeit"),

    # ---- Derecho
    ("abogacia", "derecho", "Abogacía y estudios jurídicos", r"lawyer|anwalt|rechtsanw|advoca|avocat|avvocat|abogad|law firm|kanzlei|paralegal|notar|jurist|legal"),
    ("compliance", "derecho", "Compliance y regulatorio", r"compliance|regulatory|regulator|datenschutz|data protection|gdpr|dsgvo|rgpd|privacy|aml\b|anti-money"),
    ("corporativo", "derecho", "Derecho corporativo y contratos", r"corporate law|gesellschaftsrecht|contract|vertrag|commercial law|wirtschaftsrecht|derecho mercantil"),
    ("internacional", "derecho", "Derecho internacional y europeo", r"international law|eu law|european law|völkerrecht|europarecht|droit international|droit européen|derecho internacional"),
    ("propiedad-int", "derecho", "Propiedad intelectual", r"patent|intellectual property|ip\b|trademark|markenrecht|propiedad intelectual|propriété intellectuelle"),

    # ---- Psicología y Ciencias Sociales
    ("psicologia", "sociales", "Psicología", r"psycholog|psicolog|psychotherap|psycholoog"),
    ("trabajo-social", "sociales", "Trabajo social", r"social work|sozialarbeit|sozialpädagog|soziale arbeit|trabajo social|travail social|maatschappelijk|lavoro sociale|socialni"),
    ("ciencia-politica", "sociales", "Ciencia política y relaciones internacionales", r"political|politik|polític|politic|international relations|internationale bezieh|relaciones internacionales|relations internationales|diplomat|public affairs|policy|government|embassy|botschaft|eu affairs"),
    ("sociologia", "sociales", "Sociología y antropología", r"sociolog|soziolog|anthropolog|ethnolog|social research|sozialforschung"),
    ("ong", "sociales", "ONG, cooperación y voluntariado", r"ngo\b|ong\b|humanitarian|humanitär|development cooperation|entwicklungszusammenarbeit|nonprofit|non-profit|ehrenamt|volunteer|freiwillig|fsj\b|bfd\b|bundesfreiwilligen"),

    # ---- Periodismo, Letras e Idiomas
    ("periodismo", "letras", "Periodismo", r"journalis|periodis|redakt|reporter|newsroom|rédact|redazion|journalist|volontariat"),
    ("traduccion", "letras", "Traducción e interpretación", r"translat|übersetz|traduc|tradutt|vertaal|interpret|dolmetsch|locali[sz]ation|lokalisier"),
    ("edicion", "letras", "Edición, escritura y contenidos", r"editor|lektor|publishing|verlag|édition|editorial|literat|copywrit|writer|texter|content|redactor"),
    ("biblioteca", "letras", "Bibliotecología y archivística", r"librar|bibliot|archiv"),

    # ---- Artes y Producción Audiovisual
    ("audiovisual", "artes", "Cine y producción audiovisual", r"film|video|audiovis|cine|kamera|camera|post-?production|postprodu|motion|filmmaker|broadcast|fernseh|tv\b"),
    ("fotografia", "artes", "Fotografía", r"photo|fotograf"),
    ("musica", "artes", "Música y sonido", r"music|músic|musik|musique|musica|sound|audio|tontechn|schlagzeug"),
    ("escenicas", "artes", "Artes escénicas", r"theat|theater|teatro|théâtre|dance|tanz|bühne|danza|opera|oper\b"),
    ("gestion-cultural", "artes", "Museos y gestión cultural", r"museum|museo|musée|kultur|cultur|gallery|galerie|exhibition|ausstellung|kunst|art\b|arts\b|heritage"),
    ("animacion", "artes", "Animación y 3D", r"anima|3d\b|vfx|game art|unreal|blender"),

    # ---- Turismo, Hotelería y Gastronomía
    ("hoteleria", "turismo", "Hotelería", r"hotel|hospitality|front desk|front office|reception|rezeption|recepcion|réception|receptie|guest|housekeeping|concierge"),
    ("gastronomia", "turismo", "Gastronomía", r"chef|cook|koch|köchin|kitchen|küche|cocina|cuisine|cucina|keuken|gastronom|restaurant|pastry|patiss|pâtiss|barista|food & beverage|f&b|bäcker|kok\b|kip"),
    ("turismo", "turismo", "Turismo y viajes", r"touris|tourism|travel|reise|voyage|viaje|viaggi|tour\b|tour operator|reisebüro"),
    ("eventos", "turismo", "Eventos", r"event|veranstalt|événement|evento|congress|kongress|messe|conference"),

    # ---- Agronomía, Veterinaria y Ambiente
    ("agronomia", "agro", "Agronomía", r"agri|agro|landwirt|farm|crop|horticult|garten|gärtner|tuinbouw|viticult|weinbau|herder"),
    ("veterinaria", "agro", "Veterinaria", r"veterin|tierarzt|tiermedizin|tiere\b|animal|dierenarts|tierpfleg|dierverzorg"),
    ("ambiente", "agro", "Ambiente y sostenibilidad", r"environment|umwelt|environnement|ambient|sustainab|nachhaltig|durabilit|duurzaam|sostenib|climate|klima|esg\b|circular|kreislauf|carbon|co2"),
    ("alimentos", "agro", "Ciencia y tecnología de alimentos", r"food scien|food tech|lebensmittel|aliment|food safety|levensmiddel"),
    ("forestal", "agro", "Ingeniería forestal", r"forest|forst|forêt|forestal|bosbouw"),
]

LABELS = {k: {"area": a, "label": l} for k, a, l, _ in SPECIALTIES}
_RE = [(k, a, re.compile(r"(?<![\w])(?:" + p + r")", re.I)) for k, a, _, p in SPECIALTIES]


def find(text):
    """[(clave, área, posición, cantidad)] de las especialidades presentes en el texto."""
    out = []
    for k, a, r in _RE:
        ms = list(r.finditer(text or ""))
        if ms:
            out.append((k, a, ms[0].start(), len(ms)))
    return out
