import sys
from utils import read_csv
from games import CATEGORIAS
from progress import (
    cargar_progreso, obtener_estado,
    palabras_del_nivel, mostrar_estado_nivel, registrar_resultado,
)
import logic as logic_module


# ── Dispatch de juegos ─────────────────────────────────────────────────────────

def ejecutar_juego(juego: dict, palabras: list[dict]) -> bool:
    fn = getattr(logic_module, juego["funcion"])
    return fn(palabras, **juego["kwargs"])


# ── Menús ──────────────────────────────────────────────────────────────────────

def elegir_categoria(progreso: dict, todas_palabras: dict) -> dict:
    print("\n¿Qué quieres practicar?")
    for key, cat in CATEGORIAS.items():
        estado = obtener_estado(progreso, cat["clave"])
        total = len(todas_palabras.get(cat["clave"], []))
        nivel = estado["nivel"]
        superados = len(estado["juegos_superados"])
        total_juegos = len(cat["juegos"])
        print(f"  [{key}] {cat['nombre']:<14} Nivel {nivel}  ({superados}/{total_juegos} juegos)  {total} palabras")
    while True:
        opcion = input("Elige (1/2/3): ").strip()
        if opcion in CATEGORIAS:
            return CATEGORIAS[opcion]
        print("Por favor escribe 1, 2 o 3.")


def elegir_nivel(estado: dict) -> int:
    """Permite elegir cualquier nivel ya desbloqueado. Si solo hay uno, lo devuelve sin preguntar."""
    nivel_actual = estado["nivel"]
    if nivel_actual == 1:
        return 1

    print(f"\n¿Qué nivel quieres practicar?")
    for n in range(1, nivel_actual + 1):
        sufijo = " ← nivel actual" if n == nivel_actual else ""
        print(f"  [{n}] Nivel {n}  ({n * 10} palabras){sufijo}")

    while True:
        opcion = input(f"Elige (1-{nivel_actual}): ").strip()
        if opcion.isdigit() and 1 <= int(opcion) <= nivel_actual:
            return int(opcion)
        print(f"Por favor escribe un número entre 1 y {nivel_actual}.")


def elegir_juego(categoria: dict, estado: dict) -> dict:
    juegos = categoria["juegos"]
    superados = set(estado["juegos_superados"])

    print(f"\n¿Qué juego quieres practicar?")
    for i, juego in enumerate(juegos, start=1):
        marca = "✓" if juego["id"] in superados else "·"
        print(f"  [{i}] [{marca}] {juego['nombre']}")

    opciones_validas = [str(i) for i in range(1, len(juegos) + 1)]
    while True:
        opcion = input(f"Elige (1-{len(juegos)}): ").strip()
        if opcion in opciones_validas:
            return juegos[int(opcion) - 1]
        print(f"Por favor escribe un número entre 1 y {len(juegos)}.")


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    print("════════════════════════════════════════════")
    print("       🇩🇪  Aprende Alemán  🇩🇪              ")
    print("════════════════════════════════════════════")

    todas_palabras: dict[str, list[dict]] = {}
    for cat in CATEGORIAS.values():
        try:
            todas_palabras[cat["clave"]] = read_csv(cat["csv"], cat["columnas"])
        except (FileNotFoundError, ValueError) as e:
            print(f"[Aviso] No se pudieron cargar {cat['nombre']}: {e}")
            todas_palabras[cat["clave"]] = []

    progreso = cargar_progreso()

    while True:
        categoria = elegir_categoria(progreso, todas_palabras)
        clave = categoria["clave"]
        palabras_totales = todas_palabras[clave]

        if not palabras_totales:
            print(f"[Error] No hay palabras cargadas para '{categoria['nombre']}'.")
            continue

        estado = obtener_estado(progreso, clave)
        mostrar_estado_nivel(estado, categoria["nombre"], categoria["juegos"], len(palabras_totales))

        # Elegir nivel (puede ser uno anterior para repasar)
        nivel_elegido = elegir_nivel(estado)
        es_repaso = nivel_elegido < estado["nivel"]

        palabras = palabras_del_nivel(palabras_totales, nivel_elegido)
        if es_repaso:
            print(f"\n  [Repaso] Nivel {nivel_elegido} — {len(palabras)} palabras.")
        else:
            print(f"\n  Practicando {len(palabras)} palabras (nivel {nivel_elegido}).")

        juego = elegir_juego(categoria, estado)
        aprobado = ejecutar_juego(juego, palabras)

        # Solo registrar progreso si se juega el nivel actual
        if es_repaso:
            if aprobado:
                print("  ✓ ¡Repaso completado sin fallos!")
            else:
                print("  · Sigue repasando, ¡ya casi lo tienes!")
        else:
            subio = registrar_resultado(
                progreso, clave, juego["id"],
                aprobado, categoria["juegos"], len(palabras_totales)
            )
            if aprobado:
                if subio:
                    nuevo_nivel = obtener_estado(progreso, clave)["nivel"]
                    print(f"  🎉 ¡Subiste al nivel {nuevo_nivel}! Ahora practicarás {nuevo_nivel * 10} palabras.")
                else:
                    estado_actual = obtener_estado(progreso, clave)
                    pendientes = [j["nombre"] for j in categoria["juegos"]
                                  if j["id"] not in estado_actual["juegos_superados"]]
                    if pendientes:
                        print(f"  ✓ ¡Juego superado! Aún te faltan {len(pendientes)} juego(s) para subir de nivel.")
                    else:
                        print("  ✓ ¡Todos los juegos superados en este nivel!")
            else:
                print("  · Sigue practicando, ¡la próxima lo consigues!")

        if input("\n¿Otra ronda? (s/n): ").strip().lower() != "s":
            print("\n¡Hasta la próxima! Tschüss! 👋")
            break


if __name__ == "__main__":
    main()