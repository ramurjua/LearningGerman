import json
import os

PROGRESS_FILE = "progress.json"
PALABRAS_POR_NIVEL = 10


# ── Persistencia ───────────────────────────────────────────────────────────────

def cargar_progreso() -> dict:
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def guardar_progreso(progreso: dict):
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(progreso, f, ensure_ascii=False, indent=2)


# ── Estado por categoría ───────────────────────────────────────────────────────

def _estado_inicial() -> dict:
    return {
        "nivel": 1,
        "juegos_superados": [],   # ids de juegos superados en el nivel actual
    }


def obtener_estado(progreso: dict, clave: str) -> dict:
    if clave not in progreso:
        progreso[clave] = _estado_inicial()
    return progreso[clave]


# ── Palabras del nivel ─────────────────────────────────────────────────────────

def palabras_del_nivel(palabras: list[dict], nivel: int) -> list[dict]:
    return palabras[:nivel * PALABRAS_POR_NIVEL]


def nivel_maximo(total_palabras: int) -> int:
    return max(1, total_palabras // PALABRAS_POR_NIVEL)


# ── Registrar resultado ────────────────────────────────────────────────────────

def registrar_resultado(progreso: dict, clave: str, juego_id: str,
                        aprobado: bool, juegos: list[dict],
                        total_palabras: int) -> bool:
    """
    Marca el juego como superado si aprobado=True.
    Si todos los juegos de la categoría están superados, sube de nivel.
    Devuelve True si se subió de nivel.
    """
    if not aprobado:
        guardar_progreso(progreso)
        return False

    estado = obtener_estado(progreso, clave)
    ids_todos = {j["id"] for j in juegos}

    superados = set(estado["juegos_superados"])
    superados.add(juego_id)
    estado["juegos_superados"] = list(superados)

    subio = False
    if superados >= ids_todos:
        nivel_max = nivel_maximo(total_palabras)
        if estado["nivel"] < nivel_max:
            estado["nivel"] += 1
            estado["juegos_superados"] = []
            subio = True

    guardar_progreso(progreso)
    return subio


# ── Mostrar estado ─────────────────────────────────────────────────────────────

def mostrar_estado_nivel(estado: dict, categoria_nombre: str,
                         juegos: list[dict], total_palabras: int):
    nivel = estado["nivel"]
    nivel_max = nivel_maximo(total_palabras)
    superados = set(estado["juegos_superados"])

    print(f"\n  Progreso en {categoria_nombre}:")
    print(f"    Nivel : {nivel} / {nivel_max}  ({nivel * PALABRAS_POR_NIVEL} palabras)")
    print(f"    Juegos:")
    for j in juegos:
        marca = "✓" if j["id"] in superados else "·"
        print(f"      [{marca}] {j['nombre']}")

    pendientes = [j for j in juegos if j["id"] not in superados]
    if not pendientes:
        if nivel < nivel_max:
            print("    → ¡Listo para subir de nivel!")
        else:
            print("    → ¡Has completado todos los niveles! 🏆")
    else:
        print(f"    → Pendientes para subir de nivel: {len(pendientes)} juego(s)")