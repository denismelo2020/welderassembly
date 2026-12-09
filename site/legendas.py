# Legendas das fotos de "Trabalhos realizados" (texto alternativo, nas 4 línguas).
# Cada foto de fotos/ aponta para um tipo. Foto nova sem linha aqui usa "outro".
# Para mudar a legenda de uma foto, troca o tipo; para criar um tipo, junta-o a TIPOS.

TIPOS = {
    "trelica": {"pt": "Treliça metálica soldada", "es": "Cercha metálica soldada",
                "en": "Welded steel truss", "fr": "Treillis métallique soudé"},
    "viga":    {"pt": "Viga metálica com chapas de ligação", "es": "Viga metálica con placas de unión",
                "en": "Steel beam with connection plates", "fr": "Poutre métallique avec platines d'assemblage"},
    "no":      {"pt": "Nó de ligação soldado", "es": "Nudo de unión soldado",
                "en": "Welded connection node", "fr": "Nœud d'assemblage soudé"},
    "pecas":   {"pt": "Peças e suportes soldados", "es": "Piezas y soportes soldados",
                "en": "Welded parts and brackets", "fr": "Pièces et supports soudés"},
    "conjunto": {"pt": "Conjunto soldado de grande dimensão", "es": "Conjunto soldado de gran tamaño",
                 "en": "Large welded assembly", "fr": "Grand ensemble soudé"},
    "estrutura": {"pt": "Estrutura metálica em fabrico", "es": "Estructura metálica en fabricación",
                  "en": "Steel structure under fabrication", "fr": "Structure métallique en fabrication"},
    "chapa":   {"pt": "Caixa em chapa de aço soldada", "es": "Cajón de chapa de acero soldada",
                "en": "Welded steel sheet housing", "fr": "Caisson en tôle d'acier soudée"},
    "outro":   {"pt": "Trabalho de metalomecânica", "es": "Trabajo de metalmecánica",
                "en": "Steel fabrication work", "fr": "Travail de métallerie"},
}

FOTOS = {
    "001": "viga", "003": "pecas", "014": "chapa", "015": "chapa", "020": "no", "021": "no",
    "027": "trelica", "028": "trelica", "030": "estrutura", "032": "trelica", "034": "no", "037": "trelica",
    "041": "no", "044": "viga", "047": "viga", "049": "estrutura", "056": "trelica", "057": "pecas",
    "062": "viga", "065": "estrutura", "069": "trelica", "074": "conjunto", "085": "conjunto", "087": "conjunto",
    "090": "conjunto", "098": "pecas", "110": "pecas", "116": "viga", "118": "estrutura", "123": "viga",
    "126": "trelica", "134": "trelica", "148": "no", "156": "no", "169": "no", "170": "no",
    "176": "trelica", "179": "no", "181": "viga", "212": "viga", "241": "pecas", "243": "pecas",
    "257": "no", "260": "no", "265": "pecas", "289": "no", "291": "no", "300": "no",
    "313": "pecas", "452": "estrutura", "461": "trelica", "464": "trelica", "478": "estrutura", "483": "pecas",
    "500": "pecas", "514": "trelica", "530": "trelica", "549": "no", "578": "chapa", "583": "chapa",
    "587": "pecas", "591": "chapa", "594": "chapa", "601": "chapa", "603": "chapa", "608": "chapa",
    "614": "chapa",
}


def legenda(nome, lang):
    """nome = ficheiro em fotos/ (ex.: 027.jpg)."""
    stem = nome.rsplit(".", 1)[0]
    return TIPOS.get(FOTOS.get(stem, "outro"), TIPOS["outro"])[lang]
