import sys
from utils import read_csv
from logic import quiz_traduccion, quiz_plural

# ── Configuración ──────────────────────────────────────────────────────────────
CATEGORIAS = {
    "1": {
        "nombre": "Sustantivos",
        "csv": "data/sustantivos.csv",
        "columnas": 4,
        "con_articulo": True,
        "tiene_plural": True,
    },
    "2": {
        "nombre": "Adjetivos",
        "csv": "data/adjetivos.csv",
        "columnas": 2,
        "con_articulo": False,
        "tiene_plural": False,
    },
    "3": {
        "nombre": "Verbos",
        "csv": "data/verbos.csv",
        "columnas": 2,
        "con_articulo": False,
        "tiene_plural": False,
    },
}


def elegir_categoria() -> dict:
    print("\n¿Qué quieres practicar?")
    for key, cat in CATEGORIAS.items():
        print(f"  [{key}] {cat['nombre']}")
    while True:
        opcion = input("Elige (1/2/3): ").strip()
        if opcion in CATEGORIAS:
            return CATEGORIAS[opcion]
        print("Por favor escribe 1, 2 o 3.")


def elegir_modo_sustantivos() -> str:
    print("\n¿Qué modo?")
    print("  [1] Traducción  → español ↔ alemán")
    print("  [2] Plurales    → singular ↔ plural (aleatorio)")
    while True:
        opcion = input("Elige (1/2): ").strip()
        if opcion == "1":
            return "traduccion"
        elif opcion == "2":
            return "plural"
        print("Por favor escribe 1 o 2.")


def elegir_direccion() -> str:
    print("\n¿En qué dirección?")
    print("  [1] Modo alemán   → te muestro en español, respondes en alemán")
    print("  [2] Modo español  → te muestro en alemán, respondes en español")
    while True:
        opcion = input("Elige (1/2): ").strip()
        if opcion == "1":
            return "aleman"
        elif opcion == "2":
            return "espanol"
        print("Por favor escribe 1 o 2.")


def elegir_dificultad(con_articulo: bool) -> str:
    if not con_articulo:
        return "facil"
    print("\n¿Qué dificultad?")
    print("  [1] Fácil   → sin artículos")
    print("  [2] Difícil → con artículos obligatorios")
    while True:
        opcion = input("Elige (1/2): ").strip()
        if opcion == "1":
            return "facil"
        elif opcion == "2":
            return "dificil"
        print("Por favor escribe 1 o 2.")


def main():
    print("════════════════════════════════════════════")
    print("       🇩🇪  Aprende Alemán  🇩🇪              ")
    print("════════════════════════════════════════════")

    while True:
        categoria = elegir_categoria()

        try:
            palabras = read_csv(categoria["csv"], categoria["columnas"])
        except FileNotFoundError:
            print(f"[Error] No se encontró '{categoria['csv']}'.")
            sys.exit(1)
        except ValueError as e:
            print(f"[Error] {e}")
            sys.exit(1)

        if not palabras:
            print("[Error] El CSV está vacío o no tiene filas válidas.")
            sys.exit(1)

        print(f"\n{categoria['nombre']} cargados: {len(palabras)} entradas.")

        if categoria["tiene_plural"]:
            modo = elegir_modo_sustantivos()
            if modo == "plural":
                dificultad = elegir_dificultad(categoria["con_articulo"])
                quiz_plural(palabras, dificultad)
            else:
                direccion = elegir_direccion()
                dificultad = elegir_dificultad(categoria["con_articulo"])
                quiz_traduccion(palabras, direccion, dificultad)
        else:
            direccion = elegir_direccion()
            dificultad = elegir_dificultad(categoria["con_articulo"])
            quiz_traduccion(palabras, direccion, dificultad)

        if input("¿Otra ronda? (s/n): ").strip().lower() != "s":
            print("\n¡Hasta la próxima! Tschüss! 👋")
            break


if __name__ == "__main__":
    main()