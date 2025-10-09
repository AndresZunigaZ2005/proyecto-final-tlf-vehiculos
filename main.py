# main.py
from models import Vehicle, Owner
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

def main_loop():
    storage.init_db()
    while True:
        print("\nMenú: 1) Registrar  2) Listar  3) Salir")
        opt = input("Opción: ").strip()
        if opt == '1':
            crear_vehicle_interactivo()
        elif opt == '2':
            listar()
        elif opt == '3' or opt.lower() == 'salir':
            break
        else:
            print("Opción inválida.")

if __name__ == '__main__':
    main_loop()
