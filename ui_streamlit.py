# ui_streamlit.py
import streamlit as st
from models import Vehicle, Owner
import storage, validators as V

def main():
    st.title("Registro de Vehículos")
    placa = st.text_input("Placa").upper()
    vin = st.text_input("VIN (17)").upper()
    marca = st.text_input("Marca")
    modelo = st.text_input("Modelo")
    anio = st.number_input("Año", min_value=1900, max_value=2100, value=2020)
    color = st.text_input("Color")
    tipo = st.selectbox("Tipo", ["PARTICULAR","COMERCIAL","MOTOCICLETA","OFICIAL"])
    numero_motor = st.text_input("Número motor")
    prop_nombre = st.text_input("Nombre propietario")
    prop_cedula = st.text_input("Cédula propietario")

    if st.button("Validar y Guardar"):
        data = {
            'placa': placa,'vin': vin,'marca': marca,'modelo': modelo,'anio': anio,
            'color': color,'tipo': tipo,'numero_motor': numero_motor,
            'propietario': {'nombre': prop_nombre, 'cedula': prop_cedula}
        }
        ok, errors = V.validar_vehicle_dict(data)
        if not ok:
            st.error("Errores: " + "; ".join(errors))
        else:
            owner = Owner(prop_nombre, prop_cedula)
            v = Vehicle(placa, vin, marca, modelo, anio, color, tipo, numero_motor, owner)
            storage.init_db()
            if storage.save_vehicle(v):
                st.success("Vehículo guardado.")
            else:
                st.error("Error al guardar (duplicado u otro).")

    if st.button("Listar vehículos"):
        st.json(storage.list_vehicles())

if __name__ == '__main__':
    main()
