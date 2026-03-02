import random
from utils import normalizar, quitar_articulo


def _preparar_texto(texto: str, sin_articulo: bool) -> str:
    return quitar_articulo(texto) if sin_articulo else texto


def _ronda(cola: list[dict], clave_pregunta: str, clave_respuesta: str,
           idioma_pregunta: str, idioma_respuesta: str,
           fallos_acumulados: dict, es_repesca: bool,
           sin_articulo: bool) -> tuple[list[dict], bool, int]:
    """
    Ejecuta una ronda sobre la cola dada.

    Devuelve:
        (palabras_falladas, salir, aciertos)
        - palabras_falladas: entradas que hay que repasar
        - salir: True si el usuario escribió 'salir'
        - aciertos: número de respuestas correctas en esta ronda
    """
    titulo = "── Repesca ──" if es_repesca else f"── Quiz: {idioma_pregunta} → {idioma_respuesta} ──"
    print(f"\n{titulo}")
    print("(escribe 'salir' para terminar, 'pasar' para saltar)\n")

    falladas = []
    aciertos = 0

    for entrada in cola:
        pregunta = _preparar_texto(entrada[clave_pregunta], sin_articulo)
        respuesta_correcta = _preparar_texto(entrada[clave_respuesta], sin_articulo)

        respuesta_usuario = input(f"{idioma_pregunta}: {pregunta}  →  {idioma_respuesta}: ").strip()

        if respuesta_usuario.lower() == "salir":
            return falladas, True, aciertos

        # En modo fácil también aceptamos la respuesta sin artículo aunque el usuario lo ponga
        respuesta_normalizada = normalizar(quitar_articulo(respuesta_usuario) if sin_articulo else respuesta_usuario)

        if respuesta_usuario.lower() == "pasar" or respuesta_normalizada != normalizar(respuesta_correcta):
            if respuesta_usuario.lower() == "pasar":
                print(f"  ↳ La respuesta era: {respuesta_correcta}\n")
            else:
                print(f"  ✗ Incorrecto. La respuesta era: {respuesta_correcta}\n")
            falladas.append(entrada)
            fallos_acumulados[entrada[clave_pregunta]] = fallos_acumulados.get(entrada[clave_pregunta], 0) + 1
        else:
            print("  ✓ ¡Correcto!\n")
            aciertos += 1

    return falladas, False, aciertos


def quiz_plural(palabras: list[dict], dificultad: str):
    """
    Quiz de plurales: siempre muestra el singular y hay que escribir el plural.

    Parámetros:
        palabras   -- lista de dicts con claves 'aleman', 'espanol' y 'plural'
        dificultad -- 'facil'   → sin artículos (se ignora si el usuario los escribe)
                      'dificil' → con artículos obligatorios

    Comandos durante el quiz:
        'pasar'  → salta la palabra (vuelve a la cola de repesca)
        'salir'  → termina la sesión antes de acabar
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
            pregunta = _preparar_texto(entrada["aleman"], sin_articulo)
            respuesta_correcta = _preparar_texto(entrada["plural"], sin_articulo)
            traduccion = entrada["espanol"]

            if es_repesca:
                print("  [Repesca]")

            respuesta_usuario = input(f"Singular: {pregunta}  →  Plural: ").strip()

            if respuesta_usuario.lower() == "salir":
                cola = []
                break

            respuesta_normalizada = normalizar(quitar_articulo(respuesta_usuario) if sin_articulo else respuesta_usuario)

            if respuesta_usuario.lower() == "pasar" or respuesta_normalizada != normalizar(respuesta_correcta):
                if respuesta_usuario.lower() == "pasar":
                    print(f"  ↳ La respuesta era: {respuesta_correcta}  ({traduccion})\n")
                else:
                    print(f"  ✗ Incorrecto. La respuesta era: {respuesta_correcta}  ({traduccion})\n")
                siguiente_ronda.append(entrada)
                fallos_acumulados[entrada["aleman"]] = fallos_acumulados.get(entrada["aleman"], 0) + 1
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


def quiz_traduccion(palabras: list[dict], modo: str, dificultad: str):
    """
    Quiz de traducción de vocabulario con repesca y resumen final.

    Parámetros:
        palabras    -- lista de dicts cargada con read_csv, debe tener claves 'aleman' y 'espanol'
        modo        -- 'aleman'  → se muestra en español, se responde en alemán
                       'espanol' → se muestra en alemán, se responde en español
        dificultad  -- 'facil'   → sin artículos (se ignora si el usuario los escribe)
                       'dificil' → con artículos obligatorios

    Comandos durante el quiz:
        'pasar'  → salta la palabra (vuelve a la cola de repesca)
        'salir'  → termina la sesión antes de acabar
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