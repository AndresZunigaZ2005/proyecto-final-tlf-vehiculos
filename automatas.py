import pandas as pd
import re

# ==============================
#  DFA para PLACAS
# ==============================
def construir_dfa_placa():
    """
    Autómata que reconoce placas tipo ABC123 o ABC-123
    """
    estados = ["q0","q1","q2","q3","q4","q5","q6","q_accept"]
    transiciones = {
        "q0": {"L": "q1"},
        "q1": {"L": "q2"},
        "q2": {"L": "q3"},
        "q3": {"-": "q4", "D": "q5"},
        "q4": {"D": "q5"},
        "q5": {"D": "q6"},
        "q6": {"D": "q_accept"},
        "q_accept": {}
    }
    tabla = pd.DataFrame.from_dict(transiciones, orient='index').fillna("-")
    return tabla, "q0", ["q_accept"]

def simular_placa(cadena: str):
    cadena = cadena.upper().strip()
    tabla, estado_inicial, finales = construir_dfa_placa()
    estado = estado_inicial

    print(f"Simulación de cadena: {cadena}")
    print(f"Estado inicial: {estado}")

    for simbolo in cadena:
        if simbolo.isalpha():
            tipo = "L"
        elif simbolo.isdigit():
            tipo = "D"
        elif simbolo == "-":
            tipo = "-"
        else:
            print(f"Símbolo inválido: {simbolo}")
            return False

        if tipo in tabla.columns and estado in tabla.index:
            siguiente = tabla.loc[estado, tipo]
            if siguiente == "-":
                print(f"No hay transición desde {estado} con '{simbolo}' ❌")
                return False
            else:
                print(f"δ({estado}, '{simbolo}') → {siguiente}")
                estado = siguiente
        else:
            print(f"No hay transición para {simbolo}")
            return False

    if estado in finales:
        print(f"✅ Cadena aceptada (estado final: {estado})")
        return True
    else:
        print(f"❌ Cadena rechazada (estado actual: {estado})")
        return False


# ==============================
#  DFA para CÉDULA
# ==============================
def construir_dfa_cedula():
    estados = [f"q{i}" for i in range(12)]  # hasta 10 dígitos + inicio + acept
    transiciones = {}
    for i in range(11):
        transiciones[f"q{i}"] = {"D": f"q{i+1}"}
    tabla = pd.DataFrame.from_dict(transiciones, orient='index').fillna("-")
    return tabla, "q0", ["q6","q7","q8","q9","q10"]

def simular_cedula(cadena: str):
    if not cadena.isdigit():
        print("❌ La cédula contiene caracteres no numéricos.")
        return False
    tabla, estado_inicial, finales = construir_dfa_cedula()
    estado = estado_inicial
    for simbolo in cadena:
        print(f"δ({estado}, '{simbolo}') → ", end="")
        estado = tabla.loc[estado, "D"]
        print(estado)
    if estado in finales:
        print("✅ Cédula aceptada")
        return True
    else:
        print("❌ Longitud fuera del rango (6–10 dígitos)")
        return False


# ==============================
#  DFA para VIN (solo forma)
# ==============================
def construir_dfa_vin():
    estados = [f"q{i}" for i in range(18)]
    transiciones = {}
    for i in range(17):
        transiciones[f"q{i}"] = {"A": f"q{i+1}"}
    tabla = pd.DataFrame.from_dict(transiciones, orient='index').fillna("-")
    return tabla, "q0", ["q17"]

def simular_vin(cadena: str):
    if not re.match(r"^[A-HJ-NPR-Z0-9]{17}$", cadena):
        print("❌ VIN con caracteres inválidos.")
        return False
    tabla, estado_inicial, finales = construir_dfa_vin()
    estado = estado_inicial
    for i, simbolo in enumerate(cadena):
        print(f"δ({estado}, '{simbolo}') → ", end="")
        estado = tabla.loc[estado, "A"]
        print(estado)
    if estado in finales:
        print("✅ VIN aceptado (17 caracteres válidos)")
        return True
    else:
        print("❌ VIN incompleto o demasiado largo.")
        return False
