# tests/test_validators.py
from validators import validar_placa, validar_vin, validar_cedula

def test_placas():
    assert validar_placa("ABC123")
    assert validar_placa("ABC-123")
    assert validar_placa("ABC 123")
    assert validar_placa("XYZ12A") == False  # no es formato usual

def test_cedula():
    assert validar_cedula("12345678")
    assert not validar_cedula("12345")  # corto

def test_vin_valid():
    # ejemplo real/hipotético (asegúrate de usar uno con dígito correcto)
    vin = "1HGCM82633A004352"  # ejemplo (usa uno real para prueba)
    assert validar_vin(vin)
