import random
from utils import normalizar, quitar_articulo, articulo_nominativo, conjugar_presente


# Helpers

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


# Resumen final

def _imprimir_resumen(aciertos: int, total: int, fallos_acumulados: dict):
    print("-- Resumen final -------------------------------------------")
    print(f"  Palabras perfectas (sin fallar): {aciertos}/{total}")
    if fallos_acumulados:
        print("\n  Palabras que fallaste:")
        for pregunta, veces in sorted(fallos_acumulados.items(), key=lambda x: -x[1]):
            veces_str = "1 vez" if veces == 1 else f"{veces} veces"
            print(f"    . {pregunta}  ({veces_str})")
    else:
        print("\n  Perfecto! No fallaste ninguna.")
    print("------------------------------------------------------------\n")


# Motor de ronda generico

def _ronda(cola: list[dict], clave_pregunta: str, clave_respuesta: str,
           label_pregunta: str, label_respuesta: str,
           fallos_acumulados: dict, es_repesca: bool) -> tuple[list[dict], bool, int]:
    titulo = "-- Repesca --" if es_repesca else f"-- Quiz: {label_pregunta} -> {label_respuesta} --"
    print(f"\n{titulo}")
    print("(escribe 'salir' para terminar, 'pasar' para saltar)\n")

    falladas = []
    aciertos = 0

    for entrada in cola:
        pregunta = _preparar_pregunta(entrada, clave_pregunta)
        respuesta_correcta = _preparar_pregunta(entrada, clave_respuesta)

        respuesta_usuario = input(f"{label_pregunta}: {pregunta}  ->  {label_respuesta}: ").strip()

        if respuesta_usuario.lower() == "salir":
            return falladas, True, aciertos

        correcto = normalizar(respuesta_usuario) == normalizar(respuesta_correcta)

        if respuesta_usuario.lower() == "pasar" or not correcto:
            if respuesta_usuario.lower() == "pasar":
                print(f"  La respuesta era: {respuesta_correcta}\n")
            else:
                print(f"  Incorrecto. La respuesta era: {respuesta_correcta}\n")
            falladas.append(entrada)
            fallos_acumulados[pregunta] = fallos_acumulados.get(pregunta, 0) + 1
        else:
            print("  Correcto!\n")
            aciertos += 1

    return falladas, False, aciertos


def _ejecutar_quiz(palabras: list[dict], clave_pregunta: str, clave_respuesta: str,
                   label_pregunta: str, label_respuesta: str) -> bool:
    """Motor generico con repesca. Devuelve True si no hubo ningun fallo."""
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
            print(f"  -> Quedan {len(cola)} palabra(s) por repasar.")
            random.shuffle(cola)
            es_repesca = True
            hubo_fallos = True

    _imprimir_resumen(aciertos, len(palabras), fallos_acumulados)
    return not hubo_fallos


# Quizzes de vocabulario

def quiz_traduccion(palabras: list[dict], modo: str) -> bool:
    if modo == "aleman":
        clave_p, clave_r = "espanol", "aleman_sin_articulo"
        label_p, label_r = "Espanol", "Aleman"
    else:
        clave_p, clave_r = "aleman_sin_articulo", "espanol"
        label_p, label_r = "Aleman", "Espanol"
    return _ejecutar_quiz(palabras, clave_p, clave_r, label_p, label_r)


def quiz_articulos(palabras: list[dict]) -> bool:
    return _ejecutar_quiz(
        palabras,
        clave_pregunta="aleman_sin_articulo",
        clave_respuesta="articulo",
        label_pregunta="Palabra",
        label_respuesta="Articulo",
    )


def quiz_plural(palabras: list[dict]) -> bool:
    return _ejecutar_quiz(
        palabras,
        clave_pregunta="aleman_sin_articulo",
        clave_respuesta="plural_sin_articulo",
        label_pregunta="Singular",
        label_respuesta="Plural",
    )


def quiz_tercera_persona(palabras: list[dict]) -> bool:
    """Infinitivo -> 3a persona. Solo verbos irregulares."""
    irregulares = [p for p in palabras if p.get("irregular", "").strip().lower() == "true"]
    if not irregulares:
        print("  [!] No hay verbos irregulares en este nivel todavia.")
        return False
    print(f"  (Solo verbos irregulares: {len(irregulares)} de {len(palabras)})")
    return _ejecutar_quiz(
        irregulares,
        clave_pregunta="aleman",
        clave_respuesta="tercera_persona",
        label_pregunta="Infinitivo",
        label_respuesta="er/sie/es",
    )


# Quizzes de conjugacion

def _expandir_conjugaciones(palabras: list[dict], solo_regulares: bool = False,
                             solo_irregulares: bool = False) -> list[dict]:
    """
    Expande cada verbo en 6 entradas, una por persona.
    Cada entrada tiene: 'infinitivo', 'pronombre', 'forma'.
    """
    entradas = []
    for p in palabras:
        es_irregular = p.get("irregular", "").strip().lower() == "true"
        if solo_regulares and es_irregular:
            continue
        if solo_irregulares and not es_irregular:
            continue
        tercera = p.get("tercera_persona", "").strip()
        tercera = tercera if tercera and tercera != "-" else None
        conjugacion = conjugar_presente(p["aleman"], tercera)
        for pronombre, forma in conjugacion.items():
            entradas.append({
                "infinitivo": p["aleman"],
                "pronombre":  pronombre,
                "forma":      forma,
                "espanol":    p.get("espanol", ""),
            })
    return entradas


def _ronda_conjugacion(cola: list[dict], fallos_acumulados: dict,
                       es_repesca: bool) -> tuple[list[dict], bool, int]:
    titulo = "-- Repesca --" if es_repesca else "-- Quiz: Conjugacion --"
    print(f"\n{titulo}")
    print("(escribe 'salir' para terminar, 'pasar' para saltar)\n")

    falladas = []
    aciertos = 0

    for entrada in cola:
        inf  = entrada["infinitivo"]
        pron = entrada["pronombre"]
        forma_correcta = entrada["forma"]
        label = f"{inf} ({entrada['espanol']})  ->  {pron}"

        respuesta_usuario = input(f"{label}: ").strip()

        if respuesta_usuario.lower() == "salir":
            return falladas, True, aciertos

        correcto = normalizar(respuesta_usuario) == normalizar(forma_correcta)

        if respuesta_usuario.lower() == "pasar" or not correcto:
            if respuesta_usuario.lower() == "pasar":
                print(f"  La respuesta era: {forma_correcta}\n")
            else:
                print(f"  Incorrecto. La respuesta era: {forma_correcta}\n")
            falladas.append(entrada)
            clave = f"{inf} / {pron}"
            fallos_acumulados[clave] = fallos_acumulados.get(clave, 0) + 1
        else:
            print("  Correcto!\n")
            aciertos += 1

    return falladas, False, aciertos


def _ejecutar_quiz_conjugacion(entradas: list[dict]) -> bool:
    """Motor de quiz para conjugaciones. Devuelve True si no hubo ningun fallo."""
    cola = entradas.copy()
    random.shuffle(cola)
    fallos_acumulados: dict[str, int] = {}
    aciertos = 0
    hubo_fallos = False
    es_repesca = False

    while cola:
        cola, salir, nuevos_aciertos = _ronda_conjugacion(cola, fallos_acumulados, es_repesca)
        aciertos += nuevos_aciertos
        if salir:
            _imprimir_resumen(aciertos, len(entradas), fallos_acumulados)
            return False
        if cola:
            print(f"  -> Quedan {len(cola)} forma(s) por repasar.")
            random.shuffle(cola)
            es_repesca = True
            hubo_fallos = True

    _imprimir_resumen(aciertos, len(entradas), fallos_acumulados)
    return not hubo_fallos


def quiz_conjugacion_regulares(palabras: list[dict]) -> bool:
    """Conjuga cualquier persona al azar. Solo verbos regulares."""
    entradas = _expandir_conjugaciones(palabras, solo_regulares=True)
    if not entradas:
        print("  [!] No hay verbos regulares en este nivel todavia.")
        return False
    n_verbos = len({e["infinitivo"] for e in entradas})
    print(f"  (Verbos regulares: {n_verbos}, total formas: {len(entradas)})")
    return _ejecutar_quiz_conjugacion(entradas)


def quiz_conjugacion_mixto(palabras: list[dict]) -> bool:
    """Conjuga cualquier persona al azar. Mezcla regulares e irregulares."""
    entradas = _expandir_conjugaciones(palabras)
    if not entradas:
        print("  [!] No hay verbos en este nivel.")
        return False
    n_verbos = len({e["infinitivo"] for e in entradas})
    print(f"  (Total verbos: {n_verbos}, total formas: {len(entradas)})")
    return _ejecutar_quiz_conjugacion(entradas)