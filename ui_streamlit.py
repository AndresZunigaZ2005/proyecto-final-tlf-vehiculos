import streamlit as st
import pandas as pd
import json
import validators as V
import automatas as A
import storage
from models import Vehicle, Owner

# Inicializar BD
storage.init_db()

st.set_page_config(page_title="Validación Vehicular", page_icon="🚗", layout="wide")

st.title("🚗 Proyecto Final - Teoría de Lenguajes Formales")
st.subheader("Validación de datos vehiculares en Colombia mediante expresiones regulares y autómatas finitos")

# Barra lateral (equivalente al menú)
seccion = st.sidebar.radio(
    "Selecciona una sección:",
    ["1️⃣ Registrar vehículo", "2️⃣ Listar vehículos", "3️⃣ Ver expresiones regulares y autómatas", "4️⃣ Probar datos de ejemplo"]
)

# ---------------------- 1️⃣ Registrar vehículo ----------------------
if seccion.startswith("1️⃣"):
    st.header("Registro de vehículo")
    with st.form("registro_form"):
        placa = st.text_input("Placa (ej. ABC123 o ABC-123)").upper()
        vin = st.text_input("VIN (17 caracteres)").upper()
        marca = st.text_input("Marca")
        modelo = st.text_input("Modelo")
        anio = st.number_input("Año", min_value=1900, max_value=2100, value=2023)
        color = st.text_input("Color")
        tipo = st.selectbox("Tipo", ["PARTICULAR", "COMERCIAL", "MOTOCICLETA"])
        numero_motor = st.text_input("Número de motor (opcional)")
        prop_nombre = st.text_input("Nombre del propietario")
        prop_cedula = st.text_input("Cédula del propietario")

        submitted = st.form_submit_button("Validar y Registrar")

    if submitted:
        data = {
            'placa': placa, 'vin': vin, 'marca': marca, 'modelo': modelo, 'anio': anio,
            'color': color, 'tipo': tipo, 'numero_motor': numero_motor,
            'propietario': {'nombre': prop_nombre, 'cedula': prop_cedula}
        }

        ok, errors = V.validar_vehicle_dict(data)
        if ok:
            owner = Owner(prop_nombre, prop_cedula)
            v = Vehicle(placa, vin, marca, modelo, anio, color, tipo, numero_motor, owner)
            if storage.save_vehicle(v):
                st.success("✅ Vehículo guardado correctamente.")
            else:
                st.warning("⚠️ No se pudo guardar el vehículo (duplicado o error).")
        else:
            st.error("❌ Errores de validación:")
            for e in errors:
                st.write(f"- {e}")

# ---------------------- 2️⃣ Listar vehículos ----------------------
elif seccion.startswith("2️⃣"):
    st.header("Listado de vehículos registrados")
    vehs = storage.list_vehicles()
    if vehs:
        df = pd.DataFrame(vehs)
        st.dataframe(df)
    else:
        st.info("No hay vehículos registrados en la base de datos.")

# ---------------------- 3️⃣ Ver expresiones regulares y autómatas ----------------------
elif seccion.startswith("3️⃣"):
    st.header("Expresiones regulares y autómatas")

    st.subheader("📘 Expresiones regulares utilizadas")
    st.code("""
    Placa: ^[A-Z]{3}[-\\s]?[0-9]{3}$  o  ^[A-Z]{3}[0-9]{2}[A-Z0-9]$
    Cédula: ^\\d{6,10}$
    VIN: ^[A-HJ-NPR-Z0-9]{17}$ (más validación del dígito verificador)
    """)

    st.subheader("🤖 Autómata de Placa")
    tabla, inicial, finales = A.construir_dfa_placa()
    st.dataframe(tabla)
    cadena = st.text_input("Simular placa (ej. ABC-123)")
    if cadena:
        A.simular_placa(cadena)

    st.subheader("🤖 Autómata de Cédula")
    tabla, inicial, finales = A.construir_dfa_cedula()
    st.dataframe(tabla)
    cadena_ced = st.text_input("Simular cédula (ej. 1039482910)")
    if cadena_ced:
        A.simular_cedula(cadena_ced)

    st.subheader("🤖 Autómata de VIN")
    tabla, inicial, finales = A.construir_dfa_vin()
    st.dataframe(tabla)
    cadena_vin = st.text_input("Simular VIN (ej. 3H1JK0719ND000947)")
    if cadena_vin:
        A.simular_vin(cadena_vin)

# ---------------------- 4️⃣ Probar datos de ejemplo ----------------------
elif seccion.startswith("4️⃣"):
    st.header("Pruebas automáticas de datos (correctos e incorrectos)")
    ejemplos = {
        "Placas": {"válidos": ["ABC123", "LJR651", "ABC-123"], "inválidos": ["AB123", "123ABC", "A-1234"]},
        "Cédulas": {"válidos": ["1039482910", "18394952"], "inválidos": ["12345", "abc123"]},
        "VIN": {"válidos": ["3H1JK0719ND000947", "9BFBX42X4L1234567"], "inválidos": ["9BFBX42XOL1234567", "1HGCM82633A00435Z"]}
    }

    for campo, grupos in ejemplos.items():
        st.subheader(f"🔍 {campo}")
        for tipo, lista in grupos.items():
            for valor in lista:
                if campo == "Placas":
                    result = V.validar_placa(valor)
                elif campo == "Cédulas":
                    result = V.validar_cedula(valor)
                else:
                    result = V.validar_vin(valor)
                if result:
                    st.success(f"✅ {valor} → válido ({tipo})")
                else:
                    st.error(f"❌ {valor} → inválido ({tipo})")
