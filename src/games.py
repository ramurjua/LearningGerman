CATEGORIAS: dict[str, dict] = {
    "1": {
        "nombre": "Sustantivos",
        "clave": "sustantivos",
        "csv": "data/sustantivos.csv",
        "columnas": 4,
        "juegos": [
            {"id": "traduccion_es_de", "nombre": "Traduccion     (ES -> DE)", "funcion": "quiz_traduccion", "kwargs": {"modo": "aleman"}},
            {"id": "traduccion_de_es", "nombre": "Traduccion     (DE -> ES)", "funcion": "quiz_traduccion", "kwargs": {"modo": "espanol"}},
            {"id": "articulos",        "nombre": "Articulos      (palabra -> der/die/das)", "funcion": "quiz_articulos", "kwargs": {}},
            {"id": "plurales",         "nombre": "Plurales       (singular -> plural)", "funcion": "quiz_plural", "kwargs": {}},
        ],
    },
    "2": {
        "nombre": "Adjetivos",
        "clave": "adjetivos",
        "csv": "data/adjetivos.csv",
        "columnas": 2,
        "juegos": [
            {"id": "traduccion_es_de", "nombre": "Traduccion  (ES -> DE)", "funcion": "quiz_traduccion", "kwargs": {"modo": "aleman"}},
            {"id": "traduccion_de_es", "nombre": "Traduccion  (DE -> ES)", "funcion": "quiz_traduccion", "kwargs": {"modo": "espanol"}},
        ],
    },
    "3": {
        "nombre": "Verbos",
        "clave": "verbos",
        "csv": "data/verbos.csv",
        "columnas": 4,
        "juegos": [
            {"id": "traduccion_es_de",         "nombre": "Traduccion          (ES -> DE)",              "funcion": "quiz_traduccion",          "kwargs": {"modo": "aleman"}},
            {"id": "traduccion_de_es",         "nombre": "Traduccion          (DE -> ES)",              "funcion": "quiz_traduccion",          "kwargs": {"modo": "espanol"}},
            {"id": "tercera_persona",          "nombre": "Irregulares         (infinitivo -> er/sie/es)","funcion": "quiz_tercera_persona",     "kwargs": {}},
            {"id": "conjugacion_regulares",    "nombre": "Conjugacion regular (cualquier persona)",     "funcion": "quiz_conjugacion_regulares","kwargs": {}},
            {"id": "conjugacion_mixto",        "nombre": "Conjugacion mixta   (regular + irregular)",   "funcion": "quiz_conjugacion_mixto",    "kwargs": {}},
        ],
    },
}