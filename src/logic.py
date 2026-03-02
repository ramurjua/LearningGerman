import random
from utils import normalizar, quitar_articulo, articulo_nominativo


# ── Helpers ────────────────────────────────────────────────────────────────────

def _con_articulo_singular(entrada: dict) -> str:
    if "genero" in entrada:
        return f"{articulo_nominativo(entrada['genero'])} {entrada['palabra']}"
    return entrada.get("aleman", "")


def _con_articulo_plural(entrada: dict) -> str:
    return f"die {entrada['plural']}"


def _preparar_pregunta(entrada: dict, clave: str) -> str:
    if clave == "aleman_con_articulo":
        return _con_articulo_singular(entrada)
    if clave == "aleman_sin_articulo":
        return quitar_articulo(_con_articulo_singular(entrada))
    if clave == "plural_con_articulo":
        return _con_articulo_plural(entrada)
    if clave == "plural_sin_articulo":
        return quitar_articulo(_con_articulo_plural(entrada))
    if clave == "articulo":
        return articulo_nominativo(entrada["genero"])
    return entrada[clave]


# ── Resumen final ──────────────────────────────────────────────────────────────

def _imprimir_resumen(aciertos: int, total: int, fallos_acumulados: dict):
    print("── Resumen final ───────────────────────────")
    print(f"  Palabras perfectas (sin fallar): {aciertos}/{total}")
    if fallos_acumulados:
        print("\n  Palabras que fallaste:")
        for pregunta, veces in sorted(fallos_acumulados.items(), key=lambda x: -x[1]):
            veces_str = "1 vez" if veces == 1 else f"{veces} veces"
            print(f"    · {pregunta}  ({veces_str})")
    else:
        print("\n  ¡Perfecto! No fallaste ninguna. 🎉")
    print("────────────────────────────────────────────\n")


# ── Motor de ronda genérico ────────────────────────────────────────────────────

def _ronda(cola: list[dict], clave_pregunta: str, clave_respuesta: str,
           label_pregunta: str, label_respuesta: str,
           fallos_acumulados: dict, es_repesca: bool) -> tuple[list[dict], bool, int]:
    titulo = "── Repesca ──" if es_repesca else f"── Quiz: {label_pregunta} → {label_respuesta} ──"
    print(f"\n{titulo}")
    print("(escribe 'salir' para terminar, 'pasar' para saltar)\n")

    falladas = []
    aciertos = 0

    for entrada in cola:
        pregunta = _preparar_pregunta(entrada, clave_pregunta)
        respuesta_correcta = _preparar_pregunta(entrada, clave_respuesta)

        respuesta_usuario = input(f"{label_pregunta}: {pregunta}  →  {label_respuesta}: ").strip()

        if respuesta_usuario.lower() == "salir":
            return falladas, True, aciertos

        correcto = normalizar(respuesta_usuario.replace("ß", "ss")) == \
                   normalizar(respuesta_correcta.replace("ß", "ss"))

        if respuesta_usuario.lower() == "pasar" or not correcto:
            if respuesta_usuario.lower() == "pasar":
                print(f"  ↳ La respuesta era: {respuesta_correcta}\n")
            else:
                print(f"  ✗ Incorrecto. La respuesta era: {respuesta_correcta}\n")
            falladas.append(entrada)
            fallos_acumulados[pregunta] = fallos_acumulados.get(pregunta, 0) + 1
        else:
            print("  ✓ ¡Correcto!\n")
            aciertos += 1

    return falladas, False, aciertos


def _ejecutar_quiz(palabras: list[dict], clave_pregunta: str, clave_respuesta: str,
                   label_pregunta: str, label_respuesta: str) -> bool:
    """Motor genérico de quiz con repesca. Devuelve True si no hubo ningún fallo."""
    cola = palabras.copy()
    random.shuffle(cola)
    fallos_acumulados: dict[str, int] = {}
    aciertos = 0
    hubo_fallos = False
    es_repesca = False

    while cola:
        cola, salir, nuevos_aciertos = _ronda(
            cola, clave_pregunta, clave_respuesta,
            label_pregunta, label_respuesta,
            fallos_acumulados, es_repesca
        )
        aciertos += nuevos_aciertos
        if salir:
            _imprimir_resumen(aciertos, len(palabras), fallos_acumulados)
            return False
        if cola:
            print(f"  → Quedan {len(cola)} palabra(s) por repasar. ¡Vamos a por ellas!")
            random.shuffle(cola)
            es_repesca = True
            hubo_fallos = True

    _imprimir_resumen(aciertos, len(palabras), fallos_acumulados)
    return not hubo_fallos


# ── Quizzes públicos ───────────────────────────────────────────────────────────

def quiz_traduccion(palabras: list[dict], modo: str) -> bool:
    """
    Traducción español ↔ alemán (sin artículos).
    modo='aleman'  → se pregunta en español, se responde en alemán
    modo='espanol' → se pregunta en alemán, se responde en español
    """
    if modo == "aleman":
        clave_p, clave_r = "espanol", "aleman_sin_articulo"
        label_p, label_r = "Español", "Alemán"
    else:
        clave_p, clave_r = "aleman_sin_articulo", "espanol"
        label_p, label_r = "Alemán", "Español"

    return _ejecutar_quiz(palabras, clave_p, clave_r, label_p, label_r)


def quiz_articulos(palabras: list[dict]) -> bool:
    """
    Muestra la palabra sin artículo, el usuario escribe der/die/das.
    Solo válido para sustantivos (requiere campo 'genero').
    """
    return _ejecutar_quiz(
        palabras,
        clave_pregunta="aleman_sin_articulo",
        clave_respuesta="articulo",
        label_pregunta="Palabra",
        label_respuesta="Artículo",
    )


def quiz_plural(palabras: list[dict]) -> bool:
    """
    Muestra el singular sin artículo, el usuario escribe el plural sin artículo.
    Solo válido para sustantivos (requiere campo 'plural').
    """
    return _ejecutar_quiz(
        palabras,
        clave_pregunta="aleman_sin_articulo",
        clave_respuesta="plural_sin_articulo",
        label_pregunta="Singular",
        label_respuesta="Plural",
    )

def quiz_tercera_persona(palabras: list[dict]) -> bool:
    """
    Muestra el infinitivo, el usuario escribe la 3ª persona del singular.
    Solo usa los verbos marcados como irregulares (irregular == 'True').
    """
    irregulares = [p for p in palabras if p.get("irregular", "").strip().lower() == "true"]

    if not irregulares:
        print("  [!] No hay verbos irregulares en este nivel todavía.")
        return False

    print(f"  (Solo verbos irregulares: {len(irregulares)} de {len(palabras)})")

    return _ejecutar_quiz(
        irregulares,
        clave_pregunta="aleman",
        clave_respuesta="tercera_persona",
        label_pregunta="Infinitivo",
        label_respuesta="3ª persona",
    )
