import random
from utils import normalizar, quitar_articulo, articulo_nominativo


# ── Helpers ────────────────────────────────────────────────────────────────────

def _con_articulo_singular(entrada: dict) -> str:
    """Devuelve 'der/die/das + palabra' usando el campo 'genero', si existe.
    Si la entrada no tiene 'genero' (adjetivos, verbos), devuelve el campo 'aleman'.
    """
    if "genero" in entrada:
        return f"{articulo_nominativo(entrada['genero'])} {entrada['palabra']}"
    return entrada.get("aleman", "")


def _con_articulo_plural(entrada: dict) -> str:
    """Devuelve 'die + plural'. El plural siempre lleva 'die'."""
    return f"die {entrada['plural']}"


def _preparar_pregunta(entrada: dict, clave: str, sin_articulo: bool) -> str:
    """Construye el texto de pregunta o respuesta según la clave y la dificultad."""
    if clave == "aleman":
        texto = _con_articulo_singular(entrada)
        return quitar_articulo(texto) if sin_articulo else texto
    if clave == "plural":
        texto = _con_articulo_plural(entrada)
        return quitar_articulo(texto) if sin_articulo else texto
    # espanol u otras claves: devolver tal cual
    return entrada[clave]


def _normalizar_respuesta(respuesta: str, sin_articulo: bool) -> str:
    return normalizar(quitar_articulo(respuesta) if sin_articulo else respuesta)


# ── Ronda genérica (traducción) ────────────────────────────────────────────────

def _ronda(cola: list[dict], clave_pregunta: str, clave_respuesta: str,
           idioma_pregunta: str, idioma_respuesta: str,
           fallos_acumulados: dict, es_repesca: bool,
           sin_articulo: bool) -> tuple[list[dict], bool, int]:
    """
    Ejecuta una ronda de traducción sobre la cola dada.

    Devuelve:
        (palabras_falladas, salir, aciertos)
    """
    titulo = "── Repesca ──" if es_repesca else f"── Quiz: {idioma_pregunta} → {idioma_respuesta} ──"
    print(f"\n{titulo}")
    print("(escribe 'salir' para terminar, 'pasar' para saltar)\n")

    falladas = []
    aciertos = 0

    for entrada in cola:
        pregunta = _preparar_pregunta(entrada, clave_pregunta, sin_articulo)
        respuesta_correcta = _preparar_pregunta(entrada, clave_respuesta, sin_articulo)

        respuesta_usuario = input(f"{idioma_pregunta}: {pregunta}  →  {idioma_respuesta}: ").strip()

        if respuesta_usuario.lower() == "salir":
            return falladas, True, aciertos

        if respuesta_usuario.lower() == "pasar" or \
                _normalizar_respuesta(respuesta_usuario, sin_articulo) != normalizar(respuesta_correcta):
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


# ── Quiz de plurales ───────────────────────────────────────────────────────────

def quiz_plural(palabras: list[dict], dificultad: str):
    """
    Quiz de plurales: muestra el singular y hay que escribir el plural.

    Parámetros:
        palabras   -- lista de dicts con claves 'palabra', 'genero', 'espanol', 'plural'
        dificultad -- 'facil'   → sin artículos
                      'dificil' → con artículos obligatorios (die + plural)
    """
    sin_articulo = dificultad == "facil"
    cola = palabras.copy()
    random.shuffle(cola)
    fallos_acumulados: dict[str, int] = {}
    aciertos = 0
    es_repesca = False

    print("\n── Quiz: Plurales ──")
    print("(escribe 'salir' para terminar, 'pasar' para saltar)\n")

    while cola:
        siguiente_ronda = []

        for entrada in cola:
            singular = _preparar_pregunta(entrada, "aleman", sin_articulo)
            plural_correcto = _preparar_pregunta(entrada, "plural", sin_articulo)
            traduccion = entrada["espanol"]

            if es_repesca:
                print("  [Repesca]")

            respuesta_usuario = input(f"Singular: {singular}  →  Plural: ").strip()

            if respuesta_usuario.lower() == "salir":
                cola = []
                break

            if respuesta_usuario.lower() == "pasar" or \
                    _normalizar_respuesta(respuesta_usuario, sin_articulo) != normalizar(plural_correcto):
                if respuesta_usuario.lower() == "pasar":
                    print(f"  ↳ La respuesta era: {plural_correcto}  ({traduccion})\n")
                else:
                    print(f"  ✗ Incorrecto. La respuesta era: {plural_correcto}  ({traduccion})\n")
                siguiente_ronda.append(entrada)
                fallos_acumulados[singular] = fallos_acumulados.get(singular, 0) + 1
            else:
                print(f"  ✓ ¡Correcto!  ({traduccion})\n")
                aciertos += 1

        if siguiente_ronda:
            print(f"  → Quedan {len(siguiente_ronda)} palabra(s) por repasar. ¡Vamos a por ellas!")
            random.shuffle(siguiente_ronda)
            es_repesca = True
        cola = siguiente_ronda

    # ── Resumen final ──────────────────────────────────────────────────────────
    print("── Resumen final ───────────────────────────")
    print(f"  Palabras perfectas (sin fallar): {aciertos}/{len(palabras)}")

    if fallos_acumulados:
        print("\n  Palabras que fallaste:")
        for singular, veces in sorted(fallos_acumulados.items(), key=lambda x: -x[1]):
            veces_str = "1 vez" if veces == 1 else f"{veces} veces"
            print(f"    · {singular}  ({veces_str})")
    else:
        print("\n  ¡Perfecto! No fallaste ninguna. 🎉")

    print("────────────────────────────────────────────\n")


# ── Quiz de traducción ─────────────────────────────────────────────────────────

def quiz_traduccion(palabras: list[dict], modo: str, dificultad: str):
    """
    Quiz de traducción con repesca y resumen final.

    Parámetros:
        palabras    -- lista de dicts. Para sustantivos: 'palabra', 'genero', 'espanol'.
                       Para adjetivos/verbos: 'aleman', 'espanol'.
        modo        -- 'aleman'  → se muestra en español, se responde en alemán
                       'espanol' → se muestra en alemán, se responde en español
        dificultad  -- 'facil'   → sin artículos
                       'dificil' → con artículos obligatorios
    """
    if modo == "aleman":
        clave_pregunta, clave_respuesta = "espanol", "aleman"
        idioma_pregunta, idioma_respuesta = "Español", "Alemán"
    else:
        clave_pregunta, clave_respuesta = "aleman", "espanol"
        idioma_pregunta, idioma_respuesta = "Alemán", "Español"

    sin_articulo = dificultad == "facil"
    cola = palabras.copy()
    random.shuffle(cola)
    fallos_acumulados: dict[str, int] = {}
    aciertos = 0
    es_repesca = False

    while cola:
        cola, salir, nuevos_aciertos = _ronda(cola, clave_pregunta, clave_respuesta,
                                              idioma_pregunta, idioma_respuesta,
                                              fallos_acumulados, es_repesca, sin_articulo)
        aciertos += nuevos_aciertos
        if salir:
            break
        if cola:
            print(f"  → Quedan {len(cola)} palabra(s) por repasar. ¡Vamos a por ellas!")
            random.shuffle(cola)
            es_repesca = True

    # ── Resumen final ──────────────────────────────────────────────────────────
    print("── Resumen final ───────────────────────────")
    print(f"  Palabras perfectas (sin fallar): {aciertos}/{len(palabras)}")

    if fallos_acumulados:
        print("\n  Palabras que fallaste:")
        for pregunta, veces in sorted(fallos_acumulados.items(), key=lambda x: -x[1]):
            veces_str = "1 vez" if veces == 1 else f"{veces} veces"
            print(f"    · {pregunta}  ({veces_str})")
    else:
        print("\n  ¡Perfecto! No fallaste ninguna. 🎉")

    print("────────────────────────────────────────────\n")