from simplex import Simplex, InfactibleError
from fractions import Fraction
import os
import json


def clear() -> None:
    if os.name == "posix":
        os.system("clear")
    else:
        os.system("cls")


def main():
    simplex: Simplex | None = None
    nombre: str = "Ninguno"

    if not os.path.exists("problems"):
        os.mkdir("problems")

    while True:
        clear()
        print("\n -- Simplex Solver --\n")
        print(f"  - Problema cargado: {nombre}\n")
        print("[1] Cargar problema")
        print("[2] Crear problema nuevo")
        print("[3] Resolver problema cargado")
        print("[0] Salir")
        opc: str = input("[+] Opcion: ")

        if opc == "1":
            entrada: str = normalizar_nombre(input("[+] Nombre del problema: "))
            try:
                simplex = cargar_problema(entrada)
                nombre = entrada
            except FileNotFoundError as e:
                print(f"[!] {e.args[0]} - {e.args[1]}")

        elif opc == "2":
            entrada: str = normalizar_nombre(input("Nombre del problema: "))
            try:
                crear_problema(entrada)
            except FileExistsError as e:
                print(f"[!] {e.args[0]} - {e.args[1]}")
        elif opc == "3":
            try:
                resolver(simplex)
            except ValueError as e:
                print(f"[!] {e.args[0]}")
        elif opc == "0":
            break


def normalizar_nombre(n: str) -> str:
    if "\\" in n:
        n = n.replace("\\", "-")
    if "/" in n:
        n = n.replace("/", "-")
    if " " in n:
        n = n.replace(" ", "-")
    return n.lower()


def cargar_problema(nombre: str) -> Simplex:
    if not os.path.exists(f"problems/{nombre}.json"):
        raise FileNotFoundError("Ese problema no existe", nombre)
    with open(f"problems/{nombre}.json", "r") as f:
        data = json.load(f)
    x = data["x"]
    c = [Fraction(i) for i in data["c"]]
    coefs = []
    for row in data["coefs"]:
        coefs.append([Fraction(i) for i in row])
    b = [Fraction(i) for i in data["b"]]
    base = data["base"]
    simplex = Simplex(x, c, coefs, b, base)
    return simplex


def crear_problema(nombre: str) -> None:
    if os.path.exists(f"problems/{nombre}.json"):
        raise FileExistsError("Ya existe un problema con ese nombre", nombre)

    clear()

    x = input("Nombra las variables (separa con espacios):\n").split(" ")
    c = [
        "G" if x == "G" else x
        for x in input("Enumera los costes en orden (separados con espacios):\n").split(
            " "
        )
    ]
    coefs = []
    print(
        "Introduce la matriz de coefs tecnologicos (separa la fila con espacios, acaba con linea en blanco):"
    )
    while True:
        raw = input()
        if not raw:
            break
        coefs.append([x for x in raw.split(" ")])
    b = input("Enumera el vector de recursos (separado con espacios):\n").split(" ")
    base = input("Entra la base inicial (separada por espacios):\n").split(" ")

    with open(f"problems/{nombre}.json", "w") as f:
        json.dump({"x": x, "c": c, "coefs": coefs, "b": b, "base": base}, f)

    print(f"[+] Problema guardado como {nombre}")


def resolver(simplex: Simplex | None) -> None:
    if not simplex:
        raise ValueError("Problema del Simplex no cargado")

    clear()
    simplex.print()
    while True:
        print("\n -- Paso para la resolucion")
        print("[1] Realizar un ciclado de base")
        print("[2] Ciclar hasta la base optima")
        print("[3] Salir")
        opc: str = input("[+] Opcion: ")

        if opc == "1":
            if simplex.es_optimo():
                print("[!] Has llegado a una solucion optima ya, no se ha ciclado...")
            else:
                try:
                    var_e, var_s = simplex.ciclar_base()
                    print(f"[+] Ha entrado {var_e} y ha salido {var_s}")
                    if simplex.es_optimo():
                        print("[+] Has llegado a la base optima! :D")
                    simplex.print()
                except InfactibleError:
                    print("[!] Has llegado a una solucion no factible")
                    return
        if opc == "2":
            if simplex.es_optimo():
                print("[!] Has llegado a una solucion optima ya, no se ha ciclado...")
            else:
                while not simplex.es_optimo():
                    try:
                        var_e, var_s = simplex.ciclar_base()
                        print(f"[+] Ha entrado {var_e} y ha salido {var_s}")
                        simplex.print()
                    except InfactibleError:
                        print("[!] Has llegado a una solucion no factible")
                        return
                print("[+] Has llegado a la base optima! :D")
        if opc == "3":
            return


if __name__ == "__main__":
    main()
