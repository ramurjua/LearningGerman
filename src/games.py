# ── Definición declarativa de juegos ──────────────────────────────────────────
#
# Cada categoría declara una lista de juegos disponibles.
# Cada juego tiene:
#   - id        : identificador único (usado en progress.json)
#   - nombre    : nombre visible al usuario
#   - funcion   : nombre de la función en logic.py a llamar
#   - kwargs    : argumentos fijos que se pasan a la función
#
# Para añadir un nuevo juego basta con:
#   1. Implementar la función en logic.py  (firma: f(palabras, **kwargs) -> bool)
#   2. Añadir una entrada aquí
# ──────────────────────────────────────────────────────────────────────────────

CATEGORIAS: dict[str, dict] = {
    "1": {
        "nombre": "Sustantivos",
        "clave": "sustantivos",
        "csv": "data/sustantivos.csv",
        "columnas": 4,
        "juegos": [
            {
                "id": "traduccion_es_de",
                "nombre": "Traducción  (ES → DE)",
                "funcion": "quiz_traduccion",
                "kwargs": {"modo": "aleman"},
            },
            {
                "id": "traduccion_de_es",
                "nombre": "Traducción  (DE → ES)",
                "funcion": "quiz_traduccion",
                "kwargs": {"modo": "espanol"},
            },
            {
                "id": "articulos",
                "nombre": "Artículos   (palabra → der/die/das)",
                "funcion": "quiz_articulos",
                "kwargs": {},
            },
            {
                "id": "plurales",
                "nombre": "Plurales    (singular → plural)",
                "funcion": "quiz_plural",
                "kwargs": {},
            },
        ],
    },
    "2": {
        "nombre": "Adjetivos",
        "clave": "adjetivos",
        "csv": "data/adjetivos.csv",
        "columnas": 2,
        "juegos": [
            {
                "id": "traduccion_es_de",
                "nombre": "Traducción  (ES → DE)",
                "funcion": "quiz_traduccion",
                "kwargs": {"modo": "aleman"},
            },
            {
                "id": "traduccion_de_es",
                "nombre": "Traducción  (DE → ES)",
                "funcion": "quiz_traduccion",
                "kwargs": {"modo": "espanol"},
            },
        ],
    },
    "3": {
        "nombre": "Verbos",
        "clave": "verbos",
        "csv": "data/verbos.csv",
        "columnas": 4,
        "juegos": [
            {
                "id": "traduccion_es_de",
                "nombre": "Traducción  (ES → DE)",
                "funcion": "quiz_traduccion",
                "kwargs": {"modo": "aleman"},
            },
            {
                "id": "traduccion_de_es",
                "nombre": "Traducción  (DE → ES)",
                "funcion": "quiz_traduccion",
                "kwargs": {"modo": "espanol"},
            },
            {
                "id": "tercera_persona",
                "nombre": "Irregulares    (3a persona -> infinitivo)",
                "funcion": "quiz_tercera_persona",
                "kwargs": {},
            },
        ],
    },
}