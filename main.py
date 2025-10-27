# main.py
from models import Vehicle, Owner
import automatas as A
import pandas as pd
pd.set_option('display.max_columns', None)
pd.set_option('display.expand_frame_repr', False)
import validators as V
import storage
import json

def crear_vehicle_interactivo():
    print("Registro de vehículo (coloca 'salir' para cancelar)")
    placa = input("Placa: ").strip().upper()
    if placa.lower() == 'salir': return
    vin = input("VIN (17 chars): ").strip().upper()
    marca = input("Marca: ").strip()
    modelo = input("Modelo: ").strip()
    anio = input("Año: ").strip()
    color = input("Color: ").strip()
    tipo = input("Tipo (PARTICULAR/COMERCIAL/MOTOCICLETA): ").strip().upper()
    numero_motor = input("Número motor (opcional): ").strip()
    prop_nombre = input("Nombre propietario: ").strip()
    prop_cedula = input("Cédula propietario: ").strip()

    data = {
        'placa': placa,
        'vin': vin,
        'marca': marca,
        'modelo': modelo,
        'anio': anio,
        'color': color,
        'tipo': tipo,
        'numero_motor': numero_motor,
        'propietario': {'nombre': prop_nombre, 'cedula': prop_cedula}
    }

    ok, errors = V.validar_vehicle_dict(data)
    if not ok:
        print("Errores de validación:")
        for e in errors:
            print(" -", e)
        return

    owner = Owner(nombre=prop_nombre, cedula=prop_cedula)
    v = Vehicle(placa=placa, vin=vin, marca=marca, modelo=modelo,
                anio=int(anio), color=color or None, tipo=tipo,
                numero_motor=numero_motor or None, propietario=owner)
    saved = storage.save_vehicle(v)
    if saved:
        print("Vehículo guardado con éxito.")
    else:
        print("No se pudo guardar el vehículo (clave duplicada u otro error).")

def listar():
    vehs = storage.list_vehicles()
    if not vehs:
        print("No hay vehículos registrados.")
        return
    for v in vehs:
        print(json.dumps(v, indent=2, ensure_ascii=False))

def mostrar_regex_y_automatas():
    print("\n=== EXPRESIONES REGULARES ===")
    print("Placa: ^[A-Z]{3}[-\\s]?[0-9]{3}$  o  ^[A-Z]{3}[0-9]{2}[A-Z0-9]$")
    print("Cédula: ^\\d{6,10}$")
    print("VIN: ^[A-HJ-NPR-Z0-9]{17}$ (más validación del dígito verificador)\n")

    def dibujar_automata(tabla, inicial, finales, nombre):
        print(f"--- AUTÓMATA DE {nombre.upper()} ---")
        df = tabla.copy()
        # Marcar el estado inicial y finales
        def marcar_estado(e):
            if e == inicial and e in finales:
                return f"*{e}* (Inicial/Final)"
            elif e == inicial:
                return f"*{e}* (Inicial)"
            elif e in finales:
                return f"{e} (Final)"
            else:
                return e
        df.index = [marcar_estado(e) for e in df.index]
        print(df)
        print(f"\nNodo inicial: {inicial}")
        print(f"Nodos de éxito (finales): {', '.join(finales)}")
        print("Caminos posibles: Cada fila indica las transiciones desde ese estado según el símbolo recibido.\n")

    tabla, inicial, finales = A.construir_dfa_placa()
    dibujar_automata(tabla, inicial, finales, "placa")

    tabla, inicial, finales = A.construir_dfa_cedula()
    dibujar_automata(tabla, inicial, finales, "cédula")

    tabla, inicial, finales = A.construir_dfa_vin()
    dibujar_automata(tabla, inicial, finales, "vin")

    print("=== SIMULACIÓN ===")
    campo = input("¿Qué campo desea simular? (placa/cedula/vin): ").strip().lower()
    cadena = input("Ingrese cadena para simular: ").strip()
    if campo == "placa":
        A.simular_placa(cadena)
    elif campo == "cedula":
        A.simular_cedula(cadena)
    elif campo == "vin":
        A.simular_vin(cadena)
    else:
        print("Campo no reconocido.")

def mostrar_datos_prueba():
    print("\n=== DATOS DE PRUEBA ===")
    ruta = "datos_prueba.txt"
    try:
        with open(ruta, encoding="utf-8") as f:
            lineas = f.readlines()
    except FileNotFoundError:
        print(f"No se encontró el archivo {ruta}.")
        return

    for i, linea in enumerate(lineas, 1):
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        try:
            data = json.loads(linea)
        except Exception as e:
            print(f"[Línea {i}] ❌ Error de formato JSON: {e}")
            continue

        ok, errors = V.validar_vehicle_dict(data)
        print(f"\n[Línea {i}] Datos: {data}")
        if ok:
            print("✅ Válido (puede ser ingresado)")
        else:
            print("❌ Inválido. Errores:")
            for e in errors:
                print(" -", e)

def main_loop():
    import storage
    storage.init_db()
    while True:
        print("\nMenú:")
        print("1) Registrar vehículo")
        print("2) Listar vehículos")
        print("3) Ver expresiones regulares y autómatas")
        print("4) Probar datos de ejemplo")
        print("5) Salir")
        opt = input("Opción: ").strip()
        if opt == '1':
            crear_vehicle_interactivo()
        elif opt == '2':
            listar()
        elif opt == '3':
            mostrar_regex_y_automatas()
        elif opt == '4':
            mostrar_datos_prueba()
        elif opt == '5' or opt.lower() == 'salir':
            break
        else:
            print("Opción inválida.")

if __name__ == '__main__':
    main_loop()
