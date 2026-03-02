import csv


def read_csv(filepath: str, num_columns: int) -> list[dict]:
    """
    Lee un CSV y devuelve una lista de diccionarios, uno por fila.

    Parámetros:
        filepath    -- ruta al archivo CSV
        num_columns -- número de columnas esperadas (para validar cada fila)

    Devuelve:
        Lista de dicts con las cabeceras del CSV como claves.
        Las filas con número de columnas incorrecto se omiten con un aviso.

    Ejemplo con sustantivos.csv (2 columnas: aleman, espanol):
        [{"aleman": "das Haus", "espanol": "la casa"}, ...]

    Ejemplo con verbos.csv (3 columnas: infinitivo, preterito, participio):
        [{"infinitivo": "gehen", "preterito": "ging", "participio": "gegangen"}, ...]
    """
    entries = []

    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        if len(reader.fieldnames) != num_columns:
            raise ValueError(
                f"El CSV tiene {len(reader.fieldnames)} columnas "
                f"pero se esperaban {num_columns}: {reader.fieldnames}"
            )

        for i, row in enumerate(reader, start=2):  # start=2 porque fila 1 es cabecera
            values = list(row.values())
            if len(values) != num_columns:
                print(f"[Aviso] Fila {i} omitida: se esperaban {num_columns} columnas, tiene {len(values)}")
                continue
            entries.append(dict(row))

    return entries


ARTICULOS = {"der", "die", "das", "el", "la", "los", "las", "un", "una", "ein", "eine", "einen", "einem", "einer", "eines"}

ARTICULO_NOMINATIVO = {"m": "der", "f": "die", "n": "das"}
ARTICULO_ACUSATIVO = {"m": "den", "f": "die", "n": "das"}
ARTICULO_DATIVO = {"m": "dem", "f": "der", "n": "dem"}


def articulo_nominativo(genero: str) -> str:
    """Devuelve el artículo nominativo a partir del género (m/f/n).
    Ejemplo: 'm' → 'der', 'f' → 'die', 'n' → 'das'
    """
    articulo = ARTICULO_NOMINATIVO.get(genero.lower())
    if articulo is None:
        raise ValueError(f"Género desconocido: '{genero}'. Usa m, f o n.")
    return articulo


def quitar_articulo(texto: str) -> str:
    """Elimina el artículo inicial de una palabra si lo tiene.
    Funciona tanto para alemán (der/die/das) como para español (el/la/los/las).
    Ejemplo: 'das Haus' → 'Haus',  'la casa' → 'casa'
    """
    partes = texto.strip().split(" ", 1)
    if len(partes) == 2 and partes[0].lower() in ARTICULOS:
        return partes[1]
    return texto


def normalizar(texto: str) -> str:
    """Normalización básica para comparar respuestas (minúsculas, sin espacios extra).
    Acepta 'ss' como equivalente a 'ß' para teclados sin esa grafía."""
    return texto.strip().lower().replace("ß", "ss")