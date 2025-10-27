# validators.py
import re
from datetime import datetime

# Regex patterns
PLACA_REGEX = re.compile(r'^[A-Z]{3}[-\s]?[0-9]{3}$')            # ejemplo: ABC-123, ABC 123, ABC123
PLACA_MOTO_REGEX = re.compile(r'^[A-Z]{3}[0-9]{2}[A-Z0-9]$')     # ejemplo: ABC12D
CEDULA_REGEX = re.compile(r'^\d{6,10}$')
VIN_CHARS_REGEX = re.compile(r'^[A-HJ-NPR-Z0-9]{17}$')  # excluye I, O, Q

# VIN transliteration map (para cálculo de dígito verificador)
VIN_TRANSLITERATION = {
    **{str(i): i for i in range(10)},
    'A':1,'B':2,'C':3,'D':4,'E':5,'F':6,'G':7,'H':8,
    'J':1,'K':2,'L':3,'M':4,'N':5,'P':7,'R':9,
    'S':2,'T':3,'U':4,'V':5,'W':6,'X':7,'Y':8,'Z':9
}

# Weights for positions 1..17
VIN_WEIGHTS = [8,7,6,5,4,3,2,10,0,9,8,7,6,5,4,3,2]

def validar_placa(placa: str) -> bool:
    """
    Verifica si la placa cumple el formato colombiano
    Ej: ABC-123 o ABC123
    """
    placa = placa.strip().upper()
    return bool(PLACA_REGEX.match(placa) or PLACA_MOTO_REGEX.match(placa))

def validar_cedula(cedula: str) -> bool:
    """
    Verifica si la cédula cumple el formato colombiano
    Ej: 1094889063
    """
    return bool(CEDULA_REGEX.match(cedula.strip()))

def transliterate_vin_char(ch: str) -> int:
    ch = ch.upper()
    if ch not in VIN_TRANSLITERATION:
        raise ValueError(f"Carácter VIN inválido: {ch}")
    return VIN_TRANSLITERATION[ch]

def calcular_digito_verificador_vin(vin: str) -> str:
    """
    Calcula el dígito verificador según transliteración y pesos.
    Devuelve '0'..'9' o 'X' si el valor modulo 11 == 10.
    """
    vin = vin.upper()
    total = 0
    for i, ch in enumerate(vin):
        val = transliterate_vin_char(ch)
        weight = VIN_WEIGHTS[i]
        total += val * weight
    rem = total % 11
    return 'X' if rem == 10 else str(rem)

def validar_vin(vin: str) -> bool:
    vin = vin.strip().upper()
    if not VIN_CHARS_REGEX.match(vin):
        return False
    # posición 9 (index 8) es el dígito verificador
    expected = calcular_digito_verificador_vin(vin)
    actual = vin[8]
    return expected == actual

def validar_anio(anio: int) -> bool:
    current_year = datetime.now().year
    return 1900 <= anio <= current_year

# función general para validar vehicle fields
def validar_vehicle_dict(data: dict) -> tuple[bool, list]:
    """
    data: dict con keys placa, vin, marca, modelo, anio, tipo, propietario: {nombre, cedula}
    Devuelve (is_valid, lista_errores)
    """
    errors = []
    if not validar_placa(data.get('placa','')):
        errors.append('Placa inválida.')
    if not validar_vin(data.get('vin','')):
        errors.append('VIN inválido o dígito verificador incorrecto.')
    if not data.get('marca'):
        errors.append('Marca vacía.')
    if not data.get('modelo'):
        errors.append('Modelo vacío.')
    try:
        anio = int(data.get('anio',0))
        if not validar_anio(anio):
            errors.append('Año inválido.')
    except Exception:
        errors.append('Año no numérico.')
    prop = data.get('propietario',{})
    if not prop.get('nombre'):
        errors.append('Nombre propietario vacío.')
    if not validar_cedula(str(prop.get('cedula',''))):
        errors.append('Cédula del propietario inválida.')
    return (len(errors)==0, errors)
