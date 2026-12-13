# -*- coding: utf-8 -*-
"""Flokkun komustaða farþegaflugs: land og hvort það er innan Schengen.
Óþekktur staður skilar None — aldrei giskað."""
import re
import unicodedata

# Schengen-ríki (29) — Búlgaría og Rúmenía fullgild frá 2025. Írland og Kýpur eru EKKI í Schengen.
SCHENGEN = {"AT", "BE", "BG", "HR", "CZ", "DK", "EE", "FI", "FR", "DE", "GR", "HU", "IS", "IT",
            "LV", "LI", "LT", "LU", "MT", "NL", "NO", "PL", "PT", "RO", "SK", "SI", "ES", "SE", "CH"}

# Grænland og Færeyjar: ekki merkt innan/utan Schengen (sérstaða undir dönsku krúnunni).
NO_MARK = {"GL", "FO"}
COUNTRY_IS = {
    "AT": "Austurríki", "BE": "Belgía", "BG": "Búlgaría", "HR": "Króatía", "CZ": "Tékkland",
    "DK": "Danmörk", "EE": "Eistland", "FI": "Finnland", "FR": "Frakkland", "DE": "Þýskaland",
    "GR": "Grikkland", "HU": "Ungverjaland", "IS": "Ísland", "IT": "Ítalía", "LV": "Lettland",
    "LT": "Litháen", "LU": "Lúxemborg", "MT": "Malta", "NL": "Holland", "NO": "Noregur",
    "PL": "Pólland", "PT": "Portúgal", "RO": "Rúmenía", "SK": "Slóvakía", "SI": "Slóvenía",
    "ES": "Spánn", "SE": "Svíþjóð", "CH": "Sviss",
    "GB": "Bretland", "IE": "Írland", "US": "Bandaríkin", "CA": "Kanada", "GL": "Grænland",
    "FO": "Færeyjar", "TR": "Tyrkland", "CY": "Kýpur", "MA": "Marokkó", "EG": "Egyptaland",
    "IL": "Ísrael", "AE": "Sameinuðu arabísku furstadæmin", "QA": "Katar", "CN": "Kína",
    "JP": "Japan", "KR": "Suður-Kórea", "IN": "Indland", "RS": "Serbía", "AL": "Albanía",
    "UA": "Úkraína", "MD": "Moldóva", "GE": "Georgía", "TN": "Túnis", "CV": "Grænhöfðaeyjar",
    "ME": "Svartfjallaland", "MK": "Norður-Makedónía", "BA": "Bosnía og Hersegóvína",
    "SA": "Sádi-Arabía", "JO": "Jórdanía", "MX": "Mexíkó", "CU": "Kúba", "DO": "Dóminíska lýðveldið",
    "TH": "Taíland", "SG": "Singapúr", "AM": "Armenía", "AZ": "Aserbaídsjan", "KZ": "Kasakstan",
}

_P = {
 "IS": "keflavik reykjavik akureyri egilsstadir isafjordur vestmannaeyjar hornafjordur husavik",
 "GB": "london manchester glasgow edinburgh bristol birmingham liverpool newcastle belfast aberdeen "
       "leeds bradford nottingham|east midlands cardiff southampton exeter bournemouth doncaster "
       "inverness stansted luton gatwick heathrow prestwick norwich humberside jersey guernsey",
 "IE": "dublin cork shannon knock",
 "US": "new york|newark boston chicago denver seattle portland orlando miami washington baltimore "
       "minneapolis nashville raleigh detroit pittsburgh philadelphia anchorage|los angeles "
       "san francisco|dallas houston atlanta cleveland|kansas city|tampa|fort lauderdale|las vegas "
       "phoenix|san diego|salt lake city|st louis|cincinnati charlotte memphis louisville bangor "
       "windsor locks|hartford providence|fairbanks honolulu indianapolis columbus milwaukee "
       "austin|new orleans|oakland sacramento",
 "CA": "toronto vancouver montreal halifax edmonton calgary ottawa winnipeg hamilton gander "
       "goose bay|st johns|st. john's|quebec moncton iqaluit",
 "GL": "nuuk kulusuk ilulissat narsarsuaq kangerlussuaq nerlerit inaat|constable point|"
       "ittoqqortoormiit sisimiut qaqortoq tasiilaq thule pituffik",
 "FO": "vagar faroe torshavn",
 "DK": "copenhagen billund aalborg aarhus esbjerg odense karup bornholm",
 "NO": "oslo bergen stavanger trondheim tromso alesund bodo kristiansand sandefjord torp "
       "haugesund longyearbyen molde evenes",
 "SE": "stockholm gothenburg goteborg malmo lulea umea vasteras skavsta",
 "FI": "helsinki turku oulu tampere rovaniemi kittila",
 "DE": "frankfurt munich berlin hamburg dusseldorf cologne stuttgart nuremberg hannover hanover "
       "leipzig bremen dresden dortmund memmingen friedrichshafen karlsruhe|baden baden|hahn "
       "munster paderborn erfurt saarbrucken rostock",
 "NL": "amsterdam eindhoven rotterdam maastricht groningen",
 "BE": "brussels liege charleroi antwerp ostend",
 "LU": "luxembourg",
 "FR": "paris lyon nice marseille toulouse bordeaux nantes strasbourg lille montpellier beauvais "
       "chambery grenoble mulhouse",
 "CH": "zurich geneva basel bern",
 "AT": "vienna salzburg innsbruck graz linz klagenfurt",
 "IT": "milan rome venice bologna naples verona turin pisa florence bergamo catania palermo "
       "genoa bari cagliari olbia trieste",
 "ES": "barcelona madrid alicante malaga tenerife gran canaria|las palmas|palma mallorca "
       "lanzarote fuerteventura valencia seville sevilla bilbao girona ibiza menorca jerez "
       "almeria murcia reus santiago de compostela|zaragoza la palma",
 "PT": "lisbon porto faro funchal madeira ponta delgada|terceira",
 "GR": "athens thessaloniki heraklion chania crete rhodes corfu kos santorini zakynthos "
       "kefalonia mykonos preveza kalamata",
 "MT": "malta",
 "PL": "warsaw gdansk katowice krakow wroclaw poznan szczecin lodz rzeszow lublin bydgoszcz",
 "CZ": "prague brno ostrava pardubice",
 "SK": "bratislava kosice",
 "HU": "budapest debrecen",
 "SI": "ljubljana",
 "HR": "zagreb split dubrovnik zadar pula rijeka",
 "EE": "tallinn",
 "LV": "riga",
 "LT": "vilnius kaunas palanga",
 "RO": "bucharest cluj timisoara iasi sibiu",
 "BG": "sofia varna burgas bourgas plovdiv",
 "TR": "istanbul antalya ankara izmir bodrum dalaman",
 "CY": "larnaca paphos",
 "MA": "marrakech marrakesh agadir casablanca tangier rabat",
 "EG": "cairo hurghada sharm el sheikh",
 "IL": "tel aviv", "AE": "dubai|abu dhabi|sharjah", "QA": "doha",
 "CN": "beijing shanghai guangzhou chengdu", "JP": "tokyo osaka", "KR": "seoul",
 "IN": "delhi mumbai", "RS": "belgrade", "AL": "tirana", "UA": "kyiv kiev lviv",
 "MD": "chisinau", "GE": "tbilisi kutaisi", "TN": "tunis monastir enfidha", "CV": "sal|boa vista|praia",
 "ME": "podgorica tivat", "MK": "skopje", "BA": "sarajevo", "SA": "jeddah riyadh", "JO": "amman",
 "MX": "cancun|mexico city", "CU": "havana varadero", "DO": "punta cana|santo domingo",
 "TH": "bangkok phuket", "SG": "singapore", "AM": "yerevan", "AZ": "baku", "KZ": "almaty astana",
}


def _norm(s):
    s = (s or "").lower().replace("ð", "d").replace("þ", "th").replace("ø", "o").replace("æ", "ae").replace("ß", "ss")
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s)).strip()


_KEYS = {}
# Fjölorða heiti eru talin upp sérstaklega; önnur heiti eru stök orð.
_MULTI = {
    "new york": "US", "los angeles": "US", "san francisco": "US", "kansas city": "US",
    "fort lauderdale": "US", "las vegas": "US", "san diego": "US", "salt lake city": "US",
    "st louis": "US", "windsor locks": "US", "new orleans": "US", "east midlands": "GB",
    "leeds bradford": "GB", "goose bay": "CA", "st johns": "CA", "st john s": "CA",
    "nerlerit inaat": "GL", "constable point": "GL", "baden baden": "DE", "gran canaria": "ES",
    "las palmas": "ES", "la palma": "ES", "santiago de compostela": "ES", "ponta delgada": "PT",
    "tel aviv": "IL", "abu dhabi": "AE", "boa vista": "CV", "mexico city": "MX",
    "punta cana": "DO", "santo domingo": "DO", "sharm el sheikh": "EG",
}
_SKIP = {"new", "york", "los", "angeles", "san", "francisco", "kansas", "city", "fort", "lauderdale",
         "las", "vegas", "diego", "salt", "lake", "st", "louis", "windsor", "locks", "orleans", "east",
         "midlands", "goose", "bay", "johns", "john", "s", "nerlerit", "inaat", "constable", "point",
         "baden", "gran", "canaria", "palmas", "la", "de", "compostela", "ponta", "delgada", "tel",
         "aviv", "abu", "dhabi", "boa", "vista", "mexico", "punta", "cana", "santo", "domingo",
         "sharm", "el", "sheikh", "santiago", "st."}
for _cc, _txt in _P.items():
    for _w in _norm(_txt.replace("|", " ")).split():
        if _w not in _SKIP:
            _KEYS[_w] = _cc
_KEYS.update(_MULTI)
# Tvíræð heiti sem þarf að leysa sérstaklega
_KEYS.pop("hamilton", None); _KEYS.pop("portland", None); _KEYS.pop("palma", None)
_KEYS.update({"hamilton": "CA", "portland": "US", "palma": "ES", "santiago de compostela": "ES",
              "leeds": "GB", "sal": "CV", "praia": "CV", "birmingham": "GB", "manchester": "GB",
              "london": "GB"})
_ORDER = sorted(_KEYS, key=len, reverse=True)


def classify(place):
    """Skilar {'cc','country','schengen': True/False} eða None ef staðurinn þekkist ekki."""
    n = " " + _norm(place) + " "
    if not n.strip():
        return None
    for k in _ORDER:
        if " " + k + " " in n:
            cc = _KEYS[k]
            return {"cc": cc, "country": COUNTRY_IS.get(cc, cc), "schengen": None if cc in NO_MARK else cc in SCHENGEN}
    return None
