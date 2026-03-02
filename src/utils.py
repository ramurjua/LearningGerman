import csv


def read_csv(filepath: str, num_columns: int) -> list[dict]:
    entries = []
    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if len(reader.fieldnames) != num_columns:
            raise ValueError(
                f"El CSV tiene {len(reader.fieldnames)} columnas "
                f"pero se esperaban {num_columns}: {reader.fieldnames}"
            )
        for i, row in enumerate(reader, start=2):
            values = list(row.values())
            if len(values) != num_columns:
                print(f"[Aviso] Fila {i} omitida: se esperaban {num_columns} columnas, tiene {len(values)}")
                continue
            entries.append(dict(row))
    return entries


ARTICULOS = {"der", "die", "das", "el", "la", "los", "las", "un", "una",
             "ein", "eine", "einen", "einem", "einer", "eines"}
ARTICULO_NOMINATIVO = {"m": "der", "f": "die", "n": "das"}


def articulo_nominativo(genero: str) -> str:
    articulo = ARTICULO_NOMINATIVO.get(genero.lower())
    if articulo is None:
        raise ValueError(f"Genero desconocido: '{genero}'. Usa m, f o n.")
    return articulo


def quitar_articulo(texto: str) -> str:
    partes = texto.strip().split(" ", 1)
    if len(partes) == 2 and partes[0].lower() in ARTICULOS:
        return partes[1]
    return texto


def normalizar(texto: str) -> str:
    return texto.strip().lower().replace("ss", "ss").replace("sz", "ss")


# Conjugacion en presente

PRONOMBRES = ["ich", "du", "er/sie/es", "wir", "ihr", "sie/Sie"]


def _raiz(infinitivo: str) -> str:
    if infinitivo.endswith("en"):
        return infinitivo[:-2]
    if infinitivo.endswith("n"):
        return infinitivo[:-1]
    return infinitivo


def conjugar_presente(infinitivo: str, tercera_persona: str = None) -> dict[str, str]:
    r = _raiz(infinitivo)
    raiz_dental    = r.endswith("t") or r.endswith("d")
    raiz_sibilante = r.endswith(("s", "ss", "z", "x"))
    raiz_ln_rn     = r.endswith("ln") or r.endswith("rn")

    ich = (r[:-1] + "e") if raiz_ln_rn else (r + "e")

    if raiz_dental:
        du = r + "est"
    elif raiz_sibilante:
        du = r + "t"
    else:
        du = r + "st"

    if tercera_persona:
        er = tercera_persona
    elif raiz_dental:
        er = r + "et"
    else:
        er = r + "t"

    wir = infinitivo
    ihr = (r + "et") if raiz_dental else (r + "t")

    return {
        "ich":       ich,
        "du":        du,
        "er/sie/es": er,
        "wir":       wir,
        "ihr":       ihr,
        "sie/Sie":   wir,
    }